import io
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

from linecount.cli import main


def write(root, name, text):
    path = Path(root) / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return path


class TopLimitTest(unittest.TestCase):
    def test_limit_trims_rows_but_not_totals(self):
        with tempfile.TemporaryDirectory() as tmp:
            write(tmp, "small.py", "x = 1\n")
            write(tmp, "big.py", "x = 1\ny = 2\nz = 3\n")
            buffer = io.StringIO()
            with redirect_stdout(buffer):
                code = main([tmp, "--ext", "py", "--top", "1"])
            self.assertEqual(code, 0)
            output = buffer.getvalue()
            self.assertIn("big.py", output)
            self.assertNotIn("small.py", output)
            self.assertIn("total", output)
            self.assertIn("4", output)


if __name__ == "__main__":
    unittest.main()
