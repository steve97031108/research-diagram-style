import base64
import tempfile
import unittest
import urllib.parse
import xml.etree.ElementTree as ET
import zlib
from pathlib import Path

from research_figures import Book, Figure, svg_check
from research_figures.drawio import model, remove_svg_notice


class Tests(unittest.TestCase):
    def setUp(self):
        t = tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        self.out = Path(t.name)
        f = Figure("Test", 250, 100, uid="one", theme="violet")
        f.box("x", "A < B", 10, 20, 80, 50)
        f.box("y", "B", 160, 20, 80, 50)
        f.edge("x", "y")
        self.b = f.book
        self.b.merge(Figure("Other", 20, 20, uid="two").book)

    def test_roundtrip(self):
        self.b.split(self.out)
        book = Book()
        for file in sorted(self.out.glob("*.drawio")):
            book.merge(Book(file))
        self.assertFalse(book.diff(self.b))
        with self.assertRaises(ValueError):
            book.merge(self.b)
        with self.assertRaises(FileExistsError):
            book.save(self.out / "001.drawio")

    def test_compressed(self):
        page = self.b.page("one")
        raw = urllib.parse.quote(ET.tostring(model(page), encoding="unicode")).encode()
        page.clear()
        page.set("id", "one")
        page.text = base64.b64encode(zlib.compress(raw)[2:-4]).decode()
        self.b.edit(
            "one",
            {"x": {"text": "新标签", "geometry": {"x": -2}}},
            colors={"#EEEDF5": "#FFFFFF"},
        )
        node = model(page).find(".//mxCell[@id='x']")
        self.assertEqual(node.get("value"), "新标签")
        self.assertIn("fillColor=#FFFFFF", node.get("style"))
        self.assertTrue(list(self.b.check()))
        with self.assertRaises(KeyError):
            self.b.edit("one", {"missing": {"text": "wrong"}})

    def test_notice(self):
        a = self.out / "a.svg"
        a.write_text(
            '<svg xmlns="http://www.w3.org/2000/svg"><text>OK</text><switch><a href="https://www.drawio.com/doc/faq/svg-export-text-problems"><text>Text is not SVG - cannot display</text></a></switch></svg>'
        )
        self.assertTrue(svg_check(a)["fallback"])
        b = self.out / "b.svg"
        self.assertFalse(remove_svg_notice(a, b)["fallback"])
        self.assertEqual("".join(ET.parse(b).getroot().itertext()), "OK")
