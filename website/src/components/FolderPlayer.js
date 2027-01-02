// Several writers in one folder: each works on a sheet of its own, and its lines come into the large one when it has ended.
// A recording, not a drawing: tests/test_mehteran_website.py lets Mehteran's own code do it again and checks src/data/folder.json.
import {useLayoutEffect, useRef, useState} from "react";
import Link from "@docusaurus/Link";
import {useBaseUrlUtils} from "@docusaurus/useBaseUrl";
import recorded from "../data/folder.json";
import usePlayer from "./usePlayer";
import base from "./RequestPlayer.module.css";
import styles from "./FolderPlayer.module.css";

const FIGURES = {lead: "davulcu", codex: "zurnaci", antigravity: "borucu", ollama: "koscu", chat: "davulcu"};
const FILES = Object.keys(recorded.together[0].files);

// The texts of the moments, by the step of the recording where each one begins.
const TEXT = {
  en: {
    play: "Play", again: "Play again", pause: "Pause", back: "Back", next: "Next", choose: "Choose a recording", more: "More:", page: "Parallel work from the inside",
    folder: "The folder", copies: "The copies", plan: "The plan", off: "Mehteran is not running",
    who: {lead: ["Claude Code", "Chat A, in the folder itself"], codex: ["Codex", "Task of chat A"], antigravity: ["Antigravity", "Task of chat A"], ollama: ["Local model", "Task of chat A"], chat: ["Claude Code", "Chat B"]},
    states: {ready: "has its copy", writes: "is at work", landed: "is in the folder", left: "is in, except one file", waits: "has ended"},
    numbers: {writers: "at work now", lines: "changed lines in the folder", shared: "files with lines of two writers", left: "file left for you to decide", in: "files changed in the folder", open: "files still to do"},
    picture: (n) => `The folder with its 12 files. ${n} of them have changed.`,
    note: "Recorded from Mehteran's own code: the copies, the joining of the lines and the completion after the stop are real. The edits are written in a test, in place of the models, and the pace is that of this page.",
    examples: [
      ["together", "Five write at once", {
        start: "Chat A works in the folder itself. It gives out three tasks, and each one gets a copy of the folder. Chat B begins in the same folder and gets a copy too.",
        write: "All five write at the same time. Nobody waits, and nobody sees the half-finished work of a copy.",
        ollama: "The local model has ended, and its lines come into the folder. The others write on.",
        codex: "Codex has ended. messages.json has changed meanwhile, in other lines. So both changes are joined, line by line.",
        antigravity: "Antigravity has ended. In index.html its line comes in two lines below that of chat A, so both stay.",
        chat: "Chat B has ended. It changed the same price as chat A, so prices.json stays as it is in the folder. The reply of chat B shows its change, and you decide.",
        end: "Each line has the colour of its writer. Mehteran keeps a list of the changed files for each of them, and “Undo” takes back a message together with its tasks, and with what another chat changed in the same files afterwards.",
      }],
      ["stopped", "Stopped half-way", {
        start: "Chat B has changed all 12 files in its copy. Now they have to come into the folder.",
        plan: "Before the first file, Mehteran writes down what it is going to do, with the contents.",
        put: "Then it puts in one file after another.",
        killed: "The process is killed after 5 files. The folder is half changed: new files stand beside old ones that do not fit them.",
        finished: "At the next start Mehteran finds the plan and puts in the other 7.",
        end: "All 12 files are in, and the plan is gone. The undo takes them back together.",
      }],
    ],
  },
  tr: {
    play: "Oynat", again: "Yeniden oynat", pause: "Duraklat", back: "Geri", next: "İleri", choose: "Bir kayıt seçin", more: "Ayrıntısı:", page: "Paralel çalışmanın iç yapısı",
    folder: "Klasör", copies: "Kopyalar", plan: "Plan", off: "Mehteran çalışmıyor",
    who: {lead: ["Claude Code", "A sohbeti, klasörün kendisinde"], codex: ["Codex", "A sohbetinin görevi"], antigravity: ["Antigravity", "A sohbetinin görevi"], ollama: ["Yerel model", "A sohbetinin görevi"], chat: ["Claude Code", "B sohbeti"]},
    states: {ready: "kopyası hazır", writes: "çalışıyor", landed: "klasöre girdi", left: "girdi, bir dosya dışında", waits: "bitirdi"},
    numbers: {writers: "şu anda çalışan", lines: "klasörde değişen satır", shared: "iki yazarın satırlarını taşıyan dosya", left: "kararı size kalan dosya", in: "klasörde değişen dosya", open: "sırada bekleyen dosya"},
    picture: (n) => `12 dosyalı klasör. ${n} dosya değişti.`,
    note: "Mehteran'ın kendi kodundan kaydedildi: kopyalar, satırların birleşmesi ve durdurulduktan sonra işin tamamlanması gerçektir. Düzenlemeleri modeller değil, bir test yazar; hız ise bu sayfanındır.",
    examples: [
      ["together", "Beşi aynı anda yazıyor", {
        start: "A sohbeti klasörün kendisinde çalışır. Üç görev dağıtır ve her görev klasörün bir kopyasını alır. B sohbeti aynı klasörde başlar, o da bir kopya alır.",
        write: "Beşi de aynı anda yazar. Kimse beklemez ve kimse bir kopyadaki yarım işi görmez.",
        ollama: "Yerel model bitirdi ve satırları klasöre giriyor. Ötekiler yazmayı sürdürüyor.",
        codex: "Codex bitirdi. Bu arada messages.json başka satırlarda değişmişti. İki değişiklik satır satır birleşir.",
        antigravity: "Antigravity bitirdi. index.html dosyasında onun satırı A sohbetininkinin iki satır altına girer, ikisi de kalır.",
        chat: "B sohbeti bitirdi. A sohbetiyle aynı fiyatı değiştirdiği için prices.json klasörde olduğu gibi kalır. B sohbetinin yanıtı kendi değişikliğini gösterir, kararı siz verirsiniz.",
        end: "Her satır, yazanın rengini taşır. Mehteran her biri için değişen dosyaların listesini tutar, “Geri al” da bir mesajı, görevleriyle ve başka bir sohbetin aynı dosyalarda sonradan yaptıklarıyla birlikte geri alır.",
      }],
      ["stopped", "Yarıda durdurulunca", {
        start: "B sohbeti kopyasında 12 dosyanın hepsini değiştirdi. Şimdi bunların klasöre girmesi gerekiyor.",
        plan: "Mehteran ilk dosyadan önce ne yapacağını, içerikleriyle birlikte yazar.",
        put: "Sonra dosyaları birer birer yerine koyar.",
        killed: "Süreç 5 dosyadan sonra zorla kapatılır. Klasör yarım değişmiştir: yeni dosyalar, onlara uymayan eskilerle yan yanadır.",
        finished: "Mehteran bir sonraki açılışta planı bulur ve kalan 7 dosyayı yerine koyar.",
        end: "12 dosyanın hepsi girdi ve plan silindi. Geri alma hepsini birlikte geri alır.",
      }],
    ],
  },
};

/** The pictures of a recording, one after another: {moment, sheets: {sheet: {file: lines}}, states: {writer: state}, came: who brought these files, left, plan, off}. */
function pictures(name) {
  const steps = recorded[name];
  const writers = [...new Set(steps.flatMap(({by}) => by || []))];
  const all = [];
  let now = {moment: "start", sheets: Object.fromEntries(["folder", ...writers].map((sheet) => [sheet, steps[0].files])), states: Object.fromEntries(writers.map((who) => [who, "ready"])), left: [], plan: null, off: false};
  const show = (change) => { now = {...now, came: null, files: [], ...change}; all.push(now); };
  const sheets = (sheet, files) => ({...now.sheets, [sheet]: {...now.sheets[sheet], ...files}});
  if (name === "together") {
    show({});
    now = {...now, states: Object.fromEntries(writers.map((who) => [who, "writes"]))};  // each is at work until its reply ends
    steps.slice(1).forEach(({what, sheet, by, files, left}) => {
      if (what === "write") {
        show({moment: now.moment === "start" ? "write" : now.moment, sheets: sheets(sheet, files)});
      } else {
        show({moment: by, sheets: sheets(sheet, files), states: {...now.states, [by]: left.length ? "left" : "landed"}, left, came: by, files: Object.keys(files)});
      }
    });
  } else {
    const [, wrote, killed, finished] = steps;
    const one = ({files}, moment) => killed.plan.filter((file) => files[file]).forEach((file) => show({moment, sheets: sheets("folder", {[file]: files[file]}), came: "chat", files: [file], off: false}));
    show({sheets: sheets("chat", wrote.files), states: {chat: "waits"}});
    show({moment: "plan", plan: killed.plan});
    one(killed, "put");
    show({moment: "killed", off: true});
    one(finished, "finished");
  }
  show({moment: "end", plan: null, states: Object.fromEntries(writers.map((who) => [who, now.states[who] === "left" ? "left" : "landed"]))});
  return all;
}
const PICTURES = Object.fromEntries(Object.keys(recorded).map((name) => [name, pictures(name)]));

const changed = (lines) => lines.filter(([, by]) => by);
const Sheet = ({files, left = [], small}) => (
  <div className={small ? styles.small : styles.large} aria-hidden="true">
    {FILES.map((file) => (
      <div key={file} className={styles.file} data-file={file} data-left={left.includes(file) || undefined}>
        {!small && <span>{file}</span>}
        {files[file].map(([length, by], i) => <i key={i} data-by={by || undefined} style={{"--w": length}} />)}
      </div>
    ))}
  </div>
);

export default function FolderPlayer({lang}) {
  const t = TEXT[lang];
  const {withBaseUrl} = useBaseUrlUtils();
  const [chosen, choose] = useState(0);
  const [name, , says] = t.examples[chosen];
  const all = PICTURES[name];
  const ends = (i) => all[i].moment !== all[i + 1]?.moment;  // the last picture of a moment stays until its text is read
  const {stage, at, playing, ended, jump, toggle, restart} = usePlayer(all.length, (i) => (ends(i) ? 3.6 : name === "together" ? 1 : .55));
  const {moment, sheets, states, left, plan, off} = all[at];
  const before = useRef([name, 0]);
  const writers = Object.keys(states);
  const copies = writers.filter((who) => who !== "lead");

  useLayoutEffect(() => {  // the lines that came in since the last picture fly from their copy to the folder
    const [was, from] = before.current;
    before.current = [name, at];
    if (was !== name || at <= from || window.matchMedia("(prefers-reduced-motion: reduce)").matches) { return; }
    for (const {came, files} of all.slice(from + 1, at + 1)) {
      for (const file of files) {
        const find = (sheet) => stage.current.querySelector(`[data-sheet="${sheet}"] [data-file="${file}"]`);
        const [a, to] = [find(came).getBoundingClientRect(), find("folder")];
        const b = to.getBoundingClientRect();
        for (const line of to.querySelectorAll(`[data-by="${came}"]`)) {
          line.animate([{transform: `translate(${a.left - b.left}px, ${a.top - b.top}px) scale(.5)`, opacity: .9}, {transform: "none", opacity: 1}], {duration: 850, easing: "cubic-bezier(.3, 0, .2, 1)"});
        }
      }
    }
  }, [name, at]);

  const step = (way) => {  // to the end of the next moment, or of the one before
    let to = at;
    if (way > 0) { to += ends(at) ? 1 : 0; while (to < all.length - 1 && !ends(to)) { to++; } } else { while (to > 0 && all[to].moment === moment) { to--; } }
    jump(to);
  };
  const folder = Object.values(sheets.folder);
  const done = folder.filter((lines) => changed(lines).length).length;
  const numbers = name === "together"
    ? [["writers", writers.filter((who) => states[who] === "writes").length], ["lines", folder.flatMap(changed).length],
      ["shared", folder.filter((lines) => new Set(changed(lines).map(([, by]) => by)).size > 1).length], ["left", left.length]]
    : [["in", done], ["open", FILES.length - done]];
  const Player = ({who}) => <span className={styles.figure} data-by={who} style={{"--player": `url("${withBaseUrl(`/assets/band/${FIGURES[who]}.svg`)}")`}} aria-hidden="true" />;
  const first = moment === all[0].moment;

  return (
    <div className={base.player} ref={stage}>
      <div className={base.examples} role="group" aria-label={t.choose}>
        {t.examples.map(([key, label], i) => <button type="button" key={key} aria-pressed={i === chosen} onClick={() => { choose(i); restart(); }}>{label}</button>)}
      </div>
      <div className={`${base.stage} ${styles.stage}`} data-off={off || undefined}>
        <div className={styles.sheets}>
          <ul className={styles.copies} aria-label={t.copies} data-one={copies.length === 1 || undefined}>
            {copies.map((who) => (
              <li key={who} data-sheet={who} data-state={states[who]}>
                <div className={styles.who}><Player who={who} /><div><b>{t.who[who][0]}</b><span>{t.who[who][1]}</span></div></div>
                <Sheet files={sheets[who]} left={states[who] === "left" ? left : []} small />
                <span className={styles.state}>{t.states[states[who]]}</span>
              </li>
            ))}
            {copies.length === 1 && (
              <li className={styles.plan} data-open={Boolean(plan) || undefined} aria-hidden={!plan}>
                <b>{t.plan}</b>
                <ol>{recorded.stopped[2].plan.map((file) => <li key={file} data-done={changed(sheets.folder[file]).length > 0 || undefined}>{file}</li>)}</ol>
              </li>
            )}
          </ul>
          <div className={styles.folder} data-sheet="folder">
            <div className={styles.who}>
              {name === "together" && <Player who="lead" />}
              <div><b>{name === "together" ? t.who.lead[0] : t.folder}</b><span>{off ? t.off : name === "together" ? t.who.lead[1] : " "}</span></div>
            </div>
            <div role="img" aria-label={t.picture(done)}><Sheet files={sheets.folder} left={left} /></div>
          </div>
        </div>
        <dl className={styles.numbers}>{numbers.map(([key, n]) => <div key={key}><dt>{t.numbers[key]}</dt><dd>{n}</dd></div>)}</dl>
        <div className={`${base.says} ${styles.says}`}>
          <div aria-live="polite" aria-busy={playing}><p>{says[moment]}</p></div>
          <div className={base.under}>
            <div className={base.buttons}>
              <button type="button" onClick={toggle}>{playing ? t.pause : ended ? t.again : t.play}</button>
              <button type="button" aria-disabled={first} onClick={() => step(-1)}>{t.back}</button>
              <button type="button" aria-disabled={ended} onClick={() => step(1)}>{t.next}</button>
            </div>
            <span>{t.more} <Link to="/docs/reference/parallel-work/">{t.page}</Link></span>
          </div>
        </div>
      </div>
      <p className={base.note}>{t.note}</p>
    </div>
  );
}
