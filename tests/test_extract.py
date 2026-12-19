import io
import sys
import unittest
from pathlib import Path
from unittest.mock import Mock, patch
from zipfile import ZIP_DEFLATED, ZipFile

from extract import iter_pages


def read(suffix, data):
    stream = io.BytesIO(data)
    if suffix.lower() not in {".pdf", ".epub"}:
        stream = io.TextIOWrapper(stream, encoding="utf-8-sig")
    with patch.object(Path, "open", return_value=stream):
        return list(iter_pages(Path("sample" + suffix)))


def epub(chapter, href="second%20part.xhtml", repeats=1):
    data = io.BytesIO()
    with ZipFile(data, "w", ZIP_DEFLATED) as book:
        book.writestr("META-INF/container.xml", """
            <container xmlns="urn:oasis:names:tc:opendocument:xmlns:container">
              <rootfiles><rootfile full-path="book/package.opf"/></rootfiles>
            </container>""")
        refs = '<itemref idref="b"/>' * repeats
        book.writestr("book/package.opf", f"""
            <package xmlns="http://www.idpf.org/2007/opf">
              <manifest>
                <item id="a" href="first.xhtml" media-type="application/xhtml+xml"/>
                <item id="b" href="{href}" media-type="application/xhtml+xml"/>
                <item id="c" href="missing.xhtml" media-type="application/xhtml+xml"/>
                <item id="d" href="art.svg" media-type="image/svg+xml"/>
              </manifest>
              <spine>{refs}<itemref idref="d"/><itemref idref="a"/></spine>
            </package>""")
        book.writestr("book/first.xhtml", '<html><body><img src="art.png"/></body></html>')
        book.writestr("book/second part.xhtml", chapter)
    return data.getvalue()


class ExtractTests(unittest.TestCase):
    def test_line_locations_preserve_gaps_and_indentation(self):
        for suffix in (".MD", ".txt"):
            with self.subTest(suffix=suffix):
                self.assertEqual(read(suffix, "\ufeffAlpha\r\n\n  β".encode()),
                                 [("L1", "Alpha"), ("L3", "  β")])
        with self.assertRaises(ValueError):
            read(".txt", b"\xff")

    def test_html_only_visible_body(self):
        html = b"""<head><title>Title</title></head><body>
            <p>Sun<em>rise</em> &amp; mist</p>
            <script>unwanted()</script><style>rules</style><!-- note -->
            <div hidden><div>secret</div><img src="outside"/></div>
            <span style="DISPLAY: none">hidden</span>
            <template>draft</template><p>Lake</p></body>after"""
        self.assertEqual(read(".html", html), [("HTML body", "Sunrise & mist Lake")])
        self.assertIn("查图", read(".html", b"<img>")[0][1])

    def test_spine_order_namespaces_and_empty_page(self):
        chapter = """<html xmlns="http://www.w3.org/1999/xhtml">
            <head><title>Ignore</title></head>
            <body><p>North<script>code</script> ridge</p><p>West</p></body></html>"""
        first, last = read(".epub", epub(chapter))
        self.assertEqual(first, ("EPUB spine 1", "North ridge West"))
        self.assertEqual(last[0], "EPUB spine 3")
        self.assertIn("查图", last[1])

    def test_invalid_or_unsafe_documents(self):
        for data in (b"broken", epub("<html>"), epub("", href="https://example.invalid/a"),
                     epub('<!DOCTYPE html [<!ENTITY x "text">]><html><body>&x;</body></html>'),
                     epub("<html><body>" + "a" * 100000 + "</body></html>")):
            with self.assertRaises(ValueError):
                read(".epub", data)
        with self.assertRaises(ValueError):
            read(".bin", b"")

    def test_repeated_spine_reads_count_toward_budget(self):
        data = epub("<html><body>" + "small" * 100 + "</body></html>", repeats=5)
        self.assertEqual(len(read(".epub", data)), 6)
        with patch("extract._MAX_TOTAL", 2000), self.assertRaises(ValueError):
            read(".epub", data)

    def test_pdf_optional_dependency(self):
        with patch.dict(sys.modules, {"pypdf": None}), self.assertRaisesRegex(ValueError, "pypdf"):
            read(".pdf", b"")

    def test_pdf_physical_pages_and_reader_errors(self):
        module = Mock()
        reader = module.PdfReader.return_value
        reader.is_encrypted = False
        reader.pages = [Mock(), Mock()]
        reader.pages[0].extract_text.return_value = None
        reader.pages[1].extract_text.return_value = "Clouds"
        with patch.dict(sys.modules, {"pypdf": module}):
            blank, page = read(".pdf", b"")
            self.assertEqual(blank[0], "PDF p.1")
            self.assertIn("查图", blank[1])
            self.assertEqual(page, ("PDF p.2", "Clouds"))
            reader.is_encrypted = True
            with self.assertRaises(ValueError):
                read(".pdf", b"")
            module.PdfReader.side_effect = RuntimeError("damaged")
            with self.assertRaises(ValueError):
                read(".pdf", b"")
