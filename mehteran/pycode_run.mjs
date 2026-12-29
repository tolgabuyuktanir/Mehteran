// The inside of the sandbox of pycode.py: Deno runs this file once per call, with the right to read four places (the job, the copies of the
// files, Pyodide, the wheels) and nothing else. Python can reach JavaScript, so the code can do all that this process can do. That is why the
// right to read is given back before the code starts: no `await` on the code may stand above revoke().
const job = JSON.parse(Deno.readTextFileSync(Deno.args[0]));
const encoder = new TextEncoder();
const say = (line) => {
  const bytes = encoder.encode(JSON.stringify(line) + "\n");
  for (let at = 0; at < bytes.length;) at += Deno.stdout.writeSync(bytes.subarray(at));
};
const files = job.names.map((name) => [name, Deno.readFileSync(`in/${name}`)]);
const { loadPyodide } = await import(job.module);
const python = await loadPyodide({
  indexURL: job.pyodide,
  env: { HOME: "/work", MPLBACKEND: "agg", PYTHONUTF8: "1" },
  ...(job.set ? { lockFileContents: job.set, packageBaseUrl: job.wheels, packageCacheDir: job.wheels } : {}),
});
const failed = [];
const load = (names) => python.loadPackage(names, { messageCallback() {}, errorCallback: (text) => failed.push(text) });
if (job.resolve) await load("micropip");
else if (job.packages.length) await load(job.packages);
await Deno.permissions.revoke({ name: "read" });

if (job.resolve) {
  python.globals.set("wanted", python.toPy(job.resolve));
  try {
    const answer = await python.runPythonAsync("import json, micropip\nawait micropip.install(wanted)\njson.dumps([json.loads(micropip.freeze()), list(micropip.list())])");
    const [set, names] = JSON.parse(answer);
    say({ set: { packages: set.packages, names } });
  } catch (error) { say({ error: String(error.message || error) }); }
  Deno.exit(0);
}
if (failed.length) { say({ error: failed.join("\n") }); Deno.exit(0); }

const decoder = new TextDecoder();
const write = (bytes) => { say({ text: decoder.decode(bytes, { stream: true }) }); return bytes.length; };
python.setStdout({ write });
python.setStderr({ write: (bytes) => bytes.length });  // warnings of packages
const FS = python.FS;
FS.mkdirTree("/work");
FS.chdir("/work");
for (const [name, content] of files) FS.writeFile(name, content);
const list = () => FS.readdir("/work").filter((name) => FS.isFile(FS.stat(`/work/${name}`).mode))
  .map((name) => { const { size, mtime } = FS.stat(`/work/${name}`); return [name, `${size} ${+mtime}`]; });
const before = new Map(list());
for (const [name, value] of Object.entries(job.data)) python.globals.set(name, python.toPy(value));
const flush = () => { try { python.runPython("import sys; sys.__stdout__.flush()"); } catch { /* the code closed it */ } };
// sys.exit() ends the code, not Pyodide.
const start = python.runPython(`
async def _start(code, names):
    from pyodide.code import eval_code_async
    try:
        return await eval_code_async(code, names, filename="code.py")
    except SystemExit as end:
        if end.code not in (None, 0):
            raise RuntimeError(f"sys.exit({end.code!r})") from None
_start`, { globals: python.toPy({}) });
let problem = "";
try {
  const last = await start(job.code, python.globals);
  flush();
  if (last !== undefined && last !== null) say({ text: `${last}\n` });  // as in a notebook
  // A chart that was drawn and not saved (plt.show()) is saved, as a notebook shows it.
  if (!list().some(([name, mark]) => /\.(png|jpe?g|svg|pdf|webp)$/i.test(name) && before.get(name) !== mark)) {
    try {
      python.runPython(`
import sys
if "matplotlib.pyplot" in sys.modules:
    for n in sys.modules["matplotlib.pyplot"].get_fignums()[:10]:
        sys.modules["matplotlib.pyplot"].figure(n).savefig("chart.png" if n == 1 else f"chart-{n}.png")`, { globals: python.toPy({}) });
    } catch { /* it cannot be drawn */ }
  }
} catch (error) {
  problem = String(error.message || error);
}
flush();
if (problem) say({ error: problem });
else {
  for (const [name, mark] of list()) if (before.get(name) !== mark) say({ file: name, content: FS.readFile(`/work/${name}`).toBase64() });
  say({ done: true });
}
Deno.exit(0);
