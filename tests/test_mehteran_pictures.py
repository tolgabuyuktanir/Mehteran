"""Pictures inside exported documents (mehteran/pictures.py): which pictures a document may hold, and how Word, PDF,
PowerPoint, HTML, EPUB, Markdown and e-mail show them; then a run from an image step to the export step."""

import base64
import json
import re
import struct
import sys
import zipfile
import zlib
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))

from mehteran_support import HomeCase, ai, workflow  # noqa: E402

from mehteran import office, pandoc, pictures, tables, typst, video_media  # noqa: E402
from mehteran.nodes import export_document  # noqa: E402

FIGURE = ('```figure\n{"type": "bar", "alt": "Three bars", "caption": "Sales by year", '
          '"bars": [["2024", 3], ["2025", 5]]}\n```')
SVG = ('<?xml version="1.0"?><svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 400 200"><desc>Sales rose.</desc>'
       '<text x="9" y="99">Sales</text></svg>')


def png(width: int, height: int) -> bytes:
    def chunk(kind: bytes, data: bytes) -> bytes:
        return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)
    rows = b"".join(b"\x00" + b"\x80\x40\x20" * width for _ in range(height))
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(rows)) + chunk(b"IEND", b""))


def no_typst():
    return mock.patch.object(typst, "binary", return_value=(None, None))


class PictureTests(HomeCase):
    def setUp(self):
        super().setUp()
        self.photo, self.chart = self.tmp / "photo.png", self.tmp / "chart.svg"
        self.photo.write_bytes(png(320, 200))
        self.chart.write_text(SVG, encoding="utf-8")
        self.text = "\n\n".join(["# Report", "Before.", pictures.picture_line("Olive grove", self.photo), "Between.",
                                 pictures.picture_line("Chart", self.chart), FIGURE, "After."])

    def export(self, formats, text=None, allowed=None, **kw):
        return export_document(text or self.text, formats, "Report", "en", self.tmp / "out", "report",
                               pictures=[self.photo, self.chart] if allowed is None else allowed, **kw)

    def test_only_the_connected_pictures_are_read(self):
        secret = self.tmp / "secret.png"
        secret.write_bytes(png(2, 2))
        text = "\n\n".join([pictures.picture_line("mine", self.photo), f"![other](<{secret}>)", "![web](https://example.com/a.png)",
                            "```\n" + pictures.picture_line("in code", self.photo) + "\n```"])
        with mock.patch.object(pictures, "load", wraps=pictures.load) as load:
            out, found = pictures.prepare(text, [self.photo])
        self.assertEqual([call.args[0] for call in load.call_args_list], [self.photo])
        self.assertEqual(len(found), 1)
        self.assertIn(f"![other](<{secret}>)", out)
        self.assertIn("![web](https://example.com/a.png)", out)
        self.assertIn("```\n" + pictures.picture_line("in code", self.photo) + "\n```", out)
        # the marker is a paragraph of its own, whatever stood around the image line
        out, found = pictures.prepare("Text\n" + pictures.picture_line("mine", self.photo) + "\nMore", [self.photo])
        self.assertEqual(out, f"Text\n\n{next(iter(found))}\n\nMore")

    def test_sizes_and_descriptions(self):
        self.assertEqual(pictures.size(png(320, 200), "png"), (320, 200))
        jpeg = b"\xff\xd8\xff\xe0\x00\x10" + b"\x00" * 14 + b"\xff\xc0\x00\x11\x08\x00\x96\x01\x2c" + b"\x00" * 12
        self.assertEqual(pictures.size(jpeg, "jpeg"), (300, 150))
        chart = pictures.load(self.chart, "Chart")
        self.assertEqual((chart.width, chart.height, chart.alt), (400, 200, "Chart: Sales rose."))
        self.assertIsNone(pictures.load(self.tmp / "missing.png", "x"))

    def test_markdown_and_email_give_descriptions(self):
        out = self.export(["md", "eml"])
        md = out["md"].read_text(encoding="utf-8")
        self.assertIn("Before.\n\n*Olive grove*\n\nBetween.\n\n*Chart: Sales rose.*\n\n" + FIGURE + "\n\nAfter.", md)
        self.assertNotIn(str(self.photo), md)
        mail = out["eml"].read_text(encoding="utf-8")
        self.assertIn("Three bars", mail)
        self.assertNotIn("```figure", mail)

    def test_html_holds_the_pictures_and_draws_the_figure(self):
        page = self.export(["html"])["html"].read_text(encoding="utf-8")
        photo = base64.b64encode(png(320, 200)).decode()
        self.assertIn(f'<img src="data:image/png;base64,{photo}" alt="Olive grove" width="320" height="200">'
                      "<figcaption>Olive grove</figcaption>", page)
        self.assertIn('src="data:image/svg+xml;base64,', page)
        self.assertIn('alt="Chart: Sales rose."', page)
        self.assertEqual(page.count('<figure class="fig-box">'), 1)  # the figure is drawn by the page, as before
        self.assertLess(page.index("Before."), page.index("Olive grove"))
        self.assertLess(page.index("Olive grove"), page.index("Between."))

    def test_word_holds_each_picture_where_it_stands(self):
        with mock.patch.object(typst, "binary", return_value=(Path("typst"), "0.15.1")), \
                mock.patch.object(typst, "to_png", return_value=png(800, 400)) as draw:
            data = self.export(["docx"])["docx"].read_bytes()
        self.assertEqual(draw.call_count, 2)  # the diagram and the figure: Word cannot show an SVG
        z = zipfile.ZipFile(self.tmp / "out" / "report.docx")
        self.assertEqual(sorted(n for n in z.namelist() if n.startswith("word/media/")),
                         ["word/media/picture1.png", "word/media/picture2.png", "word/media/picture3.png"])
        self.assertIn(png(320, 200), [z.read(n) for n in z.namelist() if n.startswith("word/media/")])
        rels = z.read("word/_rels/document.xml.rels").decode()
        self.assertEqual(rels.count("relationships/image"), 3)
        self.assertIn('<Default Extension="png" ContentType="image/png"/>', z.read("[Content_Types].xml").decode())
        document = z.read("word/document.xml").decode()
        self.assertIn('descr="Olive grove"', document)
        self.assertIn('descr="Chart: Sales rose."', document)
        self.assertIn('descr="Three bars"', document)
        self.assertNotIn("MPIC", document)
        # the photo at its natural size (320 px at 96 dpi), the order of the text kept
        self.assertIn('<wp:extent cx="3048000" cy="1905000"/>', document)
        text = re.sub(r"<[^>]+>", " ", document)
        self.assertLess(text.index("Before."), text.index("Olive grove"))
        self.assertLess(text.index("Olive grove"), text.index("Between."))
        self.assertTrue(data.startswith(b"PK"))

    def test_without_typst_word_shows_an_svg_as_its_description_and_says_why(self):
        notes = []
        with no_typst():
            self.export(["docx"], progress=notes.append)
        z = zipfile.ZipFile(self.tmp / "out" / "report.docx")
        self.assertEqual([n for n in z.namelist() if n.startswith("word/media/")], ["word/media/picture2.png"])
        document = z.read("word/document.xml").decode()
        self.assertIn("Chart: Sales rose.", document)
        self.assertIn("Three bars", document)
        self.assertEqual(len(notes), 1)
        self.assertIn("Typst", notes[0])

    def test_powerpoint_gives_a_picture_a_slide_of_its_own(self):
        with no_typst():
            self.export(["pptx"])
        z = zipfile.ZipFile(self.tmp / "out" / "report.pptx")
        media = [n for n in z.namelist() if n.startswith("ppt/media/")]
        self.assertEqual(len(media), 1)
        slide = next(n for n in z.namelist() if n.startswith("ppt/slides/slide") and "<p:pic>" in z.read(n).decode())
        xml = z.read(slide).decode()
        self.assertIn('descr="Olive grove"', xml)
        self.assertIn("<a:t>Olive grove</a:t>", xml)  # its caption
        rels = z.read(slide.replace("slides/", "slides/_rels/") + ".rels").decode()
        self.assertIn(f'Target="../media/{Path(media[0]).name}"', rels)
        self.assertIn('<Default Extension="png" ContentType="image/png"/>', z.read("[Content_Types].xml").decode())
        # the SVG without Typst: its description as the slide's text
        self.assertTrue(any("Chart: Sales rose." in z.read(n).decode() for n in z.namelist() if n.startswith("ppt/slides/slide")))

    def test_pdf_puts_each_picture_in_a_figure(self):
        text, found = pictures.prepare(self.text, [self.photo, self.chart])
        files = {marker: (f"picture-{n}.png", picture) for n, (marker, picture) in enumerate(found.items())}
        source = typst.to_typst(text, "Report", "en", files)
        self.assertEqual(source.count("#figure(image("), 3)
        self.assertIn('alt: "Chart: Sales rose."), caption: [#"Chart"])', source)
        self.assertIn('#figure(image("picture-1.png", width: 240pt, alt: "Olive grove"), caption: [#"Olive grove"])', source)
        self.assertNotIn("MPIC", source)

    def test_pandoc_gets_the_pictures_as_data_urls(self):
        sent = {}

        def export(markdown, fmt, title, lang, abort=None):
            sent[fmt] = markdown
            return b"PK"
        with mock.patch.object(pandoc, "binary", return_value=(Path("pandoc"), "3.14")), \
                mock.patch.object(pandoc, "export", side_effect=export), no_typst():
            self.export(["epub", "docx"], converter="pandoc")
        photo = base64.b64encode(png(320, 200)).decode()
        self.assertIn(f"![Olive grove](data:image/png;base64,{photo})", sent["epub"])
        self.assertIn("![Chart](data:image/svg+xml;base64,", sent["epub"])  # an EPUB shows an SVG
        self.assertIn("*Chart: Sales rose.*", sent["docx"])  # Word needs Typst's PNG of it
        self.assertNotIn(str(self.tmp), sent["epub"] + sent["docx"])

    def test_a_figure_alone_is_drawn_without_connected_pictures(self):
        with mock.patch.object(typst, "binary", return_value=(Path("typst"), "0.15.1")), \
                mock.patch.object(typst, "to_png", return_value=png(600, 300)):
            text, found = _prepared("Text\n\n" + FIGURE)
            out = tables.to_docx(text, "Report", "en", found)
            text, found = _prepared("# Deck\n\n## Sales\n\n" + FIGURE)
            deck = office.to_pptx(text, "Deck", "en", found)
        self.assertIn("word/media/picture1.png", zipfile.ZipFile(_bytes(out)).namelist())
        self.assertIn("<p:pic>", zipfile.ZipFile(_bytes(deck)).read("ppt/slides/slide2.xml").decode())


def _prepared(markdown):
    text, found = pictures.prepare(markdown)
    pictures.raster(found)
    return text, found


def _bytes(data):
    import io
    return io.BytesIO(data)


class RunTests(HomeCase):
    def test_an_image_step_connected_to_an_export_puts_its_picture_in_the_document(self):
        video_media.save(self.home, {"openai_key": "fixture-openai-key"})
        answer = json.dumps({"data": [{"b64_json": base64.b64encode(png(64, 32)).decode()}]}).encode()
        flow = workflow(ai("intro", "TASK:intro ANSWER=Olives_grow_slowly")
                        + "  - {id: pic, type: image.generate, label: Olive grove, config: {source: openai, prompt: An olive grove}}\n"
                        + ai("outro", "TASK:outro ANSWER=Harvest_is_in_autumn")
                        + "  - {id: save, type: document.export, config: {formats: [docx, html, md]}}\n",
                        [("intro", "save"), ("pic", "save"), ("outro", "save")])
        engine = self.engine()
        with mock.patch.object(video_media, "_post", return_value=answer), no_typst():
            run_id = engine.start(flow)
            self.assertEqual(engine.wait(run_id, 60), "succeeded", engine.get(run_id)["nodes"]["save"].get("error"))
        folder = engine.run_dir(run_id) / "nodes" / "save"
        page = (folder / "save.html").read_text(encoding="utf-8")
        self.assertIn('alt="Olive grove"', page)
        self.assertLess(page.index("Olives grow slowly"), page.index("Olive grove"))
        self.assertLess(page.index("Olive grove"), page.index("Harvest is in autumn"))
        z = zipfile.ZipFile(folder / "save.docx")
        self.assertEqual(z.read("word/media/picture1.png"), png(64, 32))
        md = (folder / "save.md").read_text(encoding="utf-8")
        self.assertIn("*Olive grove*", md)
        self.assertNotIn(str(engine.run_dir(run_id)), md)
        # the texts keep their headings; the picture has its caption instead
        self.assertIn("## intro", md)
        self.assertNotIn("## Olive grove", md)
