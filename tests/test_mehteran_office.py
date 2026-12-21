"""Excel and PowerPoint files from Markdown (office.py, the export step), and the text of a PowerPoint file."""

import io
import re
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from mehteran_support import HomeCase, fake_cfg, workflow  # noqa: E402

from mehteran import office  # noqa: E402
from mehteran.engine import Engine  # noqa: E402
from mehteran.nodes import NodeError, export_document, read_file  # noqa: E402
from mehteran.uploads import upload_matches  # noqa: E402

DECK = """# Lease risks

The contract between the owner and the tenant.

> Storyline: the deposit, then the costs.

## Storyline

The deposit is **high**. The notice period is short.

## Slides

### Slide 1: The deposit is three rents

- Three months of rent
- No date for its return
  - No report at the end
- No interest

> Say why the deposit is high.
> Visual: a bar chart.

### Slide 2: The costs

| Item | Amount | Share |
|---|---:|---:|
| Rent | 25,000 | 60% |
| Fees | 3,250.50 | 8% |

---

A second slide after a line.

### Slide 3: A long slide

""" + "\n".join(f"- Point {n}: a sentence about one clause of the contract that takes most of a line on a slide." for n in range(1, 31))


def parts(data: bytes) -> dict[str, bytes]:
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        return {name: z.read(name) for name in z.namelist()}


class NumberTests(unittest.TestCase):
    def test_a_number_is_read_in_the_way_of_the_language(self):
        cases = {("1.234,56", "tr"): (1234.56, False), ("1,234.56", "en"): (1234.56, False), ("1.234", "tr"): (1234, False),
                 ("1.234", "en"): (1.234, False), ("%12", "tr"): (0.12, True), ("12.5%", "en"): (0.125, True),
                 ("1 234,5", "fr"): (1234.5, False), ("−3", "en"): (-3, False), ("0,5", "de"): (0.5, False), ("42", "ar"): (42, False)}
        for (text, lang), want in cases.items():
            got = office.number(text, lang)
            self.assertIsNotNone(got, text)
            self.assertAlmostEqual(got[0], want[0], msg=text)
            self.assertEqual(got[1], want[1], text)
        for text in ("007", "1234567890123456", "=SUM(A1)", "+1 555 0100", "2024-05-01", "12 TL", "1,234.56", ""):
            self.assertIsNone(office.number(text, "tr"), text)


class WorkbookTests(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())

    def book(self, markdown: str, lang: str = "en") -> dict[str, bytes]:
        return parts(export_document(markdown, ["xlsx"], "T", lang, self.tmp, "out")["xlsx"].read_bytes())

    def test_a_sheet_per_table_named_after_its_heading(self):
        text = ("# Report\n\n## Costs: 2024/25\n\n| Item | Total |\n|---|---|\n| Rent | 1,200.50 |\n| =SUM(A1) | -2 |\n\n"
                "Some prose.\n\n## Costs: 2024/25\n\n| a |\n|---|\n| 007 |\n")
        book = self.book(text)
        for name, data in book.items():
            if name.endswith((".xml", ".rels")):
                ET.fromstring(data)
        names = re.findall(r'<sheet name="([^"]+)"', book["xl/workbook.xml"].decode())
        self.assertEqual(names, ["Costs 2024 25", "Costs 2024 25 (2)"])
        first = book["xl/worksheets/sheet1.xml"].decode()
        self.assertIn('<c r="B2" s="5"><v>1200.5</v></c>', first)
        self.assertIn('<c r="B3" s="4"><v>-2</v></c>', first)
        self.assertIn(">=SUM(A1)</t>", first)  # text, never a formula
        self.assertNotIn("<f>", first)
        self.assertIn('state="frozen"', first)
        self.assertIn('<autoFilter ref="A1:B3"/>', first)
        self.assertIn(">007</t>", book["xl/worksheets/sheet2.xml"].decode())
        types = book["[Content_Types].xml"].decode()
        for name in ("xl/workbook.xml", "xl/styles.xml", "xl/worksheets/sheet1.xml", "xl/worksheets/sheet2.xml"):
            self.assertIn(f'PartName="/{name}"', types)

    def test_right_to_left_json_and_text_without_a_table(self):
        self.assertIn('rightToLeft="1"', self.book("| الفئة | المبلغ |\n|---|---|\n| السفر | 300 |\n", "ar")["xl/worksheets/sheet1.xml"].decode())
        sheet = self.book('```json\n[{"name": "Ali", "total": 3}]\n```')["xl/worksheets/sheet1.xml"].decode()
        self.assertIn(">Ali</t>", sheet)
        self.assertIn("<v>3</v>", sheet)
        with self.assertRaises(NodeError) as caught:
            export_document("Just prose.", ["md", "xlsx"], "T", "en", self.tmp, "prose")
        self.assertIn("Excel", str(caught.exception))
        self.assertFalse((self.tmp / "prose.md").exists())  # nothing written before the check


class DeckTests(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())

    def deck(self, markdown: str, lang: str = "en") -> Path:
        return export_document(markdown, ["pptx"], "Fallback", lang, self.tmp, f"deck-{lang}")["pptx"]

    def test_the_package_is_whole(self):
        found = parts(self.deck(DECK).read_bytes())
        types = found["[Content_Types].xml"].decode()
        for name, data in found.items():
            root = ET.fromstring(data)
            if name.endswith(".xml") and name != "[Content_Types].xml":
                self.assertIn(f'PartName="/{name}"', types, name)
            if name.endswith(".rels"):  # every target is a part of the package
                base = name.replace("_rels/", "").removesuffix(".rels")
                for rel in root:
                    self.assertIn(office._target(base if "/" in base else "x", rel.get("Target")), found, (name, rel.get("Target")))

    def test_slides_titles_notes_and_tables_read_back(self):
        text = read_file(self.deck(DECK))
        titles = re.findall(r"^## (\d+)\. (.*)$", text, re.M)
        self.assertEqual([t for _, t in titles][:6], ["Lease risks", "Storyline", "The deposit is three rents", "The costs", "The costs",
                                                     "A long slide"])
        self.assertIn("## 1. Lease risks\n\n- The contract between the owner and the tenant.\n\n> Storyline: the deposit, then the costs.", text)
        self.assertNotIn("Slides", [t for _, t in titles])  # a heading that only groups the slides
        self.assertIn("> Say why the deposit is high.\n> Visual: a bar chart.", text)
        self.assertIn("  - No report at the end", text)
        self.assertIn("| Rent | 25,000 | 60% |", text)
        self.assertIn("A second slide after a line.", text)
        long = [n for n, t in titles if t == "A long slide"]
        self.assertGreater(len(long), 1)  # 30 points do not fit on one slide
        self.assertIn("Point 30:", text)

    def test_a_slide_listed_many_times_is_read_once(self):
        found = parts(self.deck("## Plan\n\n- First\n\n> A note\n").read_bytes())
        found["ppt/presentation.xml"] = re.sub(rb"(<p:sldId [^>]*/>)+", lambda m: m.group(0) * 500, found["ppt/presentation.xml"])
        path = self.tmp / "repeated.pptx"
        with zipfile.ZipFile(path, "w") as z:
            for name, data in found.items():
                z.writestr(name, data)
        text = office.read_pptx(path)
        self.assertEqual(text.count("## "), 2, text)  # the cover and the slide, once each
        self.assertEqual(text.count("> A note"), 1)

    def test_right_to_left_text(self):
        slide = parts(self.deck("## الخلاصة\n\n- ارتفعت التكاليف\n", "ar").read_bytes())["ppt/slides/slide2.xml"].decode()
        self.assertIn('rtl="1"', slide)
        self.assertIn('lang="ar"', slide)


class UploadTests(HomeCase):
    def test_a_deck_is_accepted_and_read_in_a_run(self):
        deck = office.to_pptx("## Plan\n\n- First\n", "T", "en")
        path = self.tmp / "talk.pptx"
        path.write_bytes(deck)
        self.assertTrue(upload_matches(path, "pptx"))
        wrong = self.tmp / "word.pptx"
        with zipfile.ZipFile(wrong, "w") as z:
            z.writestr("word/document.xml", "<x/>")
        self.assertFalse(upload_matches(wrong, "pptx"))
        engine = Engine(self.home, fake_cfg())
        flow = workflow("  - {id: read, type: document.extract, config: {file: '{{inputs.doc}}'}}\n", [],
                        inputs="  - {id: doc, type: file, formats: [pptx]}\n")
        run_id = engine.start(flow, files={"doc": path})
        self.assertEqual(engine.wait(run_id, 30), "succeeded", engine.get(run_id)["error"])
        text = (engine.run_dir(run_id) / engine.get(run_id)["nodes"]["read"]["outputs"]["text"]).read_text(encoding="utf-8")
        self.assertIn("## 2. Plan", text)
        self.assertIn("- First", text)


if __name__ == "__main__":
    unittest.main()
