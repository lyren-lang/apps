import os
import subprocess
import tempfile
import unittest
from pathlib import Path

GREP = Path(os.environ.get("LYREN_APPS_BIN", ".work/bin")).resolve() / "lgrep"


class GrepTests(unittest.TestCase):
    def search(self, *args, data=b"", status=0):
        result = subprocess.run(
            [GREP, *args], input=data, capture_output=True, timeout=10, check=False
        )
        self.assertEqual(result.returncode, status, result.stderr)
        if status == 2:
            self.assertTrue(result.stderr)
        else:
            self.assertEqual(result.stderr, b"")
        return result.stdout

    def test_count_lines(self):
        self.assertEqual(
            self.search("--no-config", "-j1", "-c", "ok", "-", data=b"okok\r\nx\nok"),
            b"2\n",
        )
        self.assertEqual(self.search("-c", "ok", data=b"no\n", status=1), b"")

    def test_expression(self):
        data = b"aa4 xx 432\naa7 123\nbb8zzz712\naa4 12\nzaa4 343\n"
        pattern = r"^(aa[3-5]|bb[89]).*[147][0-9]{2}$"
        self.assertEqual(self.search(pattern, data=data), b"aa4 xx 432\nbb8zzz712\n")

    def test_literal(self):
        self.assertEqual(self.search("-F", "[", data=b"[]\nx\n"), b"[]\n")
        self.assertEqual(self.search("--", "-v", data=b"-v\n"), b"-v\n")
        long = b"a." * 50
        self.assertEqual(
            self.search("-F", long.decode(), data=b"aa" * 50 + b"\n" + long),
            long + b"\n",
        )

    def test_boundaries(self):
        self.assertEqual(self.search("", status=1), b"")
        self.assertEqual(self.search("^$", data=b"\r\nx\n\n"), b"\n\n")
        line = b"x" * 65535 + "燕".encode() + b"y" * 65536
        self.assertEqual(self.search("燕", data=line), line + b"\n")

    def test_file_and_tree(self):
        with tempfile.TemporaryDirectory() as root:
            top = Path(root)
            sub = top / "sub dir"
            sub.mkdir()
            (sub / "loop").symlink_to(top, target_is_directory=True)
            a = sub / "a"
            a.write_bytes(b"x1\nx2")
            b = top / "b"
            b.write_bytes(b"x3\n")
            (top / "alias").symlink_to(b)
            (top / "other").write_bytes(b"none\n")
            self.assertEqual(self.search("x", a), b"x1\nx2\n")
            self.assertCountEqual(
                self.search("-c", "x", top).decode().splitlines(),
                [f"{a}:2", f"{b}:1"],
            )
            self.assertCountEqual(
                self.search("x[23]", top).decode().splitlines(),
                [f"{a}:x2", f"{b}:x3"],
            )
            self.assertEqual(self.search("never", top, status=1), b"")
            self.search("x", top / "missing", status=2)
            (top / "invalid").write_bytes(b"\xff")
            self.search("x", top, status=2)

    def test_usage_and_invalid_input(self):
        self.assertIn(b"Usage", self.search("--help"))
        for args in [(), ("-j2", "x"), ("[",), ("a", "b", "c"), ("--",)]:
            with self.subTest(args=args):
                self.assertEqual(self.search(*args, status=2), b"")
        self.search(".", data=b"\xff", status=2)


if __name__ == "__main__":
    unittest.main()
