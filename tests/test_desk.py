from contextlib import redirect_stdout
from io import StringIO
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import desk


class DeskTest(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name) / "阅读 demo"

    def cli(self, action, *args):
        output = StringIO()
        with redirect_stdout(output):
            desk.main([action, str(self.root), *args])
        return output.getvalue()

    def start(self):
        self.cli("init")
        self.file = self.root / "Inbox/books/test 书.txt"
        self.file.write_text("开头\n这是一份样本。\n", "utf8")
        self.sid = self.cli("scan").split()[0]
        return self.draft()

    def draft(self, **fields):
        self.cli("draft", self.sid)
        path = next(p for p in (self.root / "Drafts").glob("*.json")
                    if not json.loads(p.read_text("utf8"))["question"])
        review = json.loads(path.read_text("utf8"))
        review.update(question="如何判断？", body="这是我的判断。",
                      evidence=[dict(file=1, location="L2", quote="样本", claim="有一份样本")])
        review.update(fields)
        path.write_text(json.dumps(review), "utf8")
        return path

    def test_demo_is_offline_and_scan_is_repeatable(self):
        with patch("zotero.sources", side_effect=AssertionError):
            self.cli("demo")
            home = self.root / "Home.md"
            old = home.read_bytes()
            self.assertIn("续读", self.cli("scan"))
            self.assertIn("修书散记", self.cli("scan"))
            self.assertEqual(old, home.read_bytes())
            self.assertIn("2 篇笔记", self.cli("check"))
            with self.assertRaises(FileExistsError):
                self.cli("demo")

    def test_wrong_position(self):
        path = self.start()
        self.assertIn("[L2]", self.cli("read", self.sid))
        path.write_text(path.read_text("utf8").replace("L2", "L1"), "utf8")
        with self.assertRaisesRegex(ValueError, "短引"):
            self.cli("publish", self.sid)
        self.assertEqual(list((self.root / "Notes").iterdir()), [])

    def test_source_change_rejects_draft(self):
        old = self.start()
        before = old.read_bytes()
        self.file.write_text("新稿\n这是一份样本。\n", "utf8")
        with self.assertRaisesRegex(ValueError, "草稿"):
            self.cli("publish", self.sid)
        self.draft()
        self.assertEqual(before, old.read_bytes())

    def test_progress_and_handwriting(self):
        path = self.start()
        review = json.loads(path.read_text("utf8"))
        review.update(complete=False)
        path.write_text(json.dumps(review), "utf8")
        with self.assertRaises(ValueError):
            self.cli("publish", self.sid)
        review.update(next="第三节")
        path.write_text(json.dumps(review), "utf8")
        self.cli("publish", self.sid)
        self.assertIn("第三节", self.cli("scan"))
        note = next((self.root / "Notes").glob("*.md"))
        with note.open("a", encoding="utf8") as f:
            f.write("手写旁批")
        expected = note.read_bytes()
        self.draft()
        self.cli("publish", self.sid)
        self.assertEqual(note.read_bytes(), expected)
        self.assertIn("上次读到这里", next(note.parent.glob("0002*")).read_text("utf8"))
        self.assertIn("0 项", self.cli("scan"))
        with self.assertRaisesRegex(ValueError, "读完"):
            self.cli("publish", self.sid)
        self.file.write_text("更正", "utf8")
        self.assertIn("来源已更新", self.cli("scan"))

    def test_manual_index_protected(self):
        self.start()
        home = self.root / "Home.md"
        home.write_text("我的首页", "utf8")
        self.cli("scan", "--dry-run")
        with self.assertRaisesRegex(ValueError, "手动修改"):
            self.cli("scan")
        self.assertEqual("我的首页", home.read_text("utf8"))

    def test_unsafe_title_and_missing_source(self):
        path = self.start()
        review = json.loads(path.read_text("utf8"))
        review["title"] = "../../outside"
        path.write_text(json.dumps(review), "utf8")
        self.cli("publish", self.sid)
        self.assertEqual(len(list((self.root / "Notes").glob("*.md"))), 1)
        self.file.rename(self.root / "moved.txt")
        with self.assertRaisesRegex(ValueError, "来源"):
            self.cli("check")

    def test_zotero(self):
        self.cli("init", "--tag", "desk")
        item = dict(id="zotero:ABCD1234", kind="papers", title="Example",
                    links=["zotero://open-pdf/library/items/ABCD1234"], version="1")
        with patch("zotero.sources", return_value=[item]) as query:
            self.sid = self.cli("scan").split()[0]
            query.assert_called_once_with("desk")
            self.draft(evidence=[dict(file=1, location="PDF p.9", claim="示例", quote="")])
            self.cli("publish", self.sid)
            note = next((self.root / "Notes").glob("*.md")).read_text("utf8")
            self.assertIn("人工定位", note)
            self.assertIn("?page=9", note)
            item["version"] = "2"
            self.assertIn("来源已更新", self.cli("scan"))

    def test_read_opens_only_selected_source(self):
        self.start()
        other = self.file.with_name("private.txt")
        other.write_text("private", "utf8")
        original = Path.open

        def guard(path, *args, **kwargs):
            if path.name == other.name:
                raise AssertionError("unselected file opened")
            return original(path, *args, **kwargs)

        with patch.object(Path, "open", guard):
            self.assertNotIn("private", self.cli("read", self.sid))

    def test_failed_encoding_does_not_leave_empty_note(self):
        path = self.start()
        data = json.loads(path.read_text("utf8"))
        data["body"] = "\ud800"
        path.write_text(json.dumps(data), "utf8")
        with self.assertRaises(ValueError):
            self.cli("publish", self.sid)
        self.assertEqual(list((self.root / "Notes").iterdir()), [])
        self.assertIn("待阅", self.cli("scan"))

    def test_concurrent_publish_is_blocked(self):
        self.start()
        with desk.writer(self.root), self.assertRaises(OSError):
            self.cli("publish", self.sid)
        self.cli("publish", self.sid)
        self.assertIn("1 篇笔记", self.cli("check"))

    def test_empty_page_message_is_not_a_quote(self):
        self.start()
        self.file.write_text("", "utf8")
        self.draft(evidence=[dict(file=1, location="L1", claim="空白", quote="未提取到")])
        with self.assertRaisesRegex(ValueError, "短引"):
            self.cli("publish", self.sid)

    def test_demo_series_and_explicit_list(self):
        self.cli("demo")
        sid = next(line.split()[0] for line in self.cli("scan").splitlines()
                   if "修书散记" in line)
        files = self.cli("read", sid, "--list").splitlines()
        self.assertEqual(len(files), 2)
        self.assertIn("/01 ", files[0])
        self.assertIn("/02 ", files[1])
        self.assertNotIn("01 ", self.cli("read", sid, "--file", "2"))

    def test_refuse_existing_folder(self):
        self.root.mkdir()
        with self.assertRaises(FileExistsError):
            self.cli("init")
        self.assertFalse(list(self.root.iterdir()))
