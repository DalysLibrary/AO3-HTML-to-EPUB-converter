from __future__ import annotations

import shutil
import tempfile
import unittest
import zipfile
from pathlib import Path
from unittest.mock import patch

from ao3_epub import make_epub, parse_ao3, validate_epub
from ao3_file_converter import run_batch
from ao3_formats import convert_one, find_html_files, normalize_formats


SAMPLE_HTML = """<!doctype html>
<html><head><meta charset="utf-8"><style>.userstuff p { text-align: justify; }</style></head>
<body>
<div id="preface">
  <h1>Test Work</h1>
  <h3 class="byline"><a rel="author">Example Author</a></h3>
  <p>Posted originally on the <a href="https://archiveofourown.org/">Archive of Our Own</a>
  at <a href="https://archiveofourown.org/works/12345678">https://archiveofourown.org/works/12345678</a>.</p>
  <dl class="tags"><dt>Rating:</dt><dd><a>General Audiences</a></dd>
  <dt>Language:</dt><dd>English</dd></dl>
  <div class="summary"><blockquote><p>A test summary.</p></blockquote></div>
</div>
<div id="chapters"><div class="userstuff"><h2>Chapter One</h2><p>Hello <em>world</em>.</p></div></div>
<div id="afterword"><p>End notes.</p></div>
</body></html>"""


class FakeBook:
    def __init__(self, source):
        self.source = Path(source)

    def write(self, target):
        shutil.copyfile(self.source, target)


class FakeBookport:
    @staticmethod
    def read(source):
        return FakeBook(source)


class ConverterTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.source = self.root / "test.html"
        self.source.write_text(SAMPLE_HTML, encoding="utf-8")
        self.output = self.root / "output"

    def tearDown(self):
        self.temp.cleanup()

    def test_parse_ao3_metadata(self):
        data = parse_ao3(self.source)
        self.assertEqual(data["title"], "Test Work")
        self.assertEqual(data["authors"], ["Example Author"])
        self.assertEqual(data["work_id"], "12345678")
        self.assertEqual(data["language"], "English")

    def test_make_and_validate_epub(self):
        target = self.output / "test.epub"
        make_epub(self.source, target)
        self.assertTrue(validate_epub(target))
        with zipfile.ZipFile(target) as archive:
            self.assertEqual(archive.namelist()[0], "mimetype")
            opf = archive.read("OEBPS/content.opf").decode("utf-8")
            self.assertIn("ao3WorkId", opf)
            self.assertIn("12345678", opf)
            preface = archive.read("OEBPS/section1.xhtml").decode("utf-8")
            self.assertIn("id=\"preface\"", preface)

    def test_all_formats_reuse_epub(self):
        real_import = __import__("importlib").import_module

        def import_module(name):
            return FakeBookport if name == "bookport" else real_import(name)

        with patch("ao3_formats.importlib.import_module", side_effect=import_module):
            results = convert_one(self.source, self.output, ("epub", "azw3", "mobi", "pdf"))
        self.assertEqual([item.status for item in results], ["converted"] * 4)
        for extension in ("epub", "azw3", "mobi", "pdf"):
            self.assertTrue((self.output / f"test.{extension}").is_file())
        self.assertFalse(any(path.name.startswith(".test.part") for path in self.output.iterdir()))

    def test_existing_outputs_are_skipped_independently(self):
        self.output.mkdir()
        existing = self.output / "test.epub"
        existing.write_bytes(b"leave me alone")
        results = convert_one(self.source, self.output, ("epub",), overwrite=False)
        self.assertEqual(results[0].status, "skipped")
        self.assertEqual(existing.read_bytes(), b"leave me alone")

    def test_recursive_file_discovery(self):
        nested = self.root / "nested"
        nested.mkdir()
        (nested / "second.htm").write_text(SAMPLE_HTML, encoding="utf-8")
        self.assertEqual(find_html_files(self.root, recursive=False), [self.source])
        self.assertEqual(len(find_html_files(self.root, recursive=True)), 2)

    def test_recursive_batch_mirrors_subfolders(self):
        input_folder = self.root / "input"
        nested = input_folder / "nested"
        nested.mkdir(parents=True)
        (nested / "same.html").write_text(SAMPLE_HTML, encoding="utf-8")
        converted, skipped, failed = run_batch(
            input_folder, self.output, ("epub",), recursive=True
        )
        self.assertEqual((converted, skipped, failed), (1, 0, 0))
        self.assertTrue((self.output / "nested" / "same.epub").is_file())

    def test_format_validation(self):
        self.assertEqual(normalize_formats(["EPUB", ".pdf", "epub"]), ("epub", "pdf"))
        with self.assertRaises(ValueError):
            normalize_formats(["docx"])


if __name__ == "__main__":
    unittest.main()
