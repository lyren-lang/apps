import os
import subprocess
import tempfile
import unittest
from pathlib import Path

LDU = Path(os.environ.get("LYREN_APPS_BIN", ".work/bin")).resolve() / "ldu"


class DiskUsage(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)

    def invoke(self, *args, status=0):
        result = subprocess.run(
            [LDU, *args], cwd=self.root, capture_output=True, timeout=20, check=False
        )
        self.assertEqual(result.returncode, status, result.stderr)
        if status:
            self.assertTrue(result.stderr)
        else:
            self.assertEqual(result.stderr, b"")
        return result.stdout

    def test_tree(self):
        tree = self.root / "tree"
        nested = tree / "nested dir"
        nested.mkdir(parents=True)
        (nested / "empty").mkdir()
        (nested / ".hidden").write_bytes(b"\x00\xff\n")
        (tree / "other").write_bytes(b"hello")
        self.assertEqual(self.invoke("-j", "1", "-sb", "tree"), b"8\ttree\n")
        self.assertEqual(
            self.invoke("-j", "1", "-b", "tree/"),
            b"0\ttree/nested dir/empty\n3\ttree/nested dir\n8\ttree\n",
        )
        self.assertEqual(self.invoke("-b", "-s"), b"8\t.\n")

    def test_links_are_leaves(self):
        (self.root / "dir").mkdir()
        (self.root / "dir" / "loop").symlink_to("..")
        (self.root / "broken").symlink_to("missing")
        self.assertEqual(self.invoke("-b"), b"2\t./dir\n9\t.\n")
        self.assertEqual(
            self.invoke("-sb", "dir/loop", "broken"), b"2\tdir/loop\n7\tbroken\n"
        )
        self.assertEqual(self.invoke("-b", "dir/loop/", status=1), b"")

    def test_trailing_separators_require_a_directory(self):
        (self.root / "dir").mkdir()
        (self.root / "dir" / "file").write_bytes(b"abc")
        (self.root / "link").symlink_to("dir")
        self.assertEqual(self.invoke("-b", "dir///"), b"3\tdir\n")
        self.assertEqual(self.invoke("-b", "dir//file///", status=1), b"")
        self.assertEqual(self.invoke("-b", "link///", status=1), b"")

    def test_file_sizes(self):
        total = 0
        for size in (0, 1, 65535, 65536, 65537, 2**32 + 17):
            with (self.root / str(size)).open("wb") as file:
                file.truncate(size)
            total += size
        self.assertEqual(self.invoke("-sb"), f"{total}\t.\n".encode())

    def test_many_small_files(self):
        for i in range(2200):
            (self.root / str(i)).write_bytes(b"ab")
        self.assertEqual(self.invoke("-sb"), b"4400\t.\n")

    def test_buffered_many_directories(self):
        base = self.root / "many"
        base.mkdir()
        for i in range(1800):
            sub = base / f"dir_{i:04d}_with_longer_name_for_buffer_flush"
            sub.mkdir()
            (sub / "f").write_bytes(b"x")
        out = self.invoke("-b", "many")
        lines = out.splitlines()
        self.assertEqual(len(lines), 1801)
        self.assertEqual(lines[-1], b"1800\tmany")

    def test_operands_and_missing_path(self):
        (self.root / "-file").write_bytes(b"abc")
        (self.root / "zero").touch()
        self.assertEqual(
            self.invoke("--block-bytes", "--summarize", "zero", "--", "-file"),
            b"0\tzero\n3\t-file\n",
        )
        self.assertEqual(self.invoke("-b", "absent", "zero", status=1), b"0\tzero\n")

    def test_usage(self):
        self.assertIn(b"Usage: ldu", self.invoke("--help"))
        for args in (
            (),
            ("-sk",),
            ("-s",),
            ("-b", "-j"),
            ("-j", "2", "-b"),
            ("-b", "--unknown"),
        ):
            with self.subTest(args=args):
                self.assertEqual(self.invoke(*args, status=2), b"")
