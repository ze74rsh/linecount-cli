import io
import json
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

from linecount.cli import count_tree, main, parse_exts, summarize


def write(root, name, text):
    path = Path(root) / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return path


class ParseExtsTest(unittest.TestCase):
    def test_strips_dots_and_duplicates(self):
        self.assertEqual(parse_exts("py,.py, sh"), ("py", "sh"))

    def test_rejects_unknown_extension(self):
        with self.assertRaises(Exception):
            parse_exts("md")

    def test_rejects_empty_value(self):
        with self.assertRaises(Exception):
            parse_exts(" , ")


class CountTreeTest(unittest.TestCase):
    def test_counts_selected_extensions(self):
        with tempfile.TemporaryDirectory() as tmp:
            write(tmp, "a.py", "# comment\n\nvalue = 1\n")
            write(tmp, "b.sh", "#!/usr/bin/env bash\necho hi\n")
            write(tmp, "notes.md", "ignored\n")
            results = count_tree(tmp, ("py", "sh"))
            by_name = {Path(stats.path).name: stats for stats in results}
            self.assertEqual(set(by_name), {"a.py", "b.sh"})
            self.assertEqual(by_name["a.py"].code, 1)
            self.assertEqual(by_name["a.py"].comment, 1)
            self.assertEqual(by_name["a.py"].blank, 1)
            self.assertEqual(by_name["b.sh"].comment, 1)
            self.assertEqual(by_name["b.sh"].code, 1)

    def test_skips_cache_directories(self):
        with tempfile.TemporaryDirectory() as tmp:
            write(tmp, "pkg/__pycache__/junk.py", "x = 1\n")
            write(tmp, "pkg/real.py", "x = 1\n")
            results = count_tree(tmp, ("py",))
            names = [Path(stats.path).name for stats in results]
            self.assertEqual(names, ["real.py"])

    def test_summarize_totals(self):
        with tempfile.TemporaryDirectory() as tmp:
            write(tmp, "a.py", "x = 1\ny = 2\n")
            write(tmp, "b.py", "# only a comment\n")
            totals = summarize(count_tree(tmp, ("py",)))
            self.assertEqual(totals["files"], 2)
            self.assertEqual(totals["code"], 2)
            self.assertEqual(totals["comment"], 1)


class MainTest(unittest.TestCase):
    def test_json_output(self):
        with tempfile.TemporaryDirectory() as tmp:
            write(tmp, "a.py", "x = 1\n")
            buffer = io.StringIO()
            with redirect_stdout(buffer):
                code = main([tmp, "--ext", "py", "--json"])
            self.assertEqual(code, 0)
            payload = json.loads(buffer.getvalue())
            self.assertEqual(payload["totals"]["code"], 1)
            self.assertEqual(payload["extensions"], ["py"])

    def test_missing_path_exits(self):
        with self.assertRaises(SystemExit):
            main(["/definitely/not/here", "--ext", "py"])

    def test_no_matches_exits_one(self):
        with tempfile.TemporaryDirectory() as tmp:
            buffer = io.StringIO()
            with redirect_stdout(buffer):
                code = main([tmp, "--ext", "py"])
            self.assertEqual(code, 1)


if __name__ == "__main__":
    unittest.main()
