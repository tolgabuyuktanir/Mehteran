"""Questions about Mehteran in the chat: the parts of the user guide (docs/en, docs/tr) that fit the user's message go to the model
with it, as data. Mehteran looks them up itself, so every model can answer, also a local one without tools and without the internet.

A message is looked up when it names Mehteran, when the page marks it ("guide": the button "Ask about Mehteran"), or when it follows
such a message. In a folder or a project only the mark counts: there "Mehteran" may be the name of the code that is worked on.
The guide has two languages. A question in another one is matched only by the words that are the same in it (PDF, Codex); when that
says too little, a model with room gets the pages for users as a whole.
"""

from __future__ import annotations

import functools
import json
import math
import re
from pathlib import Path

from . import i18n, nodes, paths
from .project_chats import plain

DOCS = paths.REPO / "docs"
LANGS = ("en", "tr")
NAMED = re.compile(r"\bmehteran", re.I)
BACK = 3              # a message is a follow-up when one of the user's last three was about Mehteran
PIECE = 1200          # characters of one part, about
FOUND = 8
OF_ONE = 3            # parts of one page
CHARS = 9000          # of all parts
WHOLE = 60_000        # of the pages for users, when the words find too little
ENOUGH = 0.45         # the best part has this share of the question's weight, or the words found too little
FOLLOWS = 0.5         # the same for a message that only follows one about Mehteran
STEM = 5              # Turkish and English words are compared by their start: "belleği", "bellekte"
GIVEN = ("The user's message may be about Mehteran, the application in which this chat runs. Mehteran looked in its own user guide; the parts "
         "that fit best are below. When the message is about using Mehteran, answer from them, for a person who uses the application: say what "
         "to do step by step, name the tabs and buttons exactly as the guide writes them, and end with the name of the guide's page, "
         "without a link. Write in the language of the user's message. When the guide does not say it, say so and do not guess. You "
         "cannot press buttons or change settings for the user. When the message is about "
         "something else (the Ottoman military band has the same name), leave these parts aside and do not mention them.")
# Words of a question that say nothing about its subject. Whole words: "zaman" is one, "zamanlarım" (I schedule) is a subject. They also
# tell the language of the question.
COMMON = {lang: frozenset(plain(word) for word in words.split()) for lang, words in {
    "en": "how what where when which who why can could does do did the and for with from into that this there have has are is it its my me an of to "
          "in on was not you your will would should want need use using make making get getting work works working happen happens",
    "tr": "nasıl ne nedir nerede nereden nereye neden niçin niye hangi kim kaç zaman mi mı mu mü var yok bir bu şu ve ile için gibi "
          "olarak olur oluyor yapabilir yapabilirim yapabilirsin yapabiliyor yaparım yapılır yapıyor yapmak yapmalıyım yapar edebilir "
          "edebilirim ederim edilir ediyor istiyorum lazım gerekir gerekiyor gerekli ben bana benim ama daha her çok çalışıyor çalışır "
          "çalışmıyor uygulama uygulamayı uygulamada uygulamanın diyor"}.items()}
ALIKE = {"mac": "macos", "win": "windo"}  # what people write, and the guide's word


def _words(text: str) -> list[str]:
    return re.findall(r"[^\W_]{2,}", plain(text))


def _stem(word: str) -> str:
    return ALIKE.get(word, word[:STEM])


def _stems(text: str) -> list[str]:
    return [_stem(word) for word in _words(text)]


def _subject(text: str) -> list[str]:
    said = [word for word in _words(text) if not any(word in common for common in COMMON.values())]
    return [stem for stem in dict.fromkeys(map(_stem, said)) if stem != "mehte"][:40]


def _cut(text: str) -> list[str]:
    """A long paragraph in parts of about PIECE characters, cut between sentences."""
    out = [""]
    for sentence in re.split(r"(?<=[.!?:;]) (?=\S)", text):
        if out[-1] and len(out[-1]) + len(sentence) > PIECE:
            out.append("")
        out[-1] += (" " if out[-1] else "") + sentence
    return out


def _pieces(name: str, text: str) -> list[dict]:
    """[{page, title, heading, text}] of one page: a heading with what is under it; a long one in several parts."""
    title, out, heading, block = text.split("\n", 1)[0].removeprefix("# ").strip(), [], "", ""

    def end() -> None:
        nonlocal block
        if block.strip():
            out.append({"page": name, "title": title, "heading": heading, "text": block.strip()})
        block = ""
    code = False
    for line in text.split("\n")[1:]:
        code = code != line.startswith("```")
        if not code and (found := re.match(r"#{2,4} (.+)", line)):
            end()
            heading = found[1].strip()
            continue
        if re.match(r"\s*(!\[|<img|<p|</p)", line):
            continue  # a picture
        line = re.sub(r"<img[^>]*>", "", line)
        for part in _cut(line) if len(line) > PIECE and not code else [line]:
            if len(block) + len(part) > PIECE or not code and re.match(r"- \*\*", part):  # "- **Undo**: …" is a subject of its own
                end()
            block += part + "\n"
    end()
    return out


@functools.lru_cache(maxsize=4)
def _index(lang: str, changed: float) -> tuple[list[dict], dict[str, float]]:
    """(the parts of the guide in this language with their words, {word: its weight})."""
    parts: list[dict] = []
    for name in ["README", *(name for group in json.loads((DOCS / "sidebar.json").read_text(encoding="utf-8")) for name in group["pages"])]:
        parts += _pieces(name, (DOCS / lang / f"{name}.md").read_text(encoding="utf-8"))
    seen: dict[str, int] = {}
    for part in parts:
        part["body"], part["head"] = _stems(part["text"]), set(_stems(f"{part['title']} {part['heading']} {' '.join(re.findall(r'^- [*]{2}(.+?)[*]{2}', part['text']))}"))
        for word in {*part["body"], *part["head"]}:
            seen[word] = seen.get(word, 0) + 1
    return parts, {word: math.log(1 + len(parts) / n) for word, n in seen.items()}


def _guide(lang: str) -> tuple[list[dict], dict[str, float]]:
    return _index(lang, (DOCS / "sidebar.json").stat().st_mtime + sum(f.stat().st_mtime for f in (DOCS / lang).glob("*/*.md")))


def find(question: str) -> tuple[float, str, list[dict]]:
    """(how much of the question the best part has, 0 to 1, the language of the guide, its parts, the best first). The language is that
    of the question: its words are in that guide."""
    words, said = _subject(question), _words(question)
    best: tuple[float, str, list[dict]] = (0.0, "tr" if i18n.current() == "tr" else "en", [])
    known = {lang: sum(word in COMMON[lang] for word in said) for lang in LANGS}
    langs = [lang for lang in LANGS if known[lang] == max(known.values())]
    for lang in sorted(langs, key=lambda lang: lang != best[1]):  # the language of the page first: it wins a tie
        parts, weights = _guide(lang)
        rare = math.log(1 + len(parts))
        whole = sum(weights.get(word, rare) for word in words)
        if not whole:
            continue
        scored = []
        for part in parts:
            length = 0.5 + 0.5 * len(part["body"]) / 120
            score = share = 0.0
            for word in words:
                count = part["body"].count(word)
                if count or word in part["head"]:
                    share += weights[word]
                    score += weights[word] * (2.2 * count / (count + 1.2 * length) + (1.2 if word in part["head"] else 0))
            if score:
                # the pages for users come before the reference, which says the same in more words
                scored.append((score * (0.8 if part["page"].startswith("reference/") else 1), share / whole, part))
        scored.sort(key=lambda item: -item[0])
        top = max((share for _, share, _ in scored[:3]), default=0.0)
        if top > best[0]:
            best = (top, lang, [part for _, _, part in scored])
    return best


def _shown(part: dict) -> str:
    under = f" › {part['heading']}" if part["heading"] else ""
    text = re.sub(r"\[([^\]]+)\]\((?!https?:)[^)\s]+\)", r"\1", part["text"])  # a link to a file of the guide leads nowhere in the chat
    return nodes.wrap_data(f"user guide: {part['title']}{under}", text)


def _users(lang: str, chars: int) -> list[str]:
    """The pages for users as a whole, the overview first, as many as fit."""
    out, used = [], 0
    for part in _guide(lang)[0]:
        if part["page"].startswith("reference/"):
            continue
        piece = _shown(part)
        used += len(piece)
        if used > chars:
            break
        out.append(piece)
    return out


def given(messages: list[dict], folder: bool, chars: int) -> str:
    """What the guide has for the user's last message, up to chars; "" when it is not about Mehteran. messages: the conversation with this
    message as its last; folder: the chat works in a folder or a project."""
    asked = [m for m in messages if m["role"] == "user"][-BACK:]

    def about(m: dict) -> bool:
        return m.get("guide") is True or not folder and bool(NAMED.search(m["text"]))
    if not asked or not any(map(about, asked)):
        return ""
    now, direct = asked[-1]["text"][:2000], about(asked[-1])
    try:
        share, lang, parts = find(now)
        if not direct:
            if share < FOLLOWS and len(asked) > 1 and len(_subject(now)) < 4:  # "and on Windows?"
                share, lang, parts = find(f"{asked[-2]['text'][:1000]}\n{now}")
            if share < FOLLOWS:
                return ""
        if share < ENOUGH and (not parts or chars >= WHOLE):
            return "\n\n".join([GIVEN, *_users(lang, min(chars, WHOLE))])
    except (OSError, ValueError, KeyError):
        return ""  # an installation without the documents
    out: list[str] = []
    pages: dict[str, int] = {}
    for part in parts:
        piece = _shown(part)
        if pages.get(part["page"], 0) < OF_ONE and sum(map(len, out)) + len(piece) <= min(chars, CHARS):
            pages[part["page"]] = pages.get(part["page"], 0) + 1
            out.append(piece)
        if len(out) == FOUND:
            break
    return "\n\n".join([GIVEN, *out]) if out else ""
