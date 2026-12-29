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

    def test_ambiguous_repeated_lines(self):
        (self.root / "a").write_bytes(b"a\nb\na\n")
        (self.root / "b").write_bytes(b"b\na\nb\n")
        self.assertEqual(
            self.invoke("a", "b"),
            b"--- a\n+++ b\n@@ -1,3 +1,3 @@\n+b\n a\n b\n-a\n",
        )

    def test_repeated_deletions_and_insertions_around_equal_blocks(self):
        block = b"same\n" * 8
        (self.root / "a").write_bytes(block + b"old\nold\n" + block + b"end\n")
        (self.root / "b").write_bytes(block + b"first\n" + block + b"next\nend\n")
        self.assertEqual(
            self.invoke("-U", "0", "a", "b"),
            b"--- a\n+++ b\n@@ -9,2 +9 @@\n-old\n-old\n+first\n"
            b"@@ -18,0 +18 @@\n+next\n",
        )

    def test_sparse_replacements_in_short_lines(self):
        rows = [f"a{i}\n" for i in range(50_000)]
        (self.root / "a").write_text("".join(rows))
        expected = ["--- a\n+++ b\n"]
        for i in range(0, len(rows), 100):
            rows[i] = f"b{i}\n"
            expected.append(f"@@ -{i + 1} +{i + 1} @@\n-a{i}\n+b{i}\n")
        (self.root / "b").write_text("".join(rows))
        self.assertEqual(self.invoke("-U", "0", "a", "b"), "".join(expected).encode())

    def test_unterminated_line_is_not_a_prefix_match(self):
        block = b"same\n" * 16
        (self.root / "a").write_bytes(block + b"end")
        self.assertEqual(
            self.invoke("-U", "0", "a", "-", data=block + b"ending\n"),
            b"--- a\n+++ -\n@@ -17 +17 @@\n-end\n\\ No newline at end of file\n+ending\n",
        )

    def test_large_aligned_blocks_and_sparse_edits(self):
        old = [f"row {i:04d}\n" for i in range(260)]
        new = list(old)
        new[70] = "row 0070 edited\n"
        new.insert(140, "inserted line\n")
        del new[210]
        (self.root / "a").write_text("".join(old))
        (self.root / "b").write_text("".join(new))
        self.assertEqual(
            self.invoke("-U", "0", "a", "b"),
            b"--- a\n+++ b\n"
            b"@@ -71 +71 @@\n-row 0070\n+row 0070 edited\n"
            b"@@ -140,0 +141 @@\n+inserted line\n"
            b"@@ -210 +210,0 @@\n-row 0209\n",
        )

    def test_line_breaks_at_each_byte_of_a_word(self):
        for width in range(25):
            line = b"x" * width + b"\n"
            with self.subTest(width=width):
                (self.root / "a").write_bytes(line + b"before\n" + line)
                (self.root / "b").write_bytes(line + b"after\n" + line)
                self.assertEqual(
                    self.invoke("-U", "0", "a", "b"),
                    b"--- a\n+++ b\n@@ -2 +2 @@\n-before\n+after\n",
                )

    def test_full_words_without_a_final_newline(self):
        common = "四月ab".encode()
        self.assertEqual(len(common), 8)
        (self.root / "a").write_bytes(common + b"\n" + common)
        self.assertEqual(
            self.invoke("-U", "0", "a", "-", data=common + b"\n"),
            b"--- a\n+++ -\n@@ -2 +1,0 @@\n-"
            + common
            + b"\n\\ No newline at end of file\n",
        )

    def test_touching_context_and_large_count(self):
        (self.root / "a").write_bytes(b"a\nx\ny\nb\nz\n")
        (self.root / "b").write_bytes(b"A\nx\ny\nB\nz\n")
        for count in ("1", "4294967295"):
            self.assertEqual(
                self.invoke("-U", count, "a", "b"),
                b"--- a\n+++ b\n@@ -1,5 +1,5 @@\n-a\n+A\n x\n y\n-b\n+B\n z\n",
            )

    def test_empty_input_and_line_endings(self):
        (self.root / "a").write_bytes(b"")
        self.assertEqual(
            self.invoke("a", "-", data=b"\r\n\nlast"),
            b"--- a\n+++ -\n@@ -0,0 +1,3 @@\n+\r\n+\n+last\n\\ No newline at end of file\n",
        )
        self.invoke("a", "-", data=b"ok\n\xff", status=2)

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

    def test_simd_utf8_and_span_equality_boundaries(self):
        # Verify SIMD ASCII/UTF-8 check catches invalid bytes past 64-byte chunks
        # and accepts valid multi-byte UTF-8 past 64-byte chunks.
        (self.root / "bad_tail").write_bytes(b"a" * 70 + b"\xff\n")
        self.invoke("-q", "a", "bad_tail", status=2)
        pad = b"x" * 70 + "日本語\n".encode()
        (self.root / "u1").write_bytes(pad * 80)
        (self.root / "u2").write_bytes(pad * 64 + b"changed\n" + pad * 15)
        out = self.invoke("-U", "0", "u1", "u2")
        self.assertIn(b"-x" + b"x" * 69, out)
        self.assertIn(b"+changed\n", out)


if __name__ == "__main__":
    unittest.main()
