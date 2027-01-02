"""The figures of the documentation: python3 scripts/docs_figures.py writes docs/assets/figures/<name>-<en|tr>.svg.

Each figure is one function with its texts in both languages. It is a plain SVG with its own style: no script, no font and no address, so
GitHub, the website and Mehteran's own guide show the same file as a picture. The colours are those of the website ("Çini") and follow the
light or dark scheme. The picture is complete without its movement: an animation only shows the order, and it stands still for a
reader who asked for less motion. tests/mehteran_figures_browser.py checks that no text leaves its box.
"""

from __future__ import annotations

from html import escape
from pathlib import Path

OUT = Path(__file__).resolve().parents[1] / "docs" / "assets" / "figures"
W = 760
LIGHT = {"bg": "#fefdfb", "soft": "#f0ece5", "line": "#cfcabf", "ink": "#161f30", "muted": "#5a6475", "a": "#2151af", "a-soft": "#dbe9ff", "b": "#915c08",
         "b-soft": "#fae9ce", "good": "#1c6d51", "good-soft": "#d3f0e2", "bad": "#a3362b", "bad-soft": "#f9dfd9"}
DARK = {"bg": "#121824", "soft": "#1a2230", "line": "#3a4459", "ink": "#e4e8ef", "muted": "#9aa5b8", "a": "#81aaf7", "a-soft": "#1d2d4c", "b": "#e4ac59",
        "b-soft": "#3a2b16", "good": "#6cc29e", "good-soft": "#193429", "bad": "#ee9a8c", "bad-soft": "#44201b"}
STYLE = """
text{font:13px ui-sans-serif,-apple-system,"Segoe UI",system-ui,sans-serif;fill:var(--ink)}
.t{font-weight:600}.s{font-size:11.5px;fill:var(--muted)}.m{font:11.5px ui-monospace,"SF Mono",Menlo,Consolas,monospace;fill:var(--muted)}
.halo{paint-order:stroke;stroke:var(--bg);stroke-width:5px;stroke-linejoin:round}
.ground{fill:var(--bg);stroke:var(--line)}
.box{fill:var(--bg);stroke:var(--line);stroke-width:1.3}.plain{fill:var(--soft);stroke:none}
.a{fill:var(--a-soft);stroke:var(--a)}.b{fill:var(--b-soft);stroke:var(--b)}.good{fill:var(--good-soft);stroke:var(--good)}.bad{fill:var(--bad-soft);stroke:var(--bad)}
.ghost{fill:none;stroke:var(--muted);stroke-dasharray:5 5}
.w{fill:none;stroke:var(--muted);stroke-width:1.5;stroke-linecap:round;stroke-linejoin:round}.w.wa{stroke:var(--a)}.w.wb{stroke:var(--b)}.w.wgood{stroke:var(--good)}.w.wbad{stroke:var(--bad)}
.dash{stroke-dasharray:5 5}
.ca{fill:var(--a)}.cb{fill:var(--b)}.cgood{fill:var(--good)}.cbad{fill:var(--bad)}.cmuted{fill:var(--muted)}
.on{fill:var(--bg);font-weight:600;font-size:11.5px}.under{font-weight:600;font-size:11.5px}
.lit{fill:none;stroke-width:2.6;opacity:0}.lit.la{stroke:var(--a)}.lit.lb{stroke:var(--b)}.lit.lgood{stroke:var(--good)}.lit.lbad{stroke:var(--bad)}
.tok{opacity:0}
"""


class Figure:
    def __init__(self, name: str, lang: str, height: int, alt: tuple[str, str], seconds: float = 12) -> None:
        self.name, self.lang, self.height, self.seconds = name, lang, height, seconds
        self.alt, self.parts, self.rules, self.count = self.say(alt), [], [], 0

    def say(self, text) -> str:
        return text if isinstance(text, str) else text[self.lang == "tr"]

    def add(self, part: str) -> None:
        self.parts.append(part)

    # --- what stands still ---
    def text(self, x, y, text, kind="", anchor="start") -> None:
        place = f' text-anchor="{anchor}"' if anchor != "start" else ""
        self.add(f'<text x="{x:g}" y="{y:g}"{place}{f" class={chr(34)}{kind}{chr(34)}" if kind else ""}>{escape(self.say(text))}</text>')

    def rect(self, x, y, w, h, kind="box", r=9) -> None:
        self.add(f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="{r:g}" class="{"" if kind in ("plain", "ghost") else "box "}{kind if kind != "box" else ""}"/>'
                 .replace('class="box "', 'class="box"'))

    def box(self, x, y, w, h, title, lines=(), kind="box", mono=False, left=False) -> None:
        """A box with a title and small lines under it, in the middle or at the left."""
        lines = [lines] if isinstance(lines, (str, tuple)) and lines and isinstance(lines[0], str) and (isinstance(lines, str) or len(lines) == 2) else list(lines)
        self.rect(x, y, w, h, kind)
        at, anchor = (x + 12, "start") if left else (x + w / 2, "middle")
        top = y + (h - 16 * len(lines)) / 2 + 4.5
        self.text(at, top, title, "t", anchor)
        for n, line in enumerate(lines, 1):
            self.text(at, top + 16 * n, line, "m" if mono else "s", anchor)

    def wire(self, points, kind="", dash=False, head=True) -> str:
        """An arrow through the points, with round corners. Returns its path, for a token."""
        points = [tuple(map(float, p)) for p in points]
        path = f"M{points[0][0]:g} {points[0][1]:g}"
        for (ax, ay), (bx, by), (cx, cy) in zip(points, points[1:], points[2:]):
            def near(px, py, bx=bx, by=by):
                far = max(abs(px - bx), abs(py - by)) or 1
                step = min(9, far / 2)
                return bx + (px - bx) / far * step, by + (py - by) / far * step
            (fx, fy), (gx, gy) = near(ax, ay), near(cx, cy)
            path += f"L{fx:g} {fy:g}Q{bx:g} {by:g} {gx:g} {gy:g}"
        path += f"L{points[-1][0]:g} {points[-1][1]:g}"
        self.add(f'<path d="{path}" class="w{f" w{kind}" if kind else ""}{" dash" if dash else ""}"/>')
        if head:
            (ax, ay), (bx, by) = points[-2:]
            size = ((bx - ax) ** 2 + (by - ay) ** 2) ** .5 or 1
            ux, uy = (bx - ax) / size, (by - ay) / size
            self.add(f'<path d="M{bx + ux:.1f} {by + uy:.1f}L{bx - ux * 8 - uy * 4.5:.1f} {by - uy * 8 + ux * 4.5:.1f}'
                     f'L{bx - ux * 8 + uy * 4.5:.1f} {by - uy * 8 - ux * 4.5:.1f}Z" class="c{kind or "muted"}"/>')
        return path

    def label(self, x, y, text, anchor="middle", kind="s") -> None:
        self.text(x, y, text, f"{kind} halo", anchor)

    def badge(self, x, y, number, kind="a") -> None:
        self.add(f'<circle cx="{x:g}" cy="{y:g}" r="10" class="c{kind}"/>')
        self.text(x, y + 4, str(number), "on", "middle")

    # --- what moves ---
    def _rule(self, steps) -> str:
        """A class whose keyframes are (percent, css) of the figure's loop."""
        self.count += 1
        name = f"k{self.count}"
        self.rules.append(f"@keyframes {name}{{{''.join(f'{p:.4g}%{{{css}}}' for p, css in steps)}}}.{name}{{animation:{name} {self.seconds:g}s linear infinite}}")
        return name

    def _at(self, second) -> float:
        return min(100, max(0, second / self.seconds * 100))

    def token(self, path, start, end, kind="a", radius=6) -> None:
        """A dot that goes along the path from the second `start` to `end`."""
        a, b = self._at(start), self._at(end)
        rule = self._rule([(0, "opacity:0;offset-distance:0%"), (a, "opacity:0;offset-distance:0%"), (a + .2, "opacity:1;offset-distance:0%"),
                           (b, "opacity:1;offset-distance:100%"), (min(b + .8, 100), "opacity:0;offset-distance:100%"), (100, "opacity:0;offset-distance:100%")])
        self.add(f'<circle r="{radius}" class="tok c{kind} {rule}" style="offset-path:path(\'{path}\')"/>')

    def lit(self, x, y, w, h, start, end, kind="a", r=9) -> None:
        """A frame that shines around something from `start` to `end`."""
        a, b = self._at(start), self._at(end)
        rule = self._rule([(0, "opacity:0"), (a, "opacity:0"), (min(a + 2, b), "opacity:1"), (b, "opacity:1"), (min(b + 3, 100), "opacity:0"), (100, "opacity:0")])
        self.add(f'<rect x="{x - 3:g}" y="{y - 3:g}" width="{w + 6:g}" height="{h + 6:g}" rx="{r + 3:g}" class="lit l{kind} {rule}"/>')

    def grow(self, x, y, w, h, start, end, kind="a", r=4) -> None:
        """A bar that fills from `start` to `end` and stays full until the loop ends."""
        a, b = self._at(start), self._at(end)
        rule = self._rule([(0, "transform:scaleX(0)"), (a, "transform:scaleX(0)"), (b, "transform:scaleX(1)"), (100, "transform:scaleX(1)")])
        self.add(f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="{r:g}" class="c{kind} {rule}" style="transform-origin:{x:g}px {y:g}px"/>')

    def bar(self, x, y, w, h, text, start, end, kind="a", full=None) -> None:
        """A bar of time with its text inside. The text is dark on the empty part and light on the filled part; `full` is how far it fills."""
        self.rect(x, y, full or w, h, "plain", 7)
        self.text(x + 12, y + h / 2 + 4.5, text, "under")
        a, b = self._at(start), self._at(end)
        rule = self._rule([(0, "clip-path:inset(0 100% 0 0)"), (a, "clip-path:inset(0 100% 0 0)"), (b, "clip-path:inset(0 0 0 0)"), (100, "clip-path:inset(0 0 0 0)")])
        self.add(f'<g class="{rule}" aria-hidden="true"><rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="7" class="c{kind}"/>')
        self.text(x + 12, y + h / 2 + 4.5, text, "on")
        self.add("</g>")

    def svg(self) -> str:
        def scheme(colours):
            return "svg{" + "".join(f"--{k}:{v};" for k, v in colours.items()) + "}"
        style = scheme(LIGHT) + f"@media(prefers-color-scheme:dark){{{scheme(DARK)}}}" + STYLE.replace("\n", "") + "".join(self.rules) + \
            "@media(prefers-reduced-motion:reduce){*{animation:none!important}}"
        return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {self.height}" width="{W}" height="{self.height}" role="img" aria-label="{escape(self.alt)}" lang="{self.lang}">\n'
                f"<title>{escape(self.alt)}</title>\n<style>{style}</style>\n"
                f'<rect x=".5" y=".5" width="{W - 1}" height="{self.height - 1}" rx="12" class="ground"/>\n' + "\n".join(self.parts) + "\n</svg>\n")


FIGURES = {}


def figure(height: int, alt: tuple[str, str], seconds: float = 12):
    def keep(draw):
        FIGURES[draw.__name__.replace("_", "-")] = (draw, height, alt, seconds)
        return draw
    return keep


# --- the architecture -----------------------------------------------------------------------------------------------

@figure(672, ("A request goes down through orchestration, resolver, policy, adapter and worker to a result; resolver and policy give a reason for what they leave out",
              "İstek; orkestrasyon, çözümleyici, politika, uyarlayıcı ve işçiden geçip sonuca iner; çözümleyici ve politika dışarıda bıraktıklarının nedenini söyler"), 13)
def request_path(f: Figure) -> None:
    for n, name in enumerate((("Chat", "Sohbet"), ("Project", "Proje"), ("Workflow", "İş akışı"), ("Schedule", "Zamanlama"))):
        f.rect(30 + n * 115, 24, 105, 32, "plain", 16)
        f.text(82.5 + n * 115, 44.5, name, "t", "middle")
    rows = [(("Request", "İstek"), "request.py", ("Who started it, for whom, and its limits", "Kim başlattı, kimin için ve sınırları ne?"), "box"),
            (("Orchestration", "Orkestrasyon"), "chat.py · engine.py · asks.py", ("A chat turn, a run or a team", "Bir sohbet turu, bir çalıştırma ya da bir takım"), "box"),
            (("Resolver", "Çözümleyici"), "resolver.py", ("Which models can do this, in the user's order?", "Bunu hangi modeller yapabilir? Sıra kullanıcınındır."), "box"),
            (("Policy", "Politika"), "policy.py", ("May this request use this one, right now?", "Bu istek bunu şu anda kullanabilir mi?"), "a"),
            (("Adapter", "Uyarlayıcı"), "providers/ · sockets.py · connections.py", ("Knows how the tool is started and read", "Aracın nasıl başlatılıp okunacağını bilir"), "box"),
            (("Worker", "İşçi"), "worker.py", ("Runs one call, watches it and can stop it", "Tek bir çağrıyı yürütür, izler ve durdurabilir"), "box"),
            (("Result", "Sonuç"), "toolstream.py · artifacts.py", ("Text, and files with their origin", "Metin ve nereden geldiği belli dosyalar"), "good")]
    tops = [86 + n * 82 for n in range(7)]
    f.wire([(260, 56), (260, 84)])
    for n, ((title, code, line, kind), y) in enumerate(zip(rows, tops)):
        f.rect(30, y, 460, 54, kind)
        f.text(46, y + 23, title, "t")
        f.text(476, y + 23, code, "m", "end")
        f.text(46, y + 41, line, "s")
        if n < 6:
            f.wire([(260, y + 54), (260, y + 80)])
    f.box(560, tops[2], 172, 54, ("Left out", "Dışarıda kalan"), ("each with its reason", "her biri nedeniyle"), "ghost")
    f.wire([(490, tops[2] + 27), (558, tops[2] + 27)], dash=True)
    f.box(560, tops[3], 172, 54, ("Refused", "Reddedilen"), ("the user reads why", "kullanıcı nedenini okur"), "bad")
    no = f.wire([(490, tops[3] + 27), (558, tops[3] + 27)], "bad")
    f.text(646, tops[3] + 76, ("Asked twice: when the work is", "İki kez sorulur: iş kabul"), "s", "middle")
    f.text(646, tops[3] + 92, ("accepted, and before it runs", "edilirken ve başlamadan önce"), "s", "middle")
    for n, y in enumerate(tops):
        f.lit(30, y, 460, 54, n * 1.5 + .5, n * 1.5 + 1.8, "good" if n == 6 else "a")
    for n, y in enumerate([54, *[top + 54 for top in tops[:6]]]):
        f.token(f"M260 {y}L260 {y + (30 if n == 0 else 28)}", n * 1.5 + .05 if n else .05, n * 1.5 + .5)
    f.token(no, 6.4, 7.2, "bad")


@figure(480, ("The page, the server, the worker, the tool and the tool server are separate processes; they meet in the files of the data folder",
              "Sayfa, sunucu, işçi, araç ve araç sunucusu ayrı süreçlerdir; veri klasöründeki dosyalarda buluşurlar"), 13)
def processes(f: Figure) -> None:
    f.rect(16, 16, 612, 448, "ghost", 14)
    f.text(32, 40, ("Your computer", "Bilgisayarınız"), "t")
    f.box(36, 62, 158, 54, ("Page in the browser", "Tarayıcıdaki sayfa"), ("127.0.0.1 only", "yalnızca 127.0.0.1"))
    f.box(36, 196, 158, 78, ("Mehteran server", "Mehteran sunucusu"), ["web.py · chat.py", "engine.py · asks.py"], "a", mono=True)
    f.rect(246, 172, 364, 126, "ghost", 12)
    f.text(428, 164, ("One process group for each call: “Stop” ends all of it", "Her çağrının kendi süreç grubu: “Durdur” hepsini bitirir"), "s", "middle")
    f.box(260, 196, 140, 78, ("Worker", "İşçi"), [("one for each call", "her çağrıya bir tane"), "worker.py"])
    f.box(456, 196, 140, 78, ("The tool", "Araç"), ["Claude Code, Codex,", "Antigravity CLI"], "b")
    f.box(456, 346, 140, 92, ("Tool server", "Araç sunucusu"), ["tool_server.py", "MCP (stdio)"], mono=True)
    f.rect(36, 346, 364, 92, "plain")
    f.text(52, 370, ("Data folder", "Veri klasörü"), "t")
    for n, (name, what) in enumerate((("conversations/", ("messages, the reply while it is written", "mesajlar, yazılmakta olan yanıt")),
                                      ("databases/", ("the state of every run and step", "her çalıştırmanın ve adımın durumu")), ("checkpoints/", ("what an undo puts back", "geri almanın geri koydukları")))):
        f.text(52, 389 + n * 17, name, "m")
        f.text(160, 389 + n * 17, what, "s")
    f.box(652, 196, 92, 78, ("Model", "Model"), [("at its", "sağlayıcının"), ("provider", "sunucusunda")])
    ask = f.wire([(100, 116), (100, 194)], "a")
    back = f.wire([(140, 196), (140, 118)], "good")
    f.label(92, 160, ("asks", "sorar"), "end")
    f.label(148, 145, ("every", "150 ms’de"), "start")
    f.label(148, 161, ("150 ms", "bir"), "start")
    go = f.wire([(194, 222), (258, 222)], "a")
    f.label(226, 214, "job.json", kind="m")
    down = f.wire([(400, 222), (454, 222)], "a")
    f.label(428, 214, ("prompt", "istem"))
    up = f.wire([(456, 250), (402, 250)], "good")
    f.label(428, 266, ("events", "olaylar"))
    out = f.wire([(596, 222), (650, 222)], "a")
    home = f.wire([(652, 250), (598, 250)], "good")
    f.wire([(526, 274), (526, 344)])
    f.label(534, 322, ("starts", "başlatır"), "start")
    write = f.wire([(330, 274), (330, 344)], "good")
    f.label(338, 314, "stream.txt", "start", "m")
    f.label(338, 330, "result.json", "start", "m")
    read = f.wire([(116, 346), (116, 276)], "good")
    f.label(124, 314, ("reads and writes", "okur ve yazar"), "start")
    f.wire([(456, 392), (402, 392)])
    f.label(428, 414, ("tasks", "görevler"))
    for path, start, end, kind in ((ask, 0, .9, "a"), (go, 1.2, 2, "a"), (down, 2.3, 3, "a"), (out, 3.3, 4, "a"), (home, 4.6, 5.3, "good"), (up, 5.6, 6.3, "good"),
                                   (write, 6.6, 7.4, "good"), (read, 7.8, 8.6, "good"), (back, 8.9, 9.8, "good")):
        f.token(path, start, end, kind)


@figure(262, ("The rights of a request only shrink on the way from the user's message to a task",
              "Bir isteğin hakları kullanıcının mesajından göreve giderken yalnızca daralır"), 9)
def rights(f: Figure) -> None:
    columns = ((("Your message", "Mesajınız"), ("what you chose", "sizin seçtiğiniz"), (150, 150, 150), (("edit", "düzenle"), ("named by you", "adını verdiğiniz"), ("as chosen", "seçtiğiniz"))),
               (("A task that edits", "Düzenleyen görev"), "narrow()", (150, 0, 150), (("edit", "düzenle"), ("nothing", "hiçbiri"), ("the same", "aynı"))),
               (("A task that reads", "Okuyan görev"), "narrow()", (90, 0, 150), (("read", "oku"), ("nothing", "hiçbiri"), ("the same", "aynı"))))
    for n, label in enumerate((("Folder", "Klasör"), ("Paid", "Ücretli"), ("Privacy", "Gizlilik"))):
        f.text(24, 117 + n * 42, label, "t")
    for c, (title, line, widths, values) in enumerate(columns):
        x = 112 + c * 216
        f.rect(x, 24, 196, 206)
        f.text(x + 98, 50, title, "t", "middle")
        f.text(x + 98, 67, line, "m" if c else "s", "middle")
        for n, (width, value) in enumerate(zip(widths, values)):
            if width:
                f.bar(x + 23, 98 + n * 42, width, 28, value, c * 2 + .3, c * 2 + 1.6, "b" if c else "a", full=150)
            else:
                f.rect(x + 23, 98 + n * 42, 150, 28, "plain", 7)
                f.text(x + 35, 116.5 + n * 42, value, "s")
        if c:
            f.wire([(x - 18, 127), (x - 3, 127)])
    f.text(W / 2, 249, ("A wider value is an error in the code, not a question to the user.", "Daha geniş bir değer, kullanıcıya soru değil, kodda bir hatadır."), "s", "middle")


# --- a run ----------------------------------------------------------------------------------------------------------

@figure(322, ("Steps start when the steps before them have ended; a step at a usage limit goes on with the next model, and an approval waits for a person",
              "Adımlar öncekiler bitince başlar; kullanım sınırına gelen adım sıradaki modelle sürer, onay adımı insanı bekler"), 15)
def run_graph(f: Figure) -> None:
    def step(x, y, title, line, start, end, kind="a", wide=120):
        f.rect(x, y, wide, 66)
        f.text(x + wide / 2, y + 23, title, "t", "middle")
        f.text(x + wide / 2, y + 40, line, "s", "middle")
        f.rect(x + 12, y + 50, wide - 24, 6, "plain", 3)
        f.grow(x + 12, y + 50, wide - 24, 6, start, end, kind, 3)
        f.lit(x, y, wide, 66, start, end, kind)
    step(20, 122, ("Read the PDF", "PDF'i oku"), ("no model", "model yok"), .3, 1.8)
    step(176, 52, ("Summary", "Özet"), "Claude Code", 2.2, 5.2)
    step(176, 192, ("Objections", "İtirazlar"), "auto", 2.2, 7.4, "b")
    step(332, 122, ("Merge", "Birleştir"), ("a join", "birleşme"), 7.8, 8.6)
    step(486, 122, ("Approval", "Onay"), ("a person", "bir insan"), 9, 11.4, "b", 112)
    step(630, 122, ("Save", "Kaydet"), "Word, PDF", 11.8, 13, "good", 112)
    wires = [f.wire([(140, 146), (158, 146), (158, 85), (174, 85)]), f.wire([(140, 164), (158, 164), (158, 225), (174, 225)]),
             f.wire([(296, 85), (314, 85), (314, 146), (330, 146)]), f.wire([(296, 225), (314, 225), (314, 164), (330, 164)]),
             f.wire([(452, 155), (484, 155)]), f.wire([(598, 155), (628, 155)])]
    for path, start, end in zip(wires, (1.8, 1.8, 5.2, 7.4, 8.6, 11.4), (2.2, 2.2, 5.7, 7.8, 9, 11.8)):
        f.token(path, start, end, radius=5)
    f.text(236, 40, ("at the same time", "aynı anda"), "s", "middle")
    f.text(176, 277, ("Codex: usage limit → the next model", "Codex: kullanım sınırı → sıradaki model"), "s")
    f.text(176, 294, ("of your order goes on, without waiting", "beklemeden devam eder"), "s")
    f.text(542, 208, ("no program has to", "program açık kalmak"), "s", "middle")
    f.text(542, 224, ("stay open meanwhile", "zorunda değil"), "s", "middle")


@figure(400, ("The states of a step: pending, running, waiting for a limit or for a person, and the ways it ends",
              "Bir adımın durumları: bekliyor, çalışıyor, sınırı ya da insanı bekliyor ve bitiş yolları"), 14)
def step_states(f: Figure) -> None:
    f.box(24, 168, 140, 54, ("pending", "pending"), ("waits for earlier steps", "önceki adımları bekler"))
    f.box(262, 168, 150, 54, "running", ("one attempt", "bir deneme"), "a")
    f.box(262, 62, 150, 54, "waiting_quota", ("usage limit", "kullanım sınırı"), "b")
    f.box(262, 318, 150, 54, "waiting_approval", ("a person decides", "insan karar verir"), "b")
    f.box(24, 318, 140, 54, "skipped", ("branch not taken", "seçilmeyen dal"), "ghost")
    f.box(556, 62, 150, 54, "interrupted", ("the program ended", "program kapandı"), "bad")
    f.box(556, 142, 150, 54, "failed", ("no attempt left", "deneme kalmadı"), "bad")
    f.box(556, 230, 150, 54, "succeeded", ("the output is kept", "çıktı saklanır"), "good")
    f.box(556, 318, 150, 54, "rejected", ("with a comment", "bir açıklamayla"), "bad")
    start = f.wire([(164, 195), (260, 195)], "a")
    f.label(212, 187, ("ready", "hazır"))
    f.wire([(94, 222), (94, 316)], dash=True)
    wait = f.wire([(130, 222), (130, 270), (337, 270), (337, 316)])
    f.label(234, 262, ("an approval step", "onay adımı"))
    hit = f.wire([(312, 168), (312, 118)], "b")
    f.label(304, 146, ("limit", "sınır"), "end")
    reset = f.wire([(362, 116), (362, 166)], "a")
    f.label(370, 146, ("it resets", "sınır kalkar"), "start")
    f.wire([(412, 184), (486, 184), (486, 89), (554, 89)], "bad")
    f.wire([(412, 184), (486, 184), (486, 169), (554, 169)], "bad")
    done = f.wire([(412, 206), (486, 206), (486, 250), (554, 250)], "good")
    yes = f.wire([(412, 335), (500, 335), (500, 266), (554, 266)], "good")
    f.label(456, 327, ("yes", "evet"))
    f.wire([(412, 356), (554, 356)], "bad")
    f.label(483, 372, ("no", "hayır"))
    again = f.wire([(706, 169), (732, 169), (732, 30), (94, 30), (94, 166)], "a", dash=True)
    f.wire([(706, 89), (732, 89)], "a", dash=True, head=False)
    f.label(420, 22 + 12, ("Resume: finished steps stay, the others run again", "Devam ettir: biten adımlar kalır, ötekiler yeniden çalışır"))
    for path, a, b, kind in ((start, .3, 1.3, "a"), (hit, 1.8, 2.5, "b"), (reset, 4, 4.7, "a"), (done, 5.3, 6.6, "good"), (wait, 7.2, 8.4, "b"), (yes, 9.2, 10.3, "good"), (again, 11, 13.6, "a")):
        f.token(path, a, b, kind)
    f.lit(262, 62, 150, 54, 2.5, 4, "b")
    f.lit(262, 318, 150, 54, 8.4, 9.2, "b")


# --- parallel work ----------------------------------------------------------------------------------------------------

@figure(424, ("Chat A works in the folder; chat B starts later, works in a copy, and its changes are joined into the folder at the end",
              "A sohbeti klasörde çalışır; sonra başlayan B bir kopyada çalışır ve değişiklikleri sonda klasörle birleşir"), 13)
def second_chat(f: Figure) -> None:
    lanes = ((76, ("Chat A", "A sohbeti")), (152, ("The folder", "Klasör")), (228, ("The copy", "Kopya")), (292, ("Chat B", "B sohbeti")))
    f.text(128, 32, ("time →", "zaman →"), "s")
    for y, name in lanes:
        f.text(24, y + 4, name, "t")
    f.bar(128, 58, 608, 32, ("works in the folder itself", "klasörün kendisinde çalışır"), .2, 11.4)
    f.rect(128, 134, 608, 32, "box", 7)
    f.text(142, 154.5, "app.py", "m")
    f.rect(292, 212, 250, 32, "b", 7)
    f.text(306, 232.5, "app.py", "m")
    f.bar(292, 276, 250, 32, ("works in its copy", "kopyasında çalışır"), 3.3, 7.9, "b")
    for x, start in ((226, 1.6), (430, 5.4)):
        f.token(f.wire([(x, 90), (x, 132)], "a"), start, start + .6)
    made = f.wire([(312, 166), (312, 210)], "b")
    f.wire([(360, 276), (360, 246)], "b")
    f.wire([(470, 276), (470, 246)], "b")
    land = f.wire([(528, 212), (528, 168)], "good")
    note = f.wire([(628, 134), (628, 92)], "b")
    f.token(made, 2.8, 3.4, "b")
    f.token(land, 8.1, 8.8, "good")
    f.token(note, 9.3, 9.9, "b")
    f.lit(292, 134, 444, 32, 8.1, 9.3, "good", 7)
    for x, y, n, kind in ((206, 112, 1, "a"), (292, 189, 2, "b"), (415, 262, 3, "b"), (548, 189, 4, "good"), (648, 112, 5, "b")):
        f.badge(x, y, n, kind)
    steps = ((1, ("A saves files while it works", "A çalışırken dosya kaydeder"), "a"), (2, ("B's message comes: Mehteran copies the folder", "B'nin mesajı gelir: Mehteran klasörü kopyalar"), "b"),
             (3, ("B changes only its copy", "B yalnızca kopyasını değiştirir"), "b"), (4, ("B ends: joined line by line, under the folder's lock", "B biter: klasör kilitlenir, satırlar birleşir"), "good"),
             (5, ("A hears which files changed", "A hangi dosyaların değiştiğini öğrenir"), "b"))
    for n, (number, text, kind) in enumerate(steps):
        x, y = 34 + 366 * (n % 2), 342 + 27 * (n // 2)
        f.badge(x, y, number, kind)
        f.text(x + 18, y + 4, text, "s")


@figure(404, ("Changes in different lines are joined; changes of the same line leave the folder as it is and go to the reply",
              "Farklı satırlardaki değişiklikler birleşir; aynı satır değiştiyse klasör olduğu gibi kalır ve değişiklik yanıta gider"), 12)
def three_way(f: Figure) -> None:
    def sheet(x, y, title, rows, changed, kind):
        f.rect(x, y, 158, 108, "box", 8)
        f.text(x + 12, y + 20, title, "s")
        for n, row in enumerate(rows):
            if n in changed:
                f.rect(x + 8, y + 29 + n * 18, 142, 17, changed[n], 4)
            f.text(x + 16, y + 41.5 + n * 18, row, "m")
    names = (("As the copy began", "Kopya başlarken"), ("The folder now", "Klasörün şimdiki hâli"), ("The copy at its end", "Kopyanın son hâli"))
    first, last = ["apple  3", "pear   4", "fig    2", "plum   6"], None
    for case, (top, folder, copy, last, marks) in enumerate((
            (48, ["apple  5", *first[1:]], [*first[:3], "plum   7"], ["apple  5", *first[1:3], "plum   7"], {0: "a", 3: "b"}),
            (236, [first[0], "pear   5", *first[2:]], [first[0], "pear   9", *first[2:]], [first[0], "pear   5", *first[2:]], {1: "a"}))):
        f.text(20, top - 14, (("Different lines: both changes come in", "Farklı satırlar: iki değişiklik de gelir"),
                              ("The same line: nothing is put in", "Aynı satır: hiçbir şey eklenmez"))[case], "t")
        sheet(20, top, names[0], first, {}, "")
        sheet(200, top, names[1], folder, {0: "a"} if not case else {1: "a"}, "a")
        sheet(380, top, names[2], copy, {3: "b"} if not case else {1: "b"}, "b")
        f.wire([(540, top + 54), (578, top + 54)], "good" if not case else "bad")
        sheet(582, top, ("The folder after", "Klasörün yeni hâli"), last, marks, "")
        at = case * 5.6
        f.lit(20, top, 158, 108, at + .3, at + 1.3, "a", 8)
        f.lit(200, top, 158, 108, at + 1.5, at + 2.8, "a", 8)
        f.lit(380, top, 158, 108, at + 1.5, at + 2.8, "b", 8)
        f.lit(582, top, 158, 108, at + 3.2, at + 5.2, "bad" if case else "good", 8)
    f.text(20, 372, ("The reply names the file, shows the change “pear 9”, and keeps its own version of the file.", "Yanıt dosyanın adını verir, “pear 9” değişikliğini gösterir ve dosyanın kendi sürümünü saklar."), "s")
    f.text(20, 389, ("The change of the folder is never written over.", "Klasördeki değişikliğin üzerine hiçbir zaman yazılmaz."), "s")


@figure(330, ("While a change comes in, each file gets up to three steps; each step belongs to the chat that made it",
              "Değişiklik gelirken her dosyanın en çok üç adımı olur; her adım onu yapan sohbete yazılır"), 11)
def three_steps(f: Figure) -> None:
    f.rect(20, 42, 720, 116, "ghost", 12)
    f.text(36, 34, ("The lock of the folder is held from the first look to the last", "Klasörün kilidi ilk bakıştan son bakışa kadar tutulur"), "s")
    marks = ((("Last look", "Son bakış"), "v1"), (("Found", "Bulunan"), "v2"), (("Written", "Yazılan"), "v3"), (("Next look", "Sonraki bakış"), "v4"))
    xs = (90, 284, 478, 672)
    for (name, version), x in zip(marks, xs):
        f.add(f'<circle cx="{x}" cy="102" r="17" class="box"/>')
        f.text(x, 106, version, "m", "middle")
        f.text(x, 142, name, "s", "middle")
    parts = ((("A saved", "A kaydetti"), "a"), (("B comes in", "B geliyor"), "b"), (("A saved again", "A yine kaydetti"), "a"))
    for n, ((name, kind), x, end) in enumerate(zip(parts, xs, xs[1:])):
        path = f.wire([(x + 19, 102), (end - 20, 102)], kind)
        f.label((x + end) / 2, 90, name)
        f.token(path, n * 2 + .5, n * 2 + 1.8, kind)
        f.wire([((x + end) / 2, 114), ((x + end) / 2, 206)], kind, dash=True)
    f.text(20, 192, ("The log of the undo", "Geri alma günlüğü"), "t")
    boxes = ((("Part of A", "A'nın parçası"), "v1 → v2", "a"), (("Entry of B", "B'nin kaydı"), "v2 → v3", "b"), (("Part of A", "A'nın parçası"), "v3 → v4", "a"))
    for n, ((title, line, kind), x) in enumerate(zip(boxes, (112, 306, 500))):
        f.box(x, 208, 150, 56, title, line, kind, mono=True)
        f.lit(x, 208, 150, 56, n * 2 + 1.8, n * 2 + 3.2, kind)
    f.text(W / 2, 294, ("So an undo of B keeps what A saved in the same file in the same moment,", "Böylece B'yi geri almak, A'nın aynı anda aynı dosyaya kaydettiğini korur;"), "s", "middle")
    f.text(W / 2, 311, ("unless A built on it later: then both go back together.", "A sonradan üstüne yazdıysa ikisi birlikte geri alınır."), "s", "middle")


@figure(330, ("A killed process leaves some files written; the next start reads the plan and writes the rest",
              "Zorla kapanan süreç dosyaların bir bölümünü yazmıştır; sonraki açılış planı okur ve kalanını yazar"), 13)
def crash(f: Figure) -> None:
    f.box(20, 44, 150, 72, "landing.json", [("the plan: every file,", "plan: her dosyanın"), ("before and after", "önceki ve yeni hâli")], "a")
    f.badge(20, 44, 1)
    f.text(224, 34, ("The process that brings a change in", "Değişikliği getiren süreç"), "t")
    f.text(224, 186, ("The next start of Mehteran", "Mehteran'ın sonraki açılışı"), "t")
    f.rect(206, 44, 534, 72, "plain")
    f.rect(206, 196, 534, 72, "plain")
    for row, top in enumerate((58, 210)):
        for n in range(6):
            x = 222 + n * 62
            f.rect(x, top, 50, 44, "box", 6)
            f.text(x + 25, top + 18, f"n{n + 1}.py", "m", "middle")
            f.rect(x + 7, top + 28, 36, 7, "plain", 3)
            if not row and n < 3:
                f.grow(x + 7, top + 28, 36, 7, 1.4 + n * .8, 2 + n * .8, "a", 3)
            elif row:
                f.grow(x + 7, top + 28, 36, 7, 6.4 if n < 3 else 6.6 + (n - 2) * .8, 6.5 if n < 3 else 7.2 + (n - 2) * .8, "a" if n < 3 else "good", 3)
    f.add('<path d="M414 48L402 82L413 82L404 112L428 74L416 74L424 48Z" class="cbad" transform="translate(-13 0)"/>')
    f.text(662, 76, ("Killed here:", "Burada kapandı:"), "t", "middle")
    f.text(662, 94, ("3 of 6 files", "6 dosyanın 3'ü"), "s", "middle")
    f.badge(206, 44, 2)
    f.badge(206, 196, 3, "good")
    f.token(f.wire([(95, 116), (95, 232), (204, 232)], "good"), 5, 6.3, "good")
    f.label(95, 176, "finish()", kind="m")
    f.text(662, 228, ("All 6 files,", "6 dosyanın hepsi,"), "t", "middle")
    f.text(662, 246, ("with their undo", "geri almasıyla"), "s", "middle")
    f.lit(206, 44, 534, 72, 3.8, 5, "bad")
    f.lit(206, 196, 534, 72, 9.8, 12, "good")
    f.text(W / 2, 297, ("A file that you changed after the stop is joined by the same rules, or stays as it is.", "Kapanmadan sonra değiştirdiğiniz dosya aynı kurallarla birleşir ya da olduğu gibi kalır."), "s", "middle")
    f.text(W / 2, 314, ("When the entry is already closed, the plan is not done again.", "Kayıt zaten kapanmışsa plan yeniden uygulanmaz."), "s", "middle")


@figure(470, ("Chat A reads a price, chat B changes it, Mehteran tells A with its next tool call, and A reads the file again",
              "A sohbeti fiyatı okur, B değiştirir, Mehteran bunu A'ya sonraki araç çağrısında söyler ve A dosyayı yeniden okur"), 15)
def news(f: Figure) -> None:
    lines = ((100, ("Chat A", "A sohbeti"), "a"), (286, "Mehteran", "box"), (474, "prices.txt", "box"), (660, ("Chat B", "B sohbeti"), "b"))
    for x, name, kind in lines:
        f.add(f'<path d="M{x} 54L{x} 440" class="w dash"/>')
        f.box(x - 64, 20, 128, 34, name, kind=kind)
    steps = ((86, 474, 102, ("reads: pear 4", "okur: pear 4"), "a", 288), (134, 660, 288, ("its reply ends: pear 10 in its copy", "yanıtı biter: kopyasında pear 10"), "b", 474),
             (182, 288, 472, ("joins it in", "klasöre ekler"), "good", 380), (252, 102, 284, ("a tool call ends", "bir araç çağrısı biter"), "", 193),
             (300, 284, 102, ("changed: prices.txt", "changed: prices.txt"), "b", 193), (348, 474, 102, ("reads again: pear 10", "yeniden okur: pear 10"), "a", 288),
             (396, 102, 472, ("writes the right total", "doğru toplamı yazar"), "good", 288))
    for n, (y, x, end, text, kind, at) in enumerate(steps):
        path = f.wire([(x, y), (end, y)], kind)
        f.label(at, y - 8, text, kind="m halo" if n == 4 else "s")
        f.token(path, n * 1.9 + .3, n * 1.9 + 1.5, kind or "a")
    f.rect(300, 200, 160, 34, "b", 7)
    f.text(380, 221, ("a note for A waits", "A için not bekler"), "s", "middle")
    f.lit(300, 200, 160, 34, 5.3, 7.9, "b", 7)
    f.rect(20, 120, 68, 200, "plain", 8)
    f.text(54, 180, ("knows", "bildiği"), "s", "middle")
    f.text(54, 197, "pear 4", "m", "middle")
    f.text(54, 232, ("(old", "(artık"), "s", "middle")
    f.text(54, 248, ("by now)", "eski)"), "s", "middle")
    f.text(W / 2, 459, ("The note has the name of the file and the kind of the change, never the content or the other chat.", "Notta dosyanın adı ve değişikliğin türü vardır; içerik ve öteki sohbet yoktur."), "s", "middle")


@figure(352, ("Before, two leads could wait for each other's place for ever; now a task takes a place beside the leads that wait",
              "Eskiden iki Mehterbaşı birbirinin yerini sonsuza kadar bekleyebilirdi; şimdi görev, bekleyenlerin yanında yer alır"), 10)
def places(f: Figure) -> None:
    for side, (x, title) in enumerate(((16, ("Before: both wait for ever", "Önce: ikisi de sonsuza kadar bekler")), (392, ("Now: the task has a place beside", "Şimdi: görevin yanda yeri var")))):
        f.rect(x, 16, 352, 268, "ghost", 12)
        f.text(x + 176, 42, title, "t", "middle")
        for n, tool in enumerate(("Claude Code", "Codex")):
            left = x + 16 + n * 166
            f.rect(left, 58, 154, 210, "plain")
            f.text(left + 77, 80, tool, "t", "middle")
            f.box(left + 12, 92, 130, 48, (("Lead A", "Mehterbaşı A"), ("Lead B", "Mehterbaşı B"))[n], ("holds the place", "yeri tutar"), "ab"[n])
            if side:
                f.box(left + 12, 196, 130, 48, (("Task of B", "B'nin görevi"), ("Task of A", "A'nın görevi"))[n], ("a place beside", "yandaki yer"), "ba"[n])
                f.lit(left + 12, 196, 130, 48, 3.2, 7.5, "good")
            else:
                f.box(left + 12, 196, 130, 48, (("Task of B", "B'nin görevi"), ("Task of A", "A'nın görevi"))[n], ("no place free", "boş yer yok"), "ghost")
    for x, kind in ((16, "bad"), (392, "good")):
        one = f.wire([(x + 93, 140), (x + 93, 168), (x + 240, 168), (x + 240, 194)], kind)
        two = f.wire([(x + 276, 140), (x + 276, 180), (x + 112, 180), (x + 112, 194)], kind)
        f.token(one, .8, 3, kind)
        f.token(two, .8, 3, kind)
    f.text(W / 2, 312, ("The place beside is given only when all places are held by leads that have a task waiting or working.",
                        "Yandaki yer, ancak bütün yerleri görevi bekleyen ya da süren Mehterbaşılar tutuyorsa verilir."), "s", "middle")
    f.text(W / 2, 330, ("A task gives no tasks, so it waits for nobody and its place becomes free again.", "Görev başka görev veremez; kimseyi beklemez ve yeri yeniden boşalır."), "s", "middle")


@figure(376, ("The lead works on its own part while tasks change files in copies; a reading task starts after them and sees their changes",
              "Mehterbaşı kendi bölümünü yaparken görevler kopyalarda dosya değiştirir; okuyan görev onlardan sonra başlar ve değişiklikleri görür"), 14)
def team_time(f: Figure) -> None:
    rows = ((58, ("The lead", "Mehterbaşı"), ("Claude Code", "Claude Code")), (122, ("Task 1, edits", "Görev 1, değiştirir"), "Codex"), (176, ("Task 2, edits", "Görev 2, değiştirir"), "Antigravity"),
            (230, ("Task 3, reads", "Görev 3, okur"), ("a local model", "yerel model")), (300, ("The folder", "Klasör"), ""))
    for y, name, tool in rows:
        f.text(20, y + (0 if tool else 4), name, "t")
        if tool:
            f.text(20, y + 16, tool, "s")
    def bar(x, y, w, text, start, end, kind):
        f.bar(x, y, w, 30, text, start, end, kind)
    scale = lambda second: 160 + second * 41.5  # noqa: E731
    ends = [f.wire([(scale(second) - 8, y), (scale(second) - 8, 282)], "good") for second, y in ((5, 138), (6.4, 192))]
    bar(scale(0), 44, scale(5.2) - scale(0), ("its own part", "kendi bölümü"), .1, 5.2, "a")
    f.rect(scale(5.2) + 4, 44, scale(9.6) - scale(5.2) - 8, 30, "ghost", 7)
    f.text((scale(5.2) + scale(9.6)) / 2, 63.5, ("waits for the tasks", "görevleri bekler"), "s", "middle")
    bar(scale(9.6), 44, 740 - scale(9.6), ("checks, answers", "denetler, yanıtlar"), 9.6, 13.4, "a")
    bar(scale(1.2), 108, scale(5) - scale(1.2), ("in a copy", "kopyada"), 1.2, 5, "b")
    bar(scale(1.2), 162, scale(6.4) - scale(1.2), ("in another copy", "başka bir kopyada"), 1.2, 6.4, "b")
    bar(scale(6.8), 216, scale(9.4) - scale(6.8), ("reads", "okur"), 6.8, 9.4, "good")
    f.rect(scale(0), 284, 740 - scale(0), 32, "box", 7)
    f.text(scale(0) + 12, 304.5, ("one undo for everything", "hepsi için tek geri alma"), "s")
    give = f.wire([(scale(.9), 74), (scale(.9), 177), (scale(1.2) - 2, 177)], "a")
    f.wire([(scale(.9), 123), (scale(1.2) - 2, 123)], "a")
    f.token(give, .5, 1.2)
    f.label(scale(.9) + 9, 96, "give_tasks", "start", "m")
    for path, start in zip(ends, (5, 6.4)):
        f.token(path, start, start + .5, "good")
    f.token(f.wire([(scale(8.2), 284), (scale(8.2), 248)], "a"), 7, 7.5)
    f.label(scale(8.2) + 8, 270, ("sees both changes", "iki değişikliği görür"), "start")
    f.text(W / 2, 343, ("At most 8 tasks for a message, 4 at the same time, 15 minutes each.", "Bir mesajda en çok 8 görev; aynı anda 4; her biri en çok 15 dakika."), "s", "middle")
    f.text(W / 2, 360, ("A task that fails or is stopped puts nothing into the folder.", "Hata veren ya da durdurulan görev klasöre hiçbir şey eklemez."), "s", "middle")


@figure(440, ("Claude Code meets its usage limit; Mehteran asks four questions, and Codex goes on with the text, the steps and the files that are there",
              "Claude Code kullanım sınırına gelir; Mehteran dört soru sorar ve Codex eldeki metin, adımlar ve dosyalarla sürdürür"), 15)
def handover(f: Figure) -> None:
    for y, name, tool in ((58, ("1st attempt", "1. deneme"), "Claude Code"), (306, ("2nd attempt", "2. deneme"), "Codex")):
        f.text(20, y, name, "t")
        f.text(20, y + 16, tool, "s")
    f.text(20, 375, ("The folder", "Klasör"), "t")
    f.bar(130, 44, 300, 30, ("reads, edits, runs the tests", "okur, değiştirir, testleri çalıştırır"), .2, 4, "a")
    f.box(438, 44, 144, 30, ("usage limit", "kullanım sınırı"), kind="bad")
    f.lit(438, 44, 144, 30, 4, 6, "bad")
    f.rect(164, 104, 292, 152, "plain")
    f.text(178, 127, ("Mehteran asks", "Mehteran sorar"), "t")
    questions = (("Is the model “auto”, or did you allow it?", "Model “auto” mu ya da izin verdiniz mi?"), ("Is no command left without a result?", "Her komutun sonucu belli mi?"),
                 ("Is there a tool that was not tried yet?", "Henüz denenmemiş bir araç var mı?"), ("May it do this, at no cost and as private?", "Hakkı var mı; ücretsiz ve aynı gizlilikte mi?"))
    for n, question in enumerate(questions):
        f.badge(188, 148 + n * 27, n + 1)
        f.text(206, 152 + n * 27, question, "s")
        f.lit(174, 137 + n * 27, 274, 22, 5.4 + n * .5, 6 + n * .5, "a", 6)
    f.box(492, 104, 248, 92, ("What goes along, as data", "Birlikte giden, veri olarak"), (("the text so far", "o ana kadarki metin"), ("the steps and the results of tasks", "adımlar ve görev sonuçları"),
          ("the names of the changed files", "değişen dosyaların adları")), "b")
    f.text(616, 218, ("The conversation goes too,", "Sohbet de gider;"), "s", "middle")
    f.text(616, 234, ("as for any model that is new to it.", "sohbete yeni katılan her modelde olduğu gibi."), "s", "middle")
    down = f.wire([(510, 74), (510, 89), (310, 89), (310, 102)], "bad")
    over = f.wire([(456, 150), (490, 150)], "a")
    f.label(473, 142, ("yes", "evet"))
    stop = f.wire([(200, 256), (200, 278)], "bad")
    f.label(208, 273, ("a no: the reply stops and says when the limit resets", "bir hayır: yanıt durur, sınırın ne zaman açılacağını söyler"), "start")
    begin = f.wire([(740, 170), (752, 170), (752, 274), (620, 274), (620, 290)], "a")
    f.bar(430, 292, 310, 30, ("looks at the files, goes on, answers", "dosyalara bakar, sürdürür, yanıtlar"), 8.6, 13.4, "b")
    f.rect(130, 354, 610, 32, "box", 7)
    f.text(142, 374.5, ("the same folder or the same copy · one undo for both", "aynı klasör ya da aynı kopya · ikisi için tek geri alma"), "s")
    f.wire([(146, 74), (146, 352)], "good", dash=True)
    f.wire([(585, 322), (585, 352)], "good")
    for path, start, end, kind in ((down, 4.4, 5.3, "bad"), (over, 7.4, 7.8, "a"), (begin, 7.9, 8.6, "a")):
        f.token(path, start, end, kind)
    f.text(W / 2, 410, ("Each tool is tried once for a message. The reply names both, and keeps what the first one did.",
                        "Her araç bir mesajda bir kez denenir. Yanıt ikisini de söyler ve ilkinin yaptığını saklar."), "s", "middle")


# --- safety ---------------------------------------------------------------------------------------------------------

@figure(560, ("The questions that decide on a command, in their order, and the sandbox around a command that runs",
              "Bir komuta karar veren sorular, sırasıyla; ve çalışan komutun çevresindeki korumalı alan"), 15)
def command(f: Figure) -> None:
    f.rect(30, 20, 330, 32, "plain", 16)
    f.text(195, 40.5, ("A model wants to run a command", "Bir model komut çalıştırmak istiyor"), "t", "middle")
    asks = ((("Commands off, or longer than 4,000 characters?", "Komutlar kapalı ya da 4.000 karakterden uzun mu?"), ("Refused", "Reddedilir"), "bad"),
            (("Does it name Mehteran's data folder?", "Mehteran'ın veri klasörünü mü anıyor?"), ("Refused: your keys are there", "Reddedilir: anahtarlarınız orada"), "bad"),
            (("Did the user allow it for always?", "Kullanıcı hep izin verdi mi?"), ("Runs", "Çalışır"), "good"),
            (("Does nobody watch (a schedule)?", "İzleyen yok mu (zamanlanmış)?"), ("Refused", "Reddedilir"), "bad"),
            (("“Auto”, and known to be harmless?", "“Otomatik” ve zararsız olduğu biliniyor mu?"), ("Runs", "Çalışır"), "good"),
            (("“Auto” in Claude Code?", "Claude Code'da “Otomatik” mi?"), ("Its own safety check decides", "Kendi güvenlik denetimi karar verir"), "a"))
    f.wire([(195, 52), (195, 74)])
    for n, (ask, answer, kind) in enumerate(asks):
        y = 76 + n * 56
        f.rect(30, y, 330, 36)
        f.text(195, y + 22.5, ask, "", "middle")
        f.rect(440, y, 296, 36, kind)
        f.text(588, y + 22.5, answer, "t", "middle")
        yes = f.wire([(360, y + 18), (438, y + 18)], kind)
        f.label(398, y + 11, ("yes", "evet"))
        f.wire([(195, y + 36), (195, y + 54)])
        f.lit(30, y, 330, 36, n * 1.4 + .4, n * 1.4 + 1.6)
        if n < 5:
            f.token(f"M195 {y + 36}L195 {y + 56}", n * 1.4 + 1.5, n * 1.4 + 1.9)
        else:
            f.token(f"M195 {y + 36}L195 {y + 56}", 8.6, 9)
        del yes
    f.label(206, 76 + 47, ("no", "hayır"), "start")
    f.box(30, 412, 330, 54, ("A card: you decide", "Kart: siz karar verirsiniz"), ("no answer in 10 minutes: refused", "10 dakikada yanıt yoksa reddedilir"), "b")
    f.lit(30, 412, 330, 54, 9, 11, "b")
    go = f.wire([(360, 439), (438, 439)], "good")
    f.label(398, 431, ("allow", "izin"))
    f.token(go, 11, 11.8, "good")
    f.rect(440, 412, 296, 84, "good")
    f.text(588, 433, ("In the sandbox (macOS)", "Korumalı alanda (macOS)"), "t", "middle")
    for n, line in enumerate((("no network, writes only in the folder", "ağ yok, yalnızca klasöre yazar"), ("and the tool's temporary folder", "ve aracın geçici klasörüne"), ("every command that runs, if it is on", "açıksa çalışan her komut için"))):
        f.text(588, 451 + n * 16, line, "s", "middle")
    f.lit(440, 412, 296, 84, 11.8, 14, "good")
    f.text(W / 2, 524, ("The questions read the text of a command: they cannot see what a script does inside.", "Sorular komutun metnini okur: bir betiğin içinde ne yaptığını göremez."), "s", "middle")
    f.text(W / 2, 541, ("The sandbox limits the command itself. Any failure of this check refuses the command.", "Korumalı alan komutun kendisini sınırlar. Bu denetim hata verirse komut reddedilir."), "s", "middle")


@figure(322, ("An undo of message A1 takes back the later message of the same chat and a message of another chat that changed the same file",
              "A1 mesajını geri almak, aynı sohbetin sonraki mesajını ve aynı dosyayı sonradan değiştiren başka sohbetin mesajını da geri alır"), 11)
def undo_rule(f: Figure) -> None:
    cards = (("A1", ("Chat A", "A sohbeti"), ("a.txt", "b.txt"), True), ("B1", ("Chat B", "B sohbeti"), ("c.txt",), False), ("B2", ("Chat B", "B sohbeti"), ("a.txt", "d.txt"), True),
             ("A2", ("Chat A", "A sohbeti"), ("e.txt",), True), ("C1", ("Chat C", "C sohbeti"), ("f.txt",), False))
    f.text(20, 34, ("Messages that changed the folder, oldest first", "Klasörü değiştiren mesajlar, eskiden yeniye"), "s")
    for n, (name, chat, files, back) in enumerate(cards):
        x = 20 + n * 147
        f.rect(x, 102, 132, 112, "bad" if back else "box")
        f.text(x + 14, 126, name, "t")
        f.text(x + 118, 126, chat, "s", "end")
        for k, file in enumerate(files):
            f.text(x + 14, 150 + k * 17, file, "m")
        f.text(x + 14, 200, ("goes back", "geri alınır") if back else ("stays", "kalır"), "s")
        if back:
            start = {"A1": .6, "B2": 4.6, "A2": 2.8}[name]
            f.lit(x, 102, 132, 112, start, 9.5, "bad")
    same = f.wire([(86, 102), (86, 62), (527, 62), (527, 100)], "bad")
    f.label(306, 54, ("same chat, later", "aynı sohbet, daha sonra"))
    file = f.wire([(86, 214), (86, 250), (380, 250), (380, 216)], "bad")
    f.label(233, 266, ("the same file, changed later: a.txt", "aynı dosya, sonradan değişmiş: a.txt"))
    f.token(same, 1.4, 2.8, "bad")
    f.token(file, 3.2, 4.6, "bad")
    f.text(W / 2, 302, ("B2 goes back as a whole, and its file d.txt counts for the rule too. Your list before the undo names the files.",
                        "B2 bütünüyle geri alınır ve d.txt dosyası da kurala girer. Geri almadan önceki liste dosyaları gösterir."), "s", "middle")


@figure(372, ("A fact comes from the user or waits for a yes; each call gets the facts that its model may see",
              "Bir bilgi kullanıcıdan gelir ya da onay bekler; her çağrı, modelinin görebileceği bilgileri alır"), 13)
def memory_flow(f: Figure) -> None:
    f.box(20, 40, 166, 54, ("You write a fact", "Bir bilgi yazarsınız"), ("enabled at once", "hemen açılır"), "a")
    f.box(20, 132, 166, 54, ("A model proposes one", "Bir model önerir"), ("“MEMORY: …”", "“MEMORY: …”"), "b")
    f.box(20, 232, 166, 70, ("Your yes", "Onayınız"), [("until then no model", "o zamana kadar hiçbir"), ("receives it", "model onu almaz")], "b")
    f.rect(262, 96, 172, 150, "plain")
    f.text(348, 122, "memory.json", "m", "middle")
    for n, (name, kind) in enumerate(((("for every model", "her model için"), "a"), (("for every model", "her model için"), "a"), (("local models only", "yalnızca yerel"), "good"))):
        f.rect(278, 136 + n * 34, 140, 26, kind, 6)
        f.text(348, 153.5 + n * 34, name, "s", "middle")
    add = f.wire([(186, 67), (222, 67), (222, 130), (260, 130)], "a")
    propose = f.wire([(103, 186), (103, 230)], "b")
    yes = f.wire([(186, 267), (222, 267), (222, 212), (260, 212)], "b")
    f.box(526, 32, 214, 62, ("A model at a provider", "Sağlayıcıdaki bir model"), [("the two blue facts", "iki mavi bilgi")], "a")
    f.box(526, 142, 214, 62, ("A model on this computer", "Bu bilgisayardaki model"), [("all three", "üçü de")], "good")
    f.box(526, 252, 214, 62, ("Agent step, condition", "Ajan adımı, koşul"), [("none", "hiçbiri")], "ghost")
    cloud = f.wire([(434, 140), (480, 140), (480, 63), (524, 63)], "a")
    local = f.wire([(434, 173), (524, 173)], "good")
    f.wire([(434, 206), (480, 206), (480, 283), (502, 283)], dash=True, head=False)
    f.add('<path d="M504 276L518 290M518 276L504 290" class="w wbad" style="stroke-width:2.6"/>')
    for path, a, b, kind in ((add, .3, 1.5, "a"), (propose, 2, 2.8, "b"), (yes, 4.4, 5.6, "b"), (cloud, 6.6, 7.9, "a"), (local, 8.4, 9.4, "good")):
        f.token(path, a, b, kind)
    f.lit(20, 232, 166, 70, 2.8, 4.4, "b")
    f.lit(526, 32, 214, 62, 7.9, 9.4, "a")
    f.lit(526, 142, 214, 62, 9.4, 11, "good")
    f.text(W / 2, 338, ("A local model that leads a team with outside models, or has connections, counts as a model at a provider:", "Dış modelli bir takımı yöneten ya da bağlantısı olan yerel model, sağlayıcıdaki model sayılır:"), "s", "middle")
    f.text(W / 2, 355, ("it could send on what it knows.", "bildiğini dışarı iletebilir."), "s", "middle")


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    for name, (draw, height, alt, seconds) in FIGURES.items():
        for lang in ("en", "tr"):
            f = Figure(name, lang, height, alt, seconds)
            draw(f)
            (OUT / f"{name}-{lang}.svg").write_text(f.svg(), encoding="utf-8")
    print(f"{2 * len(FIGURES)} figures in {OUT}")


if __name__ == "__main__":
    main()
