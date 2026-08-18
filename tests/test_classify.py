import unittest

from linecount.classify import BLANK, CODE, COMMENT, classify, spec_for


class SpecLookupTest(unittest.TestCase):
    def test_known_extension(self):
        self.assertIsNotNone(spec_for("py"))

    def test_lookup_is_case_insensitive(self):
        self.assertIs(spec_for("PY"), spec_for("py"))

    def test_unknown_extension(self):
        self.assertIsNone(spec_for("md"))

    def test_empty_extension(self):
        self.assertIsNone(spec_for(""))


class ClassifyTest(unittest.TestCase):
    def setUp(self):
        self.py = spec_for("py")

    def test_blank_line(self):
        self.assertEqual(classify("   \n", self.py), (BLANK, False))

    def test_hash_comment(self):
        self.assertEqual(classify("# note\n", self.py), (COMMENT, False))

    def test_indented_comment(self):
        self.assertEqual(classify("    # note\n", self.py), (COMMENT, False))

    def test_code_line(self):
        self.assertEqual(classify("value = 1\n", self.py), (CODE, False))

    def test_single_line_docstring(self):
        self.assertEqual(classify('\"\"\"Doc.\"\"\"\n', self.py), (COMMENT, False))

    def test_block_opens(self):
        self.assertEqual(classify('\"\"\"Start\n', self.py), (COMMENT, True))

    def test_block_closes(self):
        self.assertEqual(classify('end\"\"\"\n', self.py, True), (COMMENT, False))

    def test_block_close_then_code(self):
        self.assertEqual(classify('\"\"\"Doc.\"\"\" value = 1\n', self.py), (CODE, False))

    def test_c_style_block(self):
        spec = spec_for("js")
        self.assertEqual(classify("/* start\n", spec), (COMMENT, True))
        self.assertEqual(classify("still inside\n", spec, True), (COMMENT, True))
        self.assertEqual(classify("end */\n", spec, True), (COMMENT, False))


if __name__ == "__main__":
    unittest.main()
