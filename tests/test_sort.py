import os
import random
import subprocess
import tempfile
import unittest
from pathlib import Path

LSORT = Path(os.environ.get("LYREN_APPS_BIN", ".work/bin")).resolve() / "lsort"


def invoke(*args, data=b"", cwd=None):
    return subprocess.run(
        [LSORT, *args],
        input=data,
        capture_output=True,
        cwd=cwd,
        timeout=15,
        check=False,
    )


def lines(records):
    return b"".join(record + b"\n" for record in records)


class SortTests(unittest.TestCase):
    def check_output(self, data, expected, *args, cwd=None):
        proc = invoke(*args, data=data, cwd=cwd)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertEqual(proc.stderr, b"")
        self.assertEqual(proc.stdout, expected)

    def test_records(self):
        self.check_output(b"", b"")
        self.check_output(b"\n\n", b"\n\n")
        self.check_output(b"z\na\n\na", b"\na\na\nz\n", "-")
        self.check_output(b"a\na\r\na\x00\na", b"a\r\na\x00\na\n", "-ru")

    def test_bytes(self):
        rng = random.Random(731)
        rows = [bytes([c]) for c in range(256) if c != 10]
        rows += [
            rng.randbytes(rng.randrange(32)).replace(b"\n", b"") for _ in range(2500)
        ]
        rows += rows[:500]
        rng.shuffle(rows)
        self.check_output(lines(rows), lines(sorted(rows)), "--parallel=1")
        self.check_output(
            lines(rows), lines(sorted(set(rows), reverse=True)), "-r", "-u"
        )

    def test_prefixes(self):
        rows = [b"z" * 2048 + str(i).encode() for i in range(200)]
        rows += [b"z" * 2048] * 80
        self.check_output(lines(rows), lines(sorted(rows)))
        rows = [b"a" * i for i in range(180, 0, -1)]
        self.check_output(lines(rows), lines(sorted(rows)))

    def test_numeric(self):
        ordered = [
            b"-9999999999999999999999",
            b"-2000000000",
            b"-10",
            b" -2",
            b"-.3",
            b"-.02",
            b"",
            b"+7",
            b"-0",
            b"abc",
            b".001",
            b".1",
            b"\t2",
            b"02",
            b"2.00",
            b"2xyz",
            b"2.00000000000000001",
            b"10",
            b"1000000000",
            b"3000000000",
            b"999999999999999999999",
        ]
        self.check_output(lines(reversed(ordered)), lines(ordered), "-n")
        self.check_output(lines(ordered), lines(reversed(ordered)), "-nr")

    def test_numeric_unique_keeps_first(self):
        data = b"2.0\n-0.00\n02\n-.5\ntext\n-0.50\n2\n" * 100
        self.check_output(data, b"-.5\n-0.00\n2.0\n", "-nu")
        self.check_output(data, b"2.0\n-0.00\n-.5\n", "-nru")

    def test_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "-numbers"
            path.write_bytes(b"10\n-1\n2")
            self.check_output(b"", b"-1\n2\n10\n", "-n", "--", path.name, cwd=tmp)
            self.check_output(b"", b"-1\n10\n2\n", path)

    def test_errors(self):
        with tempfile.TemporaryDirectory() as tmp:
            for args in [("-x",), ("--parallel=2",), ("-", "-"), ("missing",), (tmp,)]:
                with self.subTest(args=args):
                    proc = invoke(*args, cwd=tmp)
                    self.assertEqual(proc.returncode, 2)
                    self.assertTrue(proc.stderr)
                    self.assertEqual(proc.stdout, b"")

    def test_help(self):
        proc = invoke("--help")
        self.assertEqual(proc.returncode, 0)
        self.assertIn(b"Usage: lsort", proc.stdout)


if __name__ == "__main__":
    unittest.main()
