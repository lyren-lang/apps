import os
import subprocess
import tempfile
import unittest
from pathlib import Path

LSED = Path(os.environ.get("LYREN_APPS_BIN", ".work/bin")).resolve() / "lsed"


class SedTests(unittest.TestCase):
    def check_output(self, args, data, expected):
        result = subprocess.run(
            [LSED, *args], input=data, capture_output=True, check=False
        )
        self.assertEqual((result.returncode, result.stderr), (0, b""))
        self.assertEqual(result.stdout, expected)

    def test_help(self):
        result = subprocess.run(
            [LSED, "--help"], input=b"", capture_output=True, check=False
        )
        self.assertEqual((result.returncode, result.stderr), (0, b""))
        self.assertIn(b"Usage: lsed", result.stdout)

    def test_substitution(self):
        self.check_output(["s#cat#dog#"], b"cat cat\ncat", b"dog cat\ndog")
        self.check_output(["s/aa//g", "-"], b"aaaaa\n\naa", b"a\n\n")
        self.check_output([r"s/x/\&&\\/g"], b"xx", b"&x\\&x\\")
        self.check_output(["s/猫/犬/g"], "猫猫".encode(), "犬犬".encode())

    def test_addresses(self):
        data = b"a\nbe\nbee\nend"
        self.check_output(["-n", "/be/p"], data, b"be\nbee\n")
        self.check_output(["/be/d"], data, b"a\nend")
        self.check_output(["-n", "2,3p"], data, b"be\nbee\n")
        self.check_output(["-n", "3,2p"], data, b"bee\n")
        self.check_output(["/be/s/e/E/"], data, b"a\nbE\nbEe\nend")
        self.check_output(["-n", "5p"], data, b"")

    def test_edited_pattern_space(self):
        args = [
            "-n",
            "-e",
            "s/a/b/g",
            "-e",
            "/bb/d",
            "-e",
            "p",
            "-e",
            "s/b/c/",
            "-e",
            "p",
        ]
        self.check_output(args, b"ab\na\na", b"b\nc\nb\nc")
        self.check_output(["p"], b"last", b"last\nlast")
        self.check_output(["p"], b"", b"")

    def test_extended_class_and_order(self):
        args = ["-E", "-e", r"s/id-([0-9]+)/X\1/g", "-e", "1,2s/z/Z/", "-e", "/skip/d"]
        data = b"z id-id-00 id-2\nz skip\nz id-9"
        self.check_output(args, data, b"Z id-X00 X2\nz X9")
        self.check_output(
            ["-e", r"s#([a-f]+)#<\1:&>#g", "-E"], b"ab0fg", b"<ab:ab>0<f:f>g"
        )
        self.check_output(["-nE", "-e", "s/x([0-9]+)/&!/", "-e", "p"], b"x3", b"x3!")

    def test_file_boundary_and_raw_bytes(self):
        prefix = b"\xff\x00" + b"x" * 65532
        with tempfile.TemporaryDirectory() as root:
            path = Path(root) / "input file"
            path.write_bytes(prefix + b"mark\r\n\nmark")
            self.check_output(["s/mark/Y/g", path], b"ignored", prefix + b"Y\r\n\nY")
            self.check_output(["-n", "3p", path], b"", b"mark")
            self.check_output(["-n", "2p", path], b"", b"\n")
        self.check_output(["-n", "65537p"], b"\n" * 65536 + b"last", b"last")

    def test_invalid_input(self):
        cases = [
            ([], "no script specified"),
            (["-e"], "option requires an argument -- 'e'"),
            (["-Q"], "invalid option -- 'Q'"),
            (["s/a/b"], "unterminated `s' command"),
            (["s/a/b/q"], "unknown option to `s'"),
            ([r"s/x/\1/"], "invalid reference on `s' command's RHS"),
            (["0p"], "invalid usage of line address 0"),
            (["/oops"], "unterminated address regex"),
            (["-e", "p", "-e", "X"], "unknown command: `X'"),
            (["-E", "s/.*//"], "unsupported or empty pattern"),
            (["p", "one", "two"], "only one input file is supported"),
        ]
        with tempfile.TemporaryDirectory() as root:
            missing = Path(root) / "absent"
            cases.append(
                (["p", missing], f"can't read {missing}: No such file or directory")
            )
            for args, message in cases:
                with self.subTest(args=args):
                    result = subprocess.run(
                        [LSED, *args], input=b"data", capture_output=True, check=False
                    )
                    self.assertEqual((result.returncode, result.stdout), (2, b""))
                    self.assertEqual(result.stderr, f"lsed: {message}\n".encode())


if __name__ == "__main__":
    unittest.main()
