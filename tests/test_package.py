from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from zipfile import ZipFile

from package_reader import build


class PackageTests(unittest.TestCase):
    def test_reader_only(self):
        with TemporaryDirectory() as tmp:
            target = Path(tmp) / "reader.zip"
            build(target)
            with ZipFile(target) as archive:
                self.assertEqual(archive.namelist(), ["SKILL.md", "LICENSE"])
                self.assertIn("MIT License", archive.read("LICENSE").decode())
                text = archive.read("SKILL.md").decode()
                self.assertIn("name: readingdesk-paper-reader", text)
                for forbidden in ["desk.py", "http://", "https://", "../", "file://", "zotero://"]:
                    self.assertNotIn(forbidden, text)
            with self.assertRaises(FileExistsError):
                build(target)
