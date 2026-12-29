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

    def test_rejected_directories_still_lead_to_matching_files(self):
        self.assertEqual(
            self.invoke("-t", "f", "-e", "log", "^part", "./src//"),
            "./src//deep/part09.Log\n",
        )
        self.assertEqual(
            self.invoke("-d", "1", "-t", "f", "-e", "log", "^part", "./src//"),
            "",
        )

    def test_special_entry_and_repeated_types(self):
        os.mkfifo(self.root / "pipe.log")
        self.assertEqual(self.invoke("-e", "log", "^pipe"), "pipe.log\n")
        self.assertEqual(self.invoke("-t", "f", "-t", "d", "-t", "l", "^pipe"), "")
        self.assertEqual(self.invoke("-t", "l", "-t", "l", "^up$"), "src/deep/up\n")

    def test_traversal_order_and_embedded_newline(self):
        (self.root / "line\nbreak").touch()
        self.assertEqual(
            self.invoke("^line|^deep$|^part09"),
            "line\nbreak\nsrc/deep/\nsrc/deep/part09.Log\n",
        )

    def test_output_across_multiple_writes(self):
        folder = self.root / "many"
        folder.mkdir()
        names = [f"{n:04}-" + "雪" * 60 for n in range(400)]
        for name in names:
            (folder / name).touch()
        self.assertEqual(self.paths(".", "many"), ["many/" + name for name in names])

    def test_output_spans_directories(self):
        names = [f"entry-{n:03}-" + "雪" * 60 for n in range(200)]
        for directory in ("outer", "outer/inner"):
            folder = self.root / directory
            folder.mkdir()
            for name in names:
                (folder / name).touch()
        lines = self.invoke("^entry-").splitlines(keepends=True)
        self.assertCountEqual(lines[: len(names)], [f"outer/{n}\n" for n in names])
        self.assertCountEqual(
            lines[len(names) :], [f"outer/inner/{n}\n" for n in names]
        )

    def test_prior_matches_survive_a_directory_read_error(self):
        root = self.root / "walk"
        child = root / "blocked"
        child.mkdir(parents=True)
        (root / "found").touch()
        self.addCleanup(child.chmod, 0o700)
        child.chmod(0)
        if os.access(child, os.R_OK):
            self.skipTest("This user can still read the directory")
        result = subprocess.run(
            [LFD, "-t", "f", ".", "walk"],
            cwd=self.root,
            capture_output=True,
            timeout=10,
            check=False,
        )
        self.assertEqual(result.returncode, 1)
        self.assertEqual(result.stdout, b"walk/found\n")
        self.assertTrue(result.stderr.startswith(b"lfd: "))

    def test_write_failure(self):
        with open(os.devnull, "rb") as read_only:
            result = subprocess.run(
                [LFD],
                cwd=self.root,
                stdout=read_only,
                stderr=subprocess.PIPE,
                timeout=10,
                check=False,
            )
        self.assertEqual(result.returncode, 1)
        self.assertTrue(result.stderr.startswith(b"lfd: "))

    def test_invalid_roots(self):
        for root in ("missing", "note.txt", ""):
            with self.subTest(root=root):
                self.invoke(".", root, status=1)

    def test_root_must_resolve_to_a_directory_before_opening(self):
        os.mkfifo(self.root / "pipe")
        (self.root / "to-pipe").symlink_to("pipe")
        (self.root / "to-file").symlink_to("note.txt")
        (self.root / "to-src").symlink_to("src", target_is_directory=True)
        for root in ("pipe", "to-pipe", "to-file"):
            with self.subTest(root=root):
                self.invoke(".", root, status=1)
                self.invoke("-d", "0", ".", root, status=1)
        self.assertEqual(self.invoke("^report", "to-src"), "to-src/report.log\n")
        self.invoke("[", "pipe", status=2)

    def test_literal_dot_and_extension_fast_paths(self):
        extra = self.root / "extra"
        extra.mkdir()
        (extra / "File_07.LOG").write_text("a")
        (extra / "file_07.txt").write_text("b")
        (extra / "notlog").write_text("c")
        (extra / "café_Log.log").write_text("d")
        self.assertEqual(
            sorted(self.invoke("-t", "f", "-e", "log", ".", "extra").splitlines()),
            ["extra/File_07.LOG", "extra/café_Log.log"],
        )
        self.assertEqual(
            sorted(self.invoke("-t", "f", "file_07", "extra").splitlines()),
            ["extra/File_07.LOG", "extra/file_07.txt"],
        )
        self.assertEqual(
            self.invoke("-t", "f", "File_07", "extra"),
            "extra/File_07.LOG\n",
        )
        self.assertEqual(
            self.invoke("-t", "f", "café_log", "extra"),
            "extra/café_Log.log\n",
        )
        self.assertEqual(
            sorted(self.invoke("-t", "f", "", "extra").splitlines()),
            [
                "extra/File_07.LOG",
                "extra/café_Log.log",
                "extra/file_07.txt",
                "extra/notlog",
            ],
        )
        self.assertEqual(
            self.invoke("-t", "f", "^file_[0-9]+\\.txt$", "extra"),
            "extra/file_07.txt\n",
        )
        only_nl = self.root / "only_nl"
        only_nl.mkdir()
        (only_nl / "\n").write_text("x")
        self.assertEqual(self.invoke("-t", "f", ".", "only_nl"), "")
        self.assertEqual(self.invoke("-t", "f", "", "only_nl"), "only_nl/\n\n")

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
