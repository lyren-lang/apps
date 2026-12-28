import os
import subprocess
import tempfile
import unittest
from pathlib import Path

LDIFF = Path(os.environ.get("LYREN_APPS_BIN", ".work/bin")).resolve() / "ldiff"


class DiffTests(unittest.TestCase):
    def setUp(self):
        work = tempfile.TemporaryDirectory()
        self.addCleanup(work.cleanup)
        self.root = Path(work.name)
        (self.root / "a").write_bytes(b"a\nb\nc\nd\ne\n")
        (self.root / "b").write_bytes(b"a\nB\nc\nD\ne\n")

    def invoke(self, *args, data=b"", status=1):
        result = subprocess.run(
            [LDIFF, *args],
            cwd=self.root,
            input=data,
            capture_output=True,
            timeout=10,
            check=False,
        )
        self.assertEqual(result.returncode, status, result)
        if status == 2:
            self.assertIn(b"ldiff:", result.stderr)
            self.assertEqual(result.stdout, b"")
        else:
            self.assertEqual(result.stderr, b"")
        return result.stdout

    def test_labels_and_context(self):
        self.assertEqual(
            self.invoke("-u", "--label", "old file", "--label", "新", "a", "b"),
            "--- old file\n+++ 新\n@@ -1,5 +1,5 @@\n a\n-b\n+B\n c\n-d\n+D\n e\n".encode(),
        )
        self.assertEqual(
            self.invoke("-U", "0", "a", "b"),
            b"--- a\n+++ b\n@@ -2 +2 @@\n-b\n+B\n@@ -4 +4 @@\n-d\n+D\n",
        )

    def test_stdin_and_missing_line_break(self):
        (self.root / "-x").write_bytes(b"x")
        self.assertEqual(
            self.invoke("-L", "left", "--", "-", "-x", data=b"x\n"),
            b"--- left\n+++ -x\n@@ -1 +1 @@\n-x\n+x\n\\ No newline at end of file\n",
        )
        self.assertEqual(
            self.invoke("-U", "1", "--", "-x", "-"),
            b"--- -x\n+++ -\n@@ -1 +0,0 @@\n-x\n\\ No newline at end of file\n",
        )

    def test_brief_and_identical(self):
        self.assertEqual(self.invoke("-q", "a", "b"), b"Files a and b differ\n")
        self.assertEqual(
            self.invoke("--brief", "-L", "first", "-", "a"),
            b"Files first and a differ\n",
        )
        for args in [("a", "a"), ("-q", "a", "-"), ("-", "-")]:
            self.assertEqual(self.invoke(*args, data=b"a\nb\nc\nd\ne\n", status=0), b"")

    def test_usage(self):
        self.assertIn(b"Usage: ldiff", self.invoke("--help", status=0))
        for args in [
            (),
            ("a",),
            ("a", "b", "c"),
            ("-z", "a", "b"),
            ("-U",),
            ("--label",),
            ("-L", "1", "-L", "2", "-L", "3", "a", "b"),
            ("-L", "x\ny", "a", "b"),
        ]:
            with self.subTest(args=args):
                self.invoke(*args, status=2)
        for n in ("", "-1", "1x", "4294967296"):
            self.invoke("-U", n, "a", "b", status=2)

    def test_read_errors(self):
        (self.root / "bad").write_bytes(b"\xff")
        for name in ("missing", ".", "bad", "-"):
            with self.subTest(name=name):
                self.invoke("-q", "a", name, data=b"\xff", status=2)


if __name__ == "__main__":
    unittest.main()
