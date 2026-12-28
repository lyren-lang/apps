import os
import subprocess
import tempfile
import unittest
from pathlib import Path

LFD = Path(os.environ.get("LYREN_APPS_BIN", ".work/bin")).resolve() / "lfd"


class FinderTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        for name in (
            "Read Me.LOG",
            "note.txt",
            "catalog",
            ".log",
            ".cache/old.log",
            "src/report.log",
            "src/archive.tar.gz",
            "src/deep/part09.Log",
            "src/deep/part12.txt",
            "src/雪.log",
            "src/.private.log",
        ):
            path = self.root / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.touch()
        (self.root / "src/deep/up").symlink_to("../..", target_is_directory=True)
        (self.root / "dangling").symlink_to("missing")

    def invoke(self, *args, status=0):
        result = subprocess.run(
            [LFD, *args],
            cwd=self.root,
            capture_output=True,
            text=True,
            timeout=10,
            check=False,
        )
        self.assertEqual(result.returncode, status, result.stderr)
        if status:
            self.assertTrue(result.stderr)
            self.assertEqual(result.stdout, "")
        else:
            self.assertEqual(result.stderr, "")
        return result.stdout

    def paths(self, *args):
        return sorted(self.invoke(*args).splitlines())

    def test_extensions_and_absolute_root(self):
        expected = [
            "Read Me.LOG",
            "src/deep/part09.Log",
            "src/report.log",
            "src/雪.log",
        ]
        self.assertEqual(
            self.paths("-t", "f", "-e", "log", ".", self.root),
            [str(self.root / name) for name in expected],
        )
        self.assertEqual(
            self.paths("--extension", ".tar.gz", "-e", "txt"),
            ["note.txt", "src/archive.tar.gz", "src/deep/part12.txt"],
        )

    def test_pattern_matches_basename(self):
        self.assertEqual(
            self.paths(r"^part[0-9]+\.(txt|log)$", "src/"),
            ["src/deep/part09.Log", "src/deep/part12.txt"],
        )
        self.assertEqual(self.paths("read me"), ["Read Me.LOG"])
        self.assertEqual(self.paths("READ ME"), [])
        self.assertEqual(self.paths("src", "src"), [])
        self.assertEqual(self.paths("雪"), ["src/雪.log"])

    def test_depth_and_directory_suffix(self):
        self.assertEqual(self.paths("-d", "0"), [])
        self.assertEqual(self.paths("--max-depth", "1", "--type", "dir"), ["src/"])
        self.assertEqual(
            self.paths("-d", "2", "-t", "directory", ".", "."),
            ["./src/", "./src/deep/"],
        )
        self.assertEqual(
            self.paths("-d", "1", "-t", "file", ".", "src"),
            ["src/archive.tar.gz", "src/report.log", "src/雪.log"],
        )

    def test_links_are_leaves(self):
        self.assertEqual(self.paths("-t", "l"), ["dangling", "src/deep/up"])
        self.assertEqual(
            self.paths("-t", "d", "-t", "symlink"),
            ["dangling", "src/", "src/deep/", "src/deep/up"],
        )
        self.assertEqual(len(self.paths()), 12)

    def test_hidden_paths(self):
        self.assertEqual(
            self.paths("--hidden", "old|private"),
            [".cache/old.log", "src/.private.log"],
        )
        self.assertEqual(self.paths("-H", "--no-hidden", "old|private"), [])
        self.assertEqual(self.paths("-H", "-e", "log", r"^\."), ["src/.private.log"])

    def test_invalid_roots(self):
        for root in ("missing", "note.txt", ""):
            with self.subTest(root=root):
                self.invoke(".", root, status=1)

    def test_help_and_usage(self):
        self.assertIn("Usage: lfd", self.invoke("--help"))
        for args in (
            ["-t"],
            ["-e"],
            ["-d"],
            ["-d", "-1"],
            ["-d", "4294967296"],
            ["-e", ""],
            ["-t", "unknown"],
            ["--unknown"],
            ["["],
            [".", ".", "."],
        ):
            with self.subTest(args=args):
                self.invoke(*args, status=2)
