"""Excel workbooks (.xlsx) and PowerPoint decks (.pptx) from Markdown, and the text of a .pptx file.

Standard library only, like the Word export: a workbook and a deck are zips of XML parts.

- Workbook: one sheet per Markdown table, named after the heading above it. The header row is bold and stays in sight
  (frozen), with a filter. A cell that is a number in the language of the text (1.234,56 in Turkish, 1,234.56 in
  English, 12% or %12) is stored as a number; everything else is text, so a cell is never a formula.
- Deck (16:9): a title slide, then one slide per heading. A line "---" starts a new slide too. Lists are bullets,
  tables are real tables, and the lines of a quote ("> ") are the speaker notes of the slide. A slide after "---" keeps
  the title of the one before it. A heading with no text under it that only groups deeper headings is left out;
  "Slide 1: …", "Slide 2: …" lose their numbers. What comes before the first heading is the cover's subtitle and notes. Text that does not fit gets a smaller font, then a second slide with
  the same title. A picture (mehteran/pictures.py) gets a slide of its own with the title of its heading, as large as
  the slide allows, its caption under it.
- Reading a deck: its slides in order, each as a "## <n>. <title>" section with the text of its shapes and tables,
  and its speaker notes as a quote. Parts are read with the guarded readers of mehteran.common.documents.
"""

from __future__ import annotations

import io
import math
import re
import zipfile
from pathlib import Path
from xml.sax.saxutils import escape

from . import tables
from .common.export import inlines, is_rtl

INVALID = re.compile("[\x00-\x08\x0b\x0c\x0e-\x1f\ufffe\uffff]")
COMMA_DECIMAL = {"tr", "de", "fr", "es", "it", "pt", "ru", "az", "bs", "sq", "id", "nl", "pl", "cs", "sv", "da", "fi",
                 "nb", "uk", "ro", "hu", "el", "hr", "sr", "bg", "sk", "sl", "lt", "lv", "et", "vi", "ca"}
REL = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
PKG = "http://schemas.openxmlformats.org/package/2006/relationships"
CT = "http://schemas.openxmlformats.org/package/2006/content-types"


def _x(text) -> str:
    return escape(INVALID.sub("", str(text)), {'"': "&quot;"})


def _plain(text: str) -> str:
    """A Markdown cell or line without its marks (bold, italic, code, links)."""
    return "".join(value if kind != "note" else f"[^{value}]" for kind, value in inlines(tables.plain_links(text)))


def _zip(parts: dict[str, str | bytes]) -> bytes:
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w", zipfile.ZIP_DEFLATED) as z:
        for name, data in parts.items():
            z.writestr(zipfile.ZipInfo(name, (2024, 1, 1, 0, 0, 0)), data, zipfile.ZIP_DEFLATED)
    return buffer.getvalue()


def _types(defaults: dict, overrides: dict) -> str:
    return (f'<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n<Types xmlns="{CT}">'
            + "".join(f'<Default Extension="{e}" ContentType="{c}"/>' for e, c in defaults.items())
            + "".join(f'<Override PartName="/{p}" ContentType="{c}"/>' for p, c in overrides.items()) + "</Types>")


def _rels(items: list[tuple[str, str, str]]) -> str:
    return (f'<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n<Relationships xmlns="{PKG}">'
            + "".join(f'<Relationship Id="{i}" Type="{REL}/{kind}" Target="{target}"/>' for i, kind, target in items)
            + "</Relationships>")


# --- workbook ---------------------------------------------------------------------------------------------------

def sheets(markdown: str) -> list[tuple[str, list[list[str]]]]:
    """The Markdown tables of the text: [(the heading above it or "", rows)]."""
    text, found = tables.extract(markdown)
    out, heading = [], ""
    for line in text.split("\n"):
        if m := re.match(r"^#{1,6}\s+(.+?)\s*#*\s*$", line):
            heading = _plain(m[1])
        elif line.strip() in found:
            out.append((heading, [[_plain(cell) for cell in row] for row in found[line.strip()]["rows"]]))
    return out


def number(text: str, lang: str) -> tuple[float | int, bool] | None:
    """(the value, whether it is a percentage) when the cell is a number written in the language's way, else None.
    A number with a leading zero ("007") or more than 15 digits stays text: it is a code, not an amount."""
    s = text.strip().replace("\u2212", "-").replace("\u00a0", " ").replace("\u202f", " ")
    percent = s.endswith("%") or s.startswith("%")
    s = s.strip("%").strip()
    dec, group = (",", ".") if lang.split("-")[0].lower() in COMMA_DECIMAL else (".", ",")
    m = re.fullmatch(rf"([+-]?)(\d{{1,3}}(?:[{re.escape(group)} ]\d{{3}})+|\d+)(?:{re.escape(dec)}(\d+))?", s)
    if not m:
        return None
    digits = re.sub(r"\D", "", m[2])
    if (len(digits) > 1 and digits[0] == "0" and not m[3]) or len(digits) + len(m[3] or "") > 15:
        return None
    value = float(f"{m[1]}{digits}.{m[3]}") if m[3] else int(m[1] + digits)
    return (value / 100 if percent else value), percent


def _style(value: tuple[float | int, bool]) -> int:
    """The cell style of a number: 2 = 12%, 3 = 12.5%, 4 = 1,234, 5 = 1,234.56 (shown in the reader's own way)."""
    number_, percent = value
    if percent:
        return 2 if float(number_ * 100).is_integer() else 3
    return 4 if isinstance(number_, int) else 5 if len(repr(number_).split(".")[-1]) <= 2 else 0


def _sheet_name(heading: str, n: int, taken: set[str]) -> str:
    name = " ".join(re.sub(r"[\[\]:*?/\\]", " ", heading).split()).strip("'")[:31].strip() or f"{n}"
    base, k = name, 2
    while name.lower() in taken:
        suffix = f" ({k})"
        name, k = base[:31 - len(suffix)] + suffix, k + 1
    taken.add(name.lower())
    return name


def _column(n: int) -> str:
    out = ""
    while n:
        n, r = divmod(n - 1, 26)
        out = chr(65 + r) + out
    return out


def to_xlsx(found: list[tuple[str, list[list[str]]]], lang: str) -> bytes:
    """A workbook with one sheet per (heading, rows); the first row of each is its header."""
    rtl, taken, parts = is_rtl(lang), set(), {}
    names, defined = [], []
    for n, (heading, rows) in enumerate(found, 1):
        width = max(len(row) for row in rows)
        rows = [row + [""] * (width - len(row)) for row in rows]
        name = _sheet_name(heading, n, taken)
        names.append(name)
        lines = []
        for r, row in enumerate(rows, 1):
            cells = []
            for c, cell in enumerate(row, 1):
                ref = f"{_column(c)}{r}"
                value = number(cell, lang) if r > 1 else None
                style = f' s="{_style(value)}"' if value is not None else ' s="1"' if r == 1 else ""
                if value is not None:
                    cells.append(f'<c r="{ref}"{style}><v>{value[0]!r}</v></c>')
                elif cell:
                    cells.append(f'<c r="{ref}" t="inlineStr"{style}><is><t xml:space="preserve">{_x(cell[:32767])}</t></is></c>')
            lines.append(f'<row r="{r}">{"".join(cells)}</row>')
        last = f"{_column(width)}{len(rows)}"
        widths = [min(60, max(8, max(len(row[c]) for row in rows) + 2)) for c in range(width)]
        cols = "".join(f'<col min="{c}" max="{c}" width="{w}" customWidth="1"/>' for c, w in enumerate(widths, 1))
        view = (' rightToLeft="1"' if rtl else "") + (' tabSelected="1"' if n == 1 else "")
        parts[f"xl/worksheets/sheet{n}.xml"] = (
            '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
            '<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" '
            f'xmlns:r="{REL}"><dimension ref="A1:{last}"/><sheetViews><sheetView workbookViewId="0"{view}>'
            '<pane ySplit="1" topLeftCell="A2" activePane="bottomLeft" state="frozen"/></sheetView></sheetViews>'
            f'<cols>{cols}</cols><sheetData>{"".join(lines)}</sheetData><autoFilter ref="A1:{last}"/></worksheet>')
        quoted = "'" + name.replace("'", "''") + "'"
        defined.append(f'<definedName name="_xlnm._FilterDatabase" localSheetId="{n - 1}" hidden="1">'
                       f'{_x(quoted)}!$A$1:${_column(width)}${len(rows)}</definedName>')
    sheet_list = "".join(f'<sheet name="{_x(name)}" sheetId="{n}" r:id="rId{n}"/>' for n, name in enumerate(names, 1))
    parts["xl/workbook.xml"] = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
        f'<workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" xmlns:r="{REL}">'
        f'<bookViews><workbookView/></bookViews><sheets>{sheet_list}</sheets>'
        f'<definedNames>{"".join(defined)}</definedNames></workbook>')
    parts["xl/styles.xml"] = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
        '<styleSheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">'
        '<fonts count="2"><font><sz val="11"/><name val="Calibri"/></font><font><b/><sz val="11"/><name val="Calibri"/></font></fonts>'
        '<fills count="3"><fill><patternFill patternType="none"/></fill><fill><patternFill patternType="gray125"/></fill>'
        '<fill><patternFill patternType="solid"><fgColor rgb="FFF1F1F1"/><bgColor indexed="64"/></patternFill></fill></fills>'
        '<borders count="1"><border><left/><right/><top/><bottom/><diagonal/></border></borders>'
        '<cellStyleXfs count="1"><xf numFmtId="0" fontId="0" fillId="0" borderId="0"/></cellStyleXfs>'
        '<cellXfs count="6"><xf numFmtId="0" fontId="0" fillId="0" borderId="0" xfId="0"/>'
        '<xf numFmtId="0" fontId="1" fillId="2" borderId="0" xfId="0" applyFont="1" applyFill="1"/>'
        + "".join(f'<xf numFmtId="{f}" fontId="0" fillId="0" borderId="0" xfId="0" applyNumberFormat="1"/>' for f in (9, 10, 3, 4))
        + '</cellXfs>'
        '<cellStyles count="1"><cellStyle name="Normal" xfId="0" builtinId="0"/></cellStyles></styleSheet>')
    parts["xl/_rels/workbook.xml.rels"] = _rels(
        [(f"rId{n}", "worksheet", f"worksheets/sheet{n}.xml") for n in range(1, len(names) + 1)]
        + [(f"rId{len(names) + 1}", "styles", "styles.xml")])
    main = "application/vnd.openxmlformats-officedocument.spreadsheetml"
    return _zip({"[Content_Types].xml": _types(
        {"rels": "application/vnd.openxmlformats-package.relationships+xml", "xml": "application/xml"},
        {"xl/workbook.xml": f"{main}.sheet.main+xml", "xl/styles.xml": f"{main}.styles+xml",
         **{f"xl/worksheets/sheet{n}.xml": f"{main}.worksheet+xml" for n in range(1, len(names) + 1)}}),
        "_rels/.rels": _rels([("rId1", "officeDocument", "xl/workbook.xml")]), **parts})


# --- deck -------------------------------------------------------------------------------------------------------

W, H = 12192000, 6858000  # 16:9, in EMU
MARGIN, TITLE_TOP, TITLE_H = 609600, 365760, 1005840
BODY_TOP = TITLE_TOP + TITLE_H + 182880
BODY_W, BODY_H = W - 2 * MARGIN, H - BODY_TOP - 457200
SIZES = ((24, 9), (20, 11), (18, 13), (16, 15))  # font size (pt) and the lines of text that fit at it
CHARS = 1650  # characters of a line at 1 pt (Arial on the 16:9 body); a line at 24 pt holds about 68
RTL, RTL_P = ' rtl="1"', '<a:pPr rtl="1" algn="r"/>'
TABLE_ROWS = 10  # data rows of a table on one slide; the rest go on to the next one


def _slides(markdown: str, title: str, pictures: dict | None = None) -> tuple[str, list[dict]]:
    """(the deck's title, [{title, items: [(kind, level, text)] or a table or a picture, notes: [text]}])."""
    pictures = pictures or {}
    text, found = tables.extract(markdown)
    lines = text.replace("\r\n", "\n").split("\n")
    slides: list[dict] = []
    deck_title, i, fence = title, 0, False

    def new(heading="", level=9):
        slides.append({"title": heading, "level": level, "items": [], "notes": []})

    while lines and not lines[0].strip():
        lines.pop(0)
    if lines and (m := re.match(r"^#\s+(.+)$", lines[0])):  # "# Title" first: the title slide
        deck_title, lines = _plain(m[1]), lines[1:]
    new()
    paragraph: list[str] = []

    def flush():
        if paragraph:
            slides[-1]["items"].append(("text", 0, _plain(" ".join(paragraph))))
            paragraph.clear()
    for line in lines:
        stripped = line.strip()
        if stripped.startswith(("```", "~~~")):
            flush()
            fence = not fence
            continue
        if fence:
            slides[-1]["items"].append(("code", 0, line.rstrip()))
            continue
        if m := re.match(r"^(#{1,6})\s+(.+?)\s*#*\s*$", line):
            flush()
            new(_plain(m[2]), len(m[1]))
        elif re.fullmatch(r"(-{3,}|\*{3,}|_{3,})", stripped):
            flush()
            new(slides[-1]["title"], slides[-1]["level"])  # the same title: a slide is never left without one
        elif stripped in found:
            flush()
            slides[-1]["items"].append(("table", 0, found[stripped]["rows"]))
        elif stripped in pictures:
            flush()
            picture = pictures[stripped]
            slides[-1]["items"].append(("picture", 0, picture) if picture.drawable(svg=False)
                                       else ("text", 0, picture.alt or picture.caption))
        elif stripped.startswith(">"):
            flush()
            note = _plain(stripped.lstrip(">").strip())
            if note:
                slides[-1]["notes"].append(note)
        elif m := re.match(r"^(\s*)([-*+]|\d+[.)])\s+(.*)$", line):
            flush()
            level = min(2, len(m[1].replace("\t", "  ")) // 2)
            mark = m[2] if m[2][0].isdigit() else ""
            slides[-1]["items"].append(("bullet" if not mark else "number", level, (mark + " " if mark else "") + _plain(m[3])))
        elif not stripped:
            flush()
        else:
            paragraph.append(stripped)
    flush()
    # a heading with nothing of its own that only groups deeper headings ("## Slides", then "### Slide 1: …")
    kept = [s for n, s in enumerate(slides) if s["items"] or s["notes"] or not (
        n + 1 < len(slides) and slides[n + 1]["level"] > s["level"]) and s["title"]]
    kept = [s for s in kept if s["title"] or s["items"] or s["notes"]]
    # "Slide 1: X", "Slide 2: Y": the numbers go when every slide of that level has them in order
    for level in {s["level"] for s in kept}:
        same = [s for s in kept if s["level"] == level and s["title"]]
        found_numbers = [re.match(r"^\S+\s+(\d+)\s*[:.\-–—]\s*(.+)$", s["title"]) for s in same]
        numbers = [int(m[1]) for m in found_numbers] if all(found_numbers) else []
        # 1, 2, 3 in order; a number twice is one slide that "---" or a long text continued
        if len(set(numbers)) > 1 and numbers[0] == 1 and all(b - a in (0, 1) for a, b in zip(numbers, numbers[1:])):
            for s, m in zip(same, found_numbers):
                s["title"] = m[2]
    return deck_title, kept


def _lines(items, chars: int) -> int:
    return sum(max(1, math.ceil(len(text) / max(10, chars - 4 * level))) for _, level, text in items)


def _pages(slide: dict) -> list[dict]:
    """The slide as one or more slides: tables on slides of their own, long text over several."""
    out, run = [], []

    def text_pages(items):
        size = next((pt for pt, fit in SIZES if _lines(items, CHARS // pt) <= fit), None)
        if size:
            return [(size, items)]
        pages, page, pt, fit = [], [], SIZES[-1][0], SIZES[-1][1]
        for item in items:
            if page and _lines(page + [item], CHARS // pt) > fit:
                pages.append((pt, page))
                page = []
            page.append(item)
        return pages + [(pt, page)] if page else pages
    for item in slide["items"] + [("end", 0, "")]:
        if item[0] in ("table", "picture", "end"):
            if run:
                out += [{"title": slide["title"], "size": pt, "items": page} for pt, page in text_pages(run)]
                run = []
            if item[0] == "picture":
                out.append({"title": slide["title"], "picture": item[2]})
            if item[0] == "table":
                header, rows = item[2][0], item[2][1:] or [[]]
                for start in range(0, len(rows), TABLE_ROWS):
                    out.append({"title": slide["title"], "table": [header] + rows[start:start + TABLE_ROWS]})
        else:
            run.append(item)
    out = out or [{"title": slide["title"], "size": SIZES[0][0], "items": []}]
    out[0]["notes"] = slide["notes"]
    return out


def _runs(text: str, size: int | None, lang: str, bold: bool = False, mono: bool = False) -> str:
    attrs = f' lang="{_x(lang)}"' + (f' sz="{size * 100}"' if size else "") + (' b="1"' if bold else "")
    font = '<a:latin typeface="Consolas"/><a:cs typeface="Consolas"/>' if mono else ""
    if mono:
        return f'<a:r><a:rPr{attrs} dirty="0">{font}</a:rPr><a:t>{_x(text)}</a:t></a:r>'
    out = []
    for kind, value in inlines(tables.plain_links(text)):
        extra = (' b="1"' if kind == "bold" and not bold else "") + (' i="1"' if kind == "italic" else "")
        code = '<a:latin typeface="Consolas"/><a:cs typeface="Consolas"/>' if kind == "code" else ""
        value = f"[^{value}]" if kind == "note" else value
        out.append(f'<a:r><a:rPr{attrs}{extra} dirty="0">{code}</a:rPr><a:t>{_x(value)}</a:t></a:r>')
    return "".join(out) or f'<a:endParaRPr{attrs} dirty="0"/>'


def _para(text: str, lang: str, size: int | None, rtl: bool, level: int = 0, bullet: bool = False, mono: bool = False,
          align: str = "") -> str:
    props = f' lvl="{level}"' if level else ""
    props += ' rtl="1"' if rtl else ""
    props += f' algn="{align}"' if align else (' algn="r"' if rtl else "")
    if bullet:
        indent = 342900
        props += f' marL="{indent * (level + 1)}" indent="-{indent}"'
        kids = '<a:buFont typeface="Arial"/><a:buChar char="&#8226;"/>'
    else:
        props += f' marL="{342900 * level}" indent="0"'
        kids = "<a:buNone/>"
    return f"<a:p><a:pPr{props}>{kids}</a:pPr>{_runs(text, size, lang, mono=mono)}</a:p>"


def _ph(shape_id: int, name: str, ph: str, body: str, box=None, anchor: str = "") -> str:
    xfrm = f'<a:xfrm><a:off x="{box[0]}" y="{box[1]}"/><a:ext cx="{box[2]}" cy="{box[3]}"/></a:xfrm>' if box else ""
    return (f'<p:sp><p:nvSpPr><p:cNvPr id="{shape_id}" name="{_x(name)}"/><p:cNvSpPr><a:spLocks noGrp="1"/></p:cNvSpPr>'
            f'<p:nvPr>{ph}</p:nvPr></p:nvSpPr><p:spPr>{xfrm}</p:spPr><p:txBody><a:bodyPr{anchor}><a:normAutofit/></a:bodyPr>'
            f'<a:lstStyle/>{body}</p:txBody></p:sp>')


def _table(rows: list[list[str]], lang: str, rtl: bool) -> str:
    width = max(len(r) for r in rows)
    col = BODY_W // max(width, 1)
    size = 14 if width <= 4 else 12 if width <= 6 else 10
    height = min(BODY_H, 370840 * len(rows))
    out = []
    for n, row in enumerate(rows):
        cells = []
        for c in range(width):
            cell = _plain(row[c]) if c < len(row) else ""
            fill = '<a:solidFill><a:srgbClr val="1F3864"/></a:solidFill>' if n == 0 else (
                '<a:solidFill><a:srgbClr val="F2F4F7"/></a:solidFill>' if n % 2 == 0 else "")
            color = '<a:solidFill><a:schemeClr val="bg1"/></a:solidFill>' if n == 0 else ""
            bold = ' b="1"' if n == 0 else ""
            run = (f'<a:r><a:rPr lang="{_x(lang)}" sz="{size * 100}"{bold} dirty="0">{color}</a:rPr>'
                   f'<a:t>{_x(cell)}</a:t></a:r>') if cell else f'<a:endParaRPr lang="{_x(lang)}" sz="{size * 100}" dirty="0"/>'
            cells.append(f'<a:tc><a:txBody><a:bodyPr/><a:lstStyle/><a:p>{RTL_P if rtl else ""}{run}'
                         f'</a:p></a:txBody><a:tcPr>{fill}</a:tcPr></a:tc>')
        out.append(f'<a:tr h="370840">{"".join(cells)}</a:tr>')
    grid = "".join(f'<a:gridCol w="{col}"/>' for _ in range(width))
    return ('<p:graphicFrame><p:nvGraphicFramePr><p:cNvPr id="3" name="Table"/><p:cNvGraphicFramePr>'
            '<a:graphicFrameLocks noGrp="1"/></p:cNvGraphicFramePr><p:nvPr/></p:nvGraphicFramePr>'
            f'<p:xfrm><a:off x="{MARGIN}" y="{BODY_TOP}"/><a:ext cx="{col * width}" cy="{height}"/></p:xfrm>'
            '<a:graphic><a:graphicData uri="http://schemas.openxmlformats.org/drawingml/2006/table">'
            f'<a:tbl><a:tblPr firstRow="1" bandRow="1"{RTL if rtl else ""}/><a:tblGrid>{grid}</a:tblGrid>'
            f'{"".join(out)}</a:tbl></a:graphicData></a:graphic></p:graphicFrame>')


CAPTION_H = 457200


def _picture(picture, n: int, lang: str, rtl: bool) -> tuple[str, str, bytes]:
    """The shapes of a picture slide (the picture, its caption) and its media file (name, bytes)."""
    from .pictures import fit
    data, kind = picture.drawable(svg=False)
    room = BODY_H - (CAPTION_H if picture.caption else 0)
    cx, cy = fit(picture.width, picture.height, BODY_W, room, 9525 * 2)  # a pixel: twice its size at 96 dpi at most
    x, y = MARGIN + (BODY_W - cx) // 2, BODY_TOP + (room - cy) // 2
    shapes = ('<p:pic><p:nvPicPr><p:cNvPr id="3" name="Picture" descr="' + _x(picture.alt) + '"/><p:cNvPicPr>'
              '<a:picLocks noChangeAspect="1"/></p:cNvPicPr><p:nvPr/></p:nvPicPr><p:blipFill><a:blip r:embed="rId3"/>'
              f'<a:stretch><a:fillRect/></a:stretch></p:blipFill><p:spPr><a:xfrm><a:off x="{x}" y="{y}"/>'
              f'<a:ext cx="{cx}" cy="{cy}"/></a:xfrm><a:prstGeom prst="rect"><a:avLst/></a:prstGeom></p:spPr></p:pic>')
    if picture.caption:
        shapes += ('<p:sp><p:nvSpPr><p:cNvPr id="4" name="Caption"/><p:cNvSpPr txBox="1"/><p:nvPr/></p:nvSpPr><p:spPr>'
                   f'<a:xfrm><a:off x="{MARGIN}" y="{y + cy}"/><a:ext cx="{BODY_W}" cy="{CAPTION_H}"/></a:xfrm>'
                   '<a:prstGeom prst="rect"><a:avLst/></a:prstGeom></p:spPr><p:txBody><a:bodyPr anchor="t"><a:normAutofit/>'
                   f'</a:bodyPr><a:lstStyle/>{_para(picture.caption, lang, 14, rtl, align="ctr")}</p:txBody></p:sp>')
    return shapes, f"picture{n}.{'jpeg' if kind == 'jpeg' else 'png'}", data


NS = ('xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" '
      f'xmlns:r="{REL}" xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main"')
HEAD = '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
GROUP = ('<p:nvGrpSpPr><p:cNvPr id="1" name=""/><p:cNvGrpSpPr/><p:nvPr/></p:nvGrpSpPr><p:grpSpPr><a:xfrm><a:off x="0" y="0"/>'
         '<a:ext cx="0" cy="0"/><a:chOff x="0" y="0"/><a:chExt cx="0" cy="0"/></a:xfrm></p:grpSpPr>')
TITLE_BOX = (MARGIN, TITLE_TOP, BODY_W, TITLE_H)
BODY_BOX = (MARGIN, BODY_TOP, BODY_W, BODY_H)
COVER_TITLE = (MARGIN, 2130425, BODY_W, 1470025)
COVER_SUB = (MARGIN * 2, 3886200, W - 4 * MARGIN, 1752600)


def _theme(name: str) -> str:
    colors = (("dk1", '<a:sysClr val="windowText" lastClr="000000"/>'), ("lt1", '<a:sysClr val="window" lastClr="FFFFFF"/>'),
              ("dk2", '<a:srgbClr val="1F3864"/>'), ("lt2", '<a:srgbClr val="E7E6E6"/>'), ("accent1", '<a:srgbClr val="2F5597"/>'),
              ("accent2", '<a:srgbClr val="C55A11"/>'), ("accent3", '<a:srgbClr val="548235"/>'), ("accent4", '<a:srgbClr val="BF9000"/>'),
              ("accent5", '<a:srgbClr val="7030A0"/>'), ("accent6", '<a:srgbClr val="2E75B6"/>'), ("hlink", '<a:srgbClr val="0563C1"/>'),
              ("folHlink", '<a:srgbClr val="954F72"/>'))
    font = lambda face: f'<a:latin typeface="{face}"/><a:ea typeface=""/><a:cs typeface=""/>'  # noqa: E731
    fill = '<a:solidFill><a:schemeClr val="phClr"/></a:solidFill>'
    line = '<a:ln w="9525"><a:solidFill><a:schemeClr val="phClr"/></a:solidFill></a:ln>'
    return (f'{HEAD}<a:theme xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" name="{name}"><a:themeElements>'
            f'<a:clrScheme name="Mehteran">{"".join(f"<a:{k}>{v}</a:{k}>" for k, v in colors)}</a:clrScheme>'
            f'<a:fontScheme name="Mehteran"><a:majorFont>{font("Arial")}</a:majorFont><a:minorFont>{font("Arial")}</a:minorFont></a:fontScheme>'
            f'<a:fmtScheme name="Mehteran"><a:fillStyleLst>{fill * 3}</a:fillStyleLst><a:lnStyleLst>{line * 3}</a:lnStyleLst>'
            f'<a:effectStyleLst>{"<a:effectStyle><a:effectLst/></a:effectStyle>" * 3}</a:effectStyleLst>'
            f'<a:bgFillStyleLst>{fill * 3}</a:bgFillStyleLst></a:fmtScheme></a:themeElements><a:objectDefaults/>'
            '<a:extraClrSchemeLst/></a:theme>')


def _master() -> str:
    level = lambda n, size, bullet: (  # noqa: E731
        f'<a:lvl{n}pPr marL="{342900 * n}" indent="-342900">'
        + (f'<a:buFont typeface="Arial"/><a:buChar char="{bullet}"/>' if bullet else "<a:buNone/>")
        + f'<a:defRPr sz="{size}"><a:solidFill><a:schemeClr val="tx1"/></a:solidFill><a:latin typeface="+mn-lt"/>'
        '<a:cs typeface="+mn-cs"/></a:defRPr></a:lvl' + f"{n}pPr>")
    clr = ('<p:clrMap bg1="lt1" tx1="dk1" bg2="lt2" tx2="dk2" accent1="accent1" accent2="accent2" accent3="accent3" '
           'accent4="accent4" accent5="accent5" accent6="accent6" hlink="hlink" folHlink="folHlink"/>')
    return (f'{HEAD}<p:sldMaster {NS}><p:cSld><p:bg><p:bgRef idx="1001"><a:schemeClr val="bg1"/></p:bgRef></p:bg><p:spTree>{GROUP}'
            + _ph(2, "Title", '<p:ph type="title"/>', '<a:p><a:endParaRPr lang="en"/></a:p>', TITLE_BOX, ' anchor="b"')
            + _ph(3, "Text", '<p:ph type="body" idx="1"/>', '<a:p><a:endParaRPr lang="en"/></a:p>', BODY_BOX)
            + f'</p:spTree></p:cSld>{clr}<p:sldLayoutIdLst><p:sldLayoutId id="2147483649" r:id="rId1"/>'
            '<p:sldLayoutId id="2147483650" r:id="rId2"/></p:sldLayoutIdLst><p:txStyles>'
            '<p:titleStyle><a:lvl1pPr algn="l"><a:defRPr sz="3600" b="1"><a:solidFill><a:schemeClr val="tx2"/></a:solidFill>'
            '<a:latin typeface="+mj-lt"/><a:cs typeface="+mj-cs"/></a:defRPr></a:lvl1pPr></p:titleStyle>'
            f'<p:bodyStyle>{level(1, 2400, "&#8226;")}{level(2, 2000, "&#8211;")}{level(3, 1800, "&#8226;")}</p:bodyStyle>'
            '<p:otherStyle><a:lvl1pPr><a:defRPr sz="1800"/></a:lvl1pPr></p:otherStyle></p:txStyles></p:sldMaster>')


def _layout(kind: str, name: str, shapes: str) -> str:
    return (f'{HEAD}<p:sldLayout {NS} type="{kind}" preserve="1"><p:cSld name="{name}"><p:spTree>{GROUP}{shapes}</p:spTree>'
            '</p:cSld><p:clrMapOvr><a:masterClrMapping/></p:clrMapOvr></p:sldLayout>')


def _notes_master() -> str:
    return (f'{HEAD}<p:notesMaster {NS}><p:cSld><p:bg><p:bgRef idx="1001"><a:schemeClr val="bg1"/></p:bgRef></p:bg><p:spTree>{GROUP}'
            + _ph(2, "Notes", '<p:ph type="body" idx="1"/>', '<a:p><a:endParaRPr lang="en"/></a:p>', (685800, 4400550, 5486400, 3600450))
            + '</p:spTree></p:cSld><p:clrMap bg1="lt1" tx1="dk1" bg2="lt2" tx2="dk2" accent1="accent1" accent2="accent2" '
            'accent3="accent3" accent4="accent4" accent5="accent5" accent6="accent6" hlink="hlink" folHlink="folHlink"/>'
            '<p:notesStyle><a:lvl1pPr><a:defRPr sz="1200"/></a:lvl1pPr></p:notesStyle></p:notesMaster>')


def to_pptx(markdown: str, title: str, lang: str, pictures: dict | None = None) -> bytes:
    """A 16:9 deck from the Markdown text (see the module's text); pictures: {marker: Picture}, mehteran/pictures.py."""
    rtl = is_rtl(lang)
    deck_title, found = _slides(markdown, title, pictures)
    subtitle, notes = "", []
    if found and not found[0]["title"]:  # what comes before the first heading: the cover's subtitle and notes
        if len(found[0]["items"]) <= 2 and all(k == "text" for k, _, _ in found[0]["items"]):
            subtitle = " ".join(text for _, _, text in found[0]["items"])
            found[0]["items"] = []
        notes, found[0]["notes"] = found[0]["notes"], []
        if not found[0]["items"]:
            found = found[1:]
    pages = [{"cover": True, "title": deck_title, "subtitle": subtitle, "notes": notes}] + [page for slide in found for page in _pages(slide)]
    parts: dict[str, str | bytes] = {}
    for n, page in enumerate(pages, 1):
        media = None
        if page.get("cover"):
            shapes = _ph(2, "Title", '<p:ph type="ctrTitle"/>', _para(page["title"], lang, 40, rtl, align="ctr"), COVER_TITLE)
            if page["subtitle"]:
                shapes += _ph(3, "Subtitle", '<p:ph type="subTitle" idx="1"/>', _para(page["subtitle"], lang, 20, rtl, align="ctr"), COVER_SUB)
            layout = 1
        else:
            shapes = _ph(2, "Title", '<p:ph type="title"/>', _para(page["title"], lang, None, rtl), TITLE_BOX, ' anchor="b"')
            if "table" in page:
                shapes += _table(page["table"], lang, rtl)
            elif "picture" in page:
                picture, name, data = _picture(page["picture"], n, lang, rtl)
                shapes += picture
                parts[f"ppt/media/{name}"] = data
                media = name
            elif page["items"]:
                body = "".join(_para(text, lang, page["size"], rtl, level, kind == "bullet", kind == "code")
                               for kind, level, text in page["items"])
                shapes += _ph(3, "Text", '<p:ph idx="1"/>', body, BODY_BOX)
            layout = 2
        parts[f"ppt/slides/slide{n}.xml"] = (f'{HEAD}<p:sld {NS}><p:cSld><p:spTree>{GROUP}{shapes}</p:spTree></p:cSld>'
                                             '<p:clrMapOvr><a:masterClrMapping/></p:clrMapOvr></p:sld>')
        rels = [("rId1", "slideLayout", f"../slideLayouts/slideLayout{layout}.xml")]
        if media:
            rels.append(("rId3", "image", f"../media/{media}"))
        if page.get("notes"):
            rels.append(("rId2", "notesSlide", f"../notesSlides/notesSlide{n}.xml"))
            body = "".join(_para(note, lang, 12, rtl) for note in page["notes"])
            parts[f"ppt/notesSlides/notesSlide{n}.xml"] = (
                f'{HEAD}<p:notes {NS}><p:cSld><p:spTree>{GROUP}'
                + _ph(2, "Notes", '<p:ph type="body" idx="1"/>', body) + '</p:spTree></p:cSld>'
                '<p:clrMapOvr><a:masterClrMapping/></p:clrMapOvr></p:notes>')
            parts[f"ppt/notesSlides/_rels/notesSlide{n}.xml.rels"] = _rels(
                [("rId1", "notesMaster", "../notesMasters/notesMaster1.xml"), ("rId2", "slide", f"../slides/slide{n}.xml")])
        parts[f"ppt/slides/_rels/slide{n}.xml.rels"] = _rels(rels)
    count = len(pages)
    parts["ppt/presentation.xml"] = (
        f'{HEAD}<p:presentation {NS} saveSubsetFonts="1"><p:sldMasterIdLst><p:sldMasterId id="2147483648" r:id="rId1"/>'
        '</p:sldMasterIdLst><p:notesMasterIdLst><p:notesMasterId r:id="rId2"/></p:notesMasterIdLst><p:sldIdLst>'
        + "".join(f'<p:sldId id="{255 + n}" r:id="rId{9 + n}"/>' for n in range(1, count + 1))
        + f'</p:sldIdLst><p:sldSz cx="{W}" cy="{H}"/><p:notesSz cx="6858000" cy="9144000"/></p:presentation>')
    parts["ppt/_rels/presentation.xml.rels"] = _rels(
        [("rId1", "slideMaster", "slideMasters/slideMaster1.xml"), ("rId2", "notesMaster", "notesMasters/notesMaster1.xml"),
         ("rId3", "theme", "theme/theme1.xml"), ("rId4", "presProps", "presProps.xml"), ("rId5", "viewProps", "viewProps.xml"),
         ("rId6", "tableStyles", "tableStyles.xml")]
        + [(f"rId{9 + n}", "slide", f"slides/slide{n}.xml") for n in range(1, count + 1)])
    parts["ppt/presProps.xml"] = f'{HEAD}<p:presentationPr {NS}/>'
    parts["ppt/viewProps.xml"] = f'{HEAD}<p:viewPr {NS}><p:gridSpacing cx="76200" cy="76200"/></p:viewPr>'
    parts["ppt/tableStyles.xml"] = (f'{HEAD}<a:tblStyleLst xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" '
                                    'def="{5C22544A-7EE6-4342-B048-85BDC9FD1C3A}"/>')
    parts["ppt/slideMasters/slideMaster1.xml"] = _master()
    parts["ppt/slideMasters/_rels/slideMaster1.xml.rels"] = _rels(
        [("rId1", "slideLayout", "../slideLayouts/slideLayout1.xml"), ("rId2", "slideLayout", "../slideLayouts/slideLayout2.xml"),
         ("rId3", "theme", "../theme/theme1.xml")])
    empty = '<a:p><a:endParaRPr lang="en"/></a:p>'
    parts["ppt/slideLayouts/slideLayout1.xml"] = _layout("title", "Title Slide", _ph(2, "Title", '<p:ph type="ctrTitle"/>', empty, COVER_TITLE)
                                                         + _ph(3, "Subtitle", '<p:ph type="subTitle" idx="1"/>', empty, COVER_SUB))
    parts["ppt/slideLayouts/slideLayout2.xml"] = _layout("obj", "Title and Content", _ph(2, "Title", '<p:ph type="title"/>', empty)
                                                         + _ph(3, "Content", '<p:ph idx="1"/>', empty))
    for n in (1, 2):
        parts[f"ppt/slideLayouts/_rels/slideLayout{n}.xml.rels"] = _rels([("rId1", "slideMaster", "../slideMasters/slideMaster1.xml")])
    parts["ppt/notesMasters/notesMaster1.xml"] = _notes_master()
    parts["ppt/notesMasters/_rels/notesMaster1.xml.rels"] = _rels([("rId1", "theme", "../theme/theme2.xml")])
    parts["ppt/theme/theme1.xml"], parts["ppt/theme/theme2.xml"] = _theme("Mehteran"), _theme("Mehteran notes")
    parts["docProps/core.xml"] = (
        f'{HEAD}<cp:coreProperties xmlns:cp="http://schemas.openxmlformats.org/package/2006/metadata/core-properties" '
        f'xmlns:dc="http://purl.org/dc/elements/1.1/"><dc:title>{_x(deck_title)}</dc:title><dc:language>{_x(lang)}</dc:language>'
        '</cp:coreProperties>')
    parts["docProps/app.xml"] = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n<Properties '
                                 'xmlns="http://schemas.openxmlformats.org/officeDocument/2006/extended-properties">'
                                 f'<Application>Mehteran</Application><Slides>{count}</Slides></Properties>')
    p = "application/vnd.openxmlformats-officedocument.presentationml"
    overrides = {"ppt/presentation.xml": f"{p}.presentation.main+xml", "ppt/presProps.xml": f"{p}.presProps+xml",
                 "ppt/viewProps.xml": f"{p}.viewProps+xml", "ppt/tableStyles.xml": f"{p}.tableStyles+xml",
                 "ppt/slideMasters/slideMaster1.xml": f"{p}.slideMaster+xml",
                 "ppt/notesMasters/notesMaster1.xml": f"{p}.notesMaster+xml",
                 "ppt/theme/theme1.xml": "application/vnd.openxmlformats-officedocument.theme+xml",
                 "ppt/theme/theme2.xml": "application/vnd.openxmlformats-officedocument.theme+xml",
                 "docProps/core.xml": "application/vnd.openxmlformats-package.core-properties+xml",
                 "docProps/app.xml": "application/vnd.openxmlformats-officedocument.extended-properties+xml",
                 **{f"ppt/slideLayouts/slideLayout{n}.xml": f"{p}.slideLayout+xml" for n in (1, 2)},
                 **{name: f"{p}.slide+xml" for name in parts if name.startswith("ppt/slides/slide")},
                 **{name: f"{p}.notesSlide+xml" for name in parts if name.startswith("ppt/notesSlides/notesSlide")}}
    return _zip({"[Content_Types].xml": _types({"rels": "application/vnd.openxmlformats-package.relationships+xml",
                                                "xml": "application/xml", "png": "image/png", "jpeg": "image/jpeg"}, overrides),
                 "_rels/.rels": _rels([("rId1", "officeDocument", "ppt/presentation.xml"),
                                       ("rId2", "metadata/core-properties", "docProps/core.xml"),
                                       ("rId3", "extended-properties", "docProps/app.xml")]),
                 **parts})


# --- reading a deck ---------------------------------------------------------------------------------------------

A = "{http://schemas.openxmlformats.org/drawingml/2006/main}"
P = "{http://schemas.openxmlformats.org/presentationml/2006/main}"
MAX_SLIDES = 1000


def _target(base: str, target: str) -> str:
    """The part name of a relationship target, relative to the folder of base."""
    if target.startswith("/"):
        return target.lstrip("/")
    parts = base.split("/")[:-1]
    for piece in target.split("/"):
        if piece == "..":
            parts = parts[:-1]
        elif piece not in ("", "."):
            parts.append(piece)
    return "/".join(parts)


def _shape_text(shape) -> list[str]:
    out = []
    for p in shape.iter(A + "p"):
        text = "".join(t.text or "" for t in p.iter(A + "t")).strip()
        if text:
            props = p.find(A + "pPr")
            level = int(props.get("lvl", "0")) if props is not None and (props.get("lvl") or "0").isdigit() else 0
            out.append("  " * min(level, 4) + "- " + text)
    return out


def read_pptx(path: Path) -> str:
    """The text of a deck: "## <n>. <title>" per slide, its text, its tables and its notes (as a quote)."""
    from .common.core import UserError
    from .common.documents import ZIP_MEMBER_LIMIT, _parse_xml, _zip_read
    from .i18n import t
    with zipfile.ZipFile(path) as z:
        names = set(z.namelist())
        read = [0]

        def xml(name):
            read[0] += z.getinfo(name).file_size  # a part listed many times must not multiply the work
            if read[0] > ZIP_MEMBER_LIMIT:
                raise UserError(t("zip_member_too_large", name=name))
            return _parse_xml(_zip_read(z, name))

        def rels(name):
            rel = "/".join(name.split("/")[:-1] + ["_rels", name.split("/")[-1] + ".rels"])
            if rel not in names:
                return {}
            return {r.get("Id"): (r.get("Type", "").rsplit("/", 1)[-1], _target(name, r.get("Target", "")))
                    for r in xml(rel).iter(f"{{{PKG}}}Relationship")}
        main = rels("ppt/presentation.xml")
        order = [main.get(s.get(f"{{{REL}}}id"), ("", ""))[1] for s in xml("ppt/presentation.xml").iter(P + "sldId")]
        blocks = []
        for n, name in enumerate([o for o in dict.fromkeys(order) if o in names][:MAX_SLIDES], 1):
            slide, title, body = xml(name), "", []
            for shape in slide.iter():
                if shape.tag == P + "sp":
                    ph = shape.find(f"{P}nvSpPr/{P}nvPr/{P}ph")
                    lines = _shape_text(shape)
                    if ph is not None and ph.get("type") in ("title", "ctrTitle") and not title:
                        title = " ".join(line.lstrip("- ") for line in lines)
                    else:
                        body += lines
                elif shape.tag == A + "tbl":
                    rows = [["".join(t.text or "" for t in cell.iter(A + "t")).strip() for cell in row.iter(A + "tc")]
                            for row in shape.iter(A + "tr")]
                    if any(any(rows_cell for rows_cell in row) for row in rows):
                        body += ["", tables.markdown_table(rows), ""]
            notes = []
            for kind, target in rels(name).values():
                if kind == "notesSlide" and target in names:
                    for shape in xml(target).iter(P + "sp"):
                        ph = shape.find(f"{P}nvSpPr/{P}nvPr/{P}ph")
                        if ph is not None and ph.get("type") == "body":
                            notes += ["> " + line.lstrip("- ") for line in _shape_text(shape)]
            blocks.append("\n".join([f"## {n}. {title}".rstrip(), "", *body, *([""] + notes if notes else [])]).strip())
        return "\n\n".join(blocks)
