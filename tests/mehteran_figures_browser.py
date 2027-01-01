"""Run with Playwright and local Chrome: python tests/mehteran_figures_browser.py [screenshot folder [part of the loop, 0 to 1]].

The figures of the documentation (scripts/docs_figures.py): the files are as the script draws them, no text leaves its box or the picture, no
text lies on another one, every figure moves, and it stands still for a reader who asked for less motion.
"""

import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import docs_figures  # noqa: E402

SHOTS = Path(sys.argv[1]) if len(sys.argv) > 1 else None
CHECK = """() => {
  const svg = document.documentElement, [, , W, H] = svg.getAttribute("viewBox").split(" ").map(Number), bad = [];
  const boxes = [...svg.querySelectorAll("rect.box, rect.plain, rect.ghost, rect[class^=c]")].map((el) => el.getBBox());
  const texts = [...svg.querySelectorAll("text:not([aria-hidden] *)")].map((el) => ({text: el.textContent, b: el.getBBox()}));
  const inside = (b, r, m) => b.x >= r.x + m && b.x + b.width <= r.x + r.width - m && b.y >= r.y - 1 && b.y + b.height <= r.y + r.height + 1;
  for (const {text, b} of texts) {
    if (!inside(b, {x: 0, y: 0, width: W, height: H}, 8)) bad.push("leaves the picture: " + text);
    const x = b.x + b.width / 2, y = b.y + b.height / 2;
    const around = boxes.filter((r) => x > r.x && x < r.x + r.width && y > r.y && y < r.y + r.height).sort((p, q) => p.width * p.height - q.width * q.height)[0];
    if (around && !inside(b, around, 4)) bad.push("leaves its box: " + text);
  }
  texts.forEach(({text, b}, n) => texts.slice(n + 1).forEach(({text: other, b: o}) => {
    if (Math.min(b.x + b.width, o.x + o.width) - Math.max(b.x, o.x) > 1 && Math.min(b.y + b.height, o.y + o.height) - Math.max(b.y, o.y) > 3) bad.push(`on each other: ${text} | ${other}`);
  }));
  return {bad, moving: document.getAnimations().length};
}"""

names = [(name, lang, *spec) for name, spec in docs_figures.FIGURES.items() for lang in ("en", "tr")]
assert sorted(p.name for p in docs_figures.OUT.iterdir()) == sorted(f"{name}-{lang}.svg" for name, lang, *_ in names), "no file is missing or left over"
problems = []
with sync_playwright() as p:
    browser = p.chromium.launch(channel="chrome", headless=True)
    still = browser.new_context(reduced_motion="reduce", viewport={"width": 800, "height": 640}).new_page()
    page = browser.new_context(viewport={"width": 800, "height": 640}).new_page()
    for name, lang, draw, height, alt, seconds in names:
        figure = docs_figures.Figure(name, lang, height, alt, seconds)
        draw(figure)
        path = docs_figures.OUT / f"{name}-{lang}.svg"
        if path.read_text(encoding="utf-8") != figure.svg():
            problems.append(f"{path.name}: run scripts/docs_figures.py")
        page.goto(path.as_uri())
        found = page.evaluate(CHECK)
        problems += [f"{path.name}: {one}" for one in found["bad"]]
        if not found["moving"]:
            problems.append(f"{path.name}: nothing moves")
        still.goto(path.as_uri())
        if still.evaluate("document.getAnimations().length"):
            problems.append(f"{path.name}: moves for a reader who asked for less motion")
    if SHOTS:
        SHOTS.mkdir(parents=True, exist_ok=True)
        part = float(sys.argv[2]) if len(sys.argv) > 2 else 1
        for scheme in ("light", "dark"):
            sheet = browser.new_context(color_scheme=scheme, viewport={"width": 1560, "height": 3300}).new_page()
            for lang in ("en", "tr"):
                pictures = "".join(f'<iframe src="{(docs_figures.OUT / f"{name}-{lang}.svg").as_uri()}" width="760" height="{spec[1]}"></iframe>' for name, spec in docs_figures.FIGURES.items())
                (SHOTS / "sheet.html").write_text(f"<!doctype html><style>body{{margin:10px;columns:2;color-scheme:light dark;background:Canvas}}iframe{{margin:0 0 10px;display:block;border:0;break-inside:avoid}}</style>{pictures}", encoding="utf-8")
                sheet.goto((SHOTS / "sheet.html").as_uri())
                for frame in sheet.frames[1:]:
                    frame.evaluate("part => document.getAnimations().forEach((a) => { a.pause(); a.currentTime = a.effect.getTiming().duration * Math.min(part, .9999); })", part)
                sheet.screenshot(path=SHOTS / f"figures-{scheme}-{lang}.png", full_page=True)
    browser.close()
assert not problems, "\n" + "\n".join(problems)
print(f"{len(names)} figures: ok")
