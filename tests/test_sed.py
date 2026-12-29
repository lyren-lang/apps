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

    def test_complete_lines_between_partial_blocks(self):
        with tempfile.TemporaryDirectory() as root:
            path = Path(root) / "lines"
            for offset in (65534, 65535, 65536, 65537):
                with self.subTest(offset=offset):
                    first = b"x" * offset + b"abab\r\n"
                    middle = b"\n\x00\xff\nab\nzabab\n" * 5500
                    data = first + middle + b"ab"
                    path.write_bytes(data)
                    self.check_output(
                        ["s/ab/<&>/g", path], b"", data.replace(b"ab", b"<ab>")
                    )
                    self.check_output(["/ab/d", path], b"", b"\n\x00\xff\n" * 5500)
                    self.check_output(
                        ["-n", "/ab/p", path],
                        b"",
                        first + b"ab\nzabab\n" * 5500 + b"ab",
                    )

    def test_first_hit_in_each_byte_position(self):
        for offset in range(16):
            with self.subTest(offset=offset):
                first = b"x" * offset + b"a\x60ab\x00\xffab\n"
                last = "燕abc\n".encode()
                data = first + b"miss\n" + last
                self.check_output(["s/ab/Z/g"], data, data.replace(b"ab", b"Z"))
                self.check_output(["/ab/d"], data, b"miss\n")
                self.check_output(["-n", "/ab/p"], data, first + last)
                self.check_output(
                    ["s/ab/Z/"],
                    data,
                    first.replace(b"ab", b"Z", 1)
                    + b"miss\n"
                    + last.replace(b"ab", b"Z"),
                )

    def test_last_lf_before_a_match(self):
        for pos in range(16):
            with self.subTest(pos=pos):
                other = b"one\ntwo\n\n"
                # LF followed by VT can mark two consecutive bytes in a word.
                line = b"\x0b" + b"\xff" * pos + b"hit hit\n"
                data = other + line + b"x\n" + b"." * 65536 + line
                self.check_output(["-n", "/hit/p"], data, line + b"." * 65536 + line)
                self.check_output(["/hit/d"], data, other + b"x\n")

    def test_repeated_prefixes_and_adjacent_hits(self):
        miss = b"a" * 64 + b"\n"
        hit = b"a" * 31 + b"bab\n"
        data = miss + hit + b"aba"
        self.check_output(["-n", "/ab/p"], data, hit + b"aba")
        self.check_output(["s/ab/Z/g"], data, miss + b"a" * 30 + b"ZZ\nZa")

    def test_literal_edits_respect_line_boundaries(self):
        data = b"a\nb\n\nabab\nab"
        self.check_output(["s/a\nb/X/g"], data, data)
        self.check_output(["/a\nb/d"], data, data)
        self.check_output(["-n", "/a\nb/p"], data, b"")
        self.check_output(["s/ab//g"], data, b"a\nb\n\n\n")
        self.check_output(["s/ab/X/"], data, b"a\nb\n\nXab\nX")
        self.check_output(["/ab/p"], data, b"a\nb\n\nabab\nabab\nab\nab")

    def test_long_literals_across_successive_blocks(self):
        prefix = "x" * 63
        hit = prefix.encode() + b"q\n"
        miss = prefix.encode() + b"\nq\n"
        data = (miss + hit) * 1100 + hit[:-1]
        self.check_output(["-n", f"/{prefix}q/p"], data, hit * 1100 + hit[:-1])
        self.check_output([f"/{prefix}q/d"], data, miss * 1100)
        self.check_output([f"s/{prefix}\nq/Y/g"], data, data)
        self.check_output(["-e", f"s/{prefix}q/X/g", "-e", "/X/d"], data, miss * 1100)

    def test_commands_see_the_latest_line(self):
        args = [
            "-n",
            "-e",
            "p",
            "-e",
            "s/a//g",
            "-e",
            "p",
            "-e",
            "/b/d",
            "-e",
            "s/c/C/",
            "-e",
            "p",
        ]
        self.check_output(args, b"a\nabc\n\nac", b"a\n\n\nabc\nbc\n\n\n\nac\nc\nC")

    def test_replacement_bytes_and_expansion(self):
        args = ["-E", "-e", "s/a/long text/g", "-e", r"s/([0-9]+)/\&\1&\\/g"]
        self.check_output(args, b"a71\xff\na9", b"long text&7171\\\xff\nlong text&99\\")

    def test_split_line_then_multiple_edits(self):
        prefix = b"z" * 65535
        with tempfile.TemporaryDirectory() as root:
            path = Path(root) / "split"
            path.write_bytes(prefix + b"ab\nab\nab\nab")
            args = ["-e", "s/ab/x/", "-e", "2,3s/x/yz/", "-e", "/yz/p", path]
            self.check_output(args, b"", prefix + b"x\nyz\nyz\nyz\nyz\nx")

    def test_hoisted_trailing_delete_and_non_disjoint_controls(self):
        args = [
            "-E",
            "-e",
            r"s/svc-([0-9]+)/S\1/",
            "-e",
            "1,2s/INFO/OK/",
            "-e",
            "/DEBUG/d",
        ]
        data = b"INFO svc-01\nDEBUG svc-02 INFO\nINFO svc-03\nWARN svc-04"
        expected = b"OK S01\nINFO S03\nWARN S04"
        self.check_output(args, data, expected)
        # Earlier edits that can create or remove the delete literal must not hoist.
        self.check_output(
            ["-e", "s/X/DEBUG/", "-e", "/DEBUG/d"], b"X\nkeep\n", b"keep\n"
        )
        self.check_output(
            ["-e", "s/DE//", "-e", "/DEBUG/d"], b"DEBUG\nDEDEBUG\n", b"BUG\n"
        )
        self.check_output(["-e", "s/D/X/", "-e", "/DEBUG/d"], b"DEBUG\n", b"XEBUG\n")

    def test_bulk_simd_chunk_boundaries_and_plain_rhs(self):
        # Place matches across 16-, 32-, and 64-byte SIMD boundaries inside complete lines.
        lines = []
        for pad in (0, 1, 14, 15, 16, 17, 30, 31, 32, 33, 62, 63, 64, 65, 95, 96):
            lines.append(b"x" * pad + b"ERROR tail\n")
            lines.append(b"y" * pad + b"ERRxOR miss\n")
            lines.append(b"z" * pad + b"E" + b"a" * 15 + b"ERROR_END\n")
        data = b"".join(lines)
        self.check_output(["s/ERROR/FATAL/g"], data, data.replace(b"ERROR", b"FATAL"))
        self.check_output(
            [r"s/ERROR/[&\\]/g"], data, data.replace(b"ERROR", b"[ERROR\\]")
        )
        self.check_output(
            ["/ERROR/d"], data, b"".join(ln for ln in lines if b"ERROR" not in ln)
        )
        self.check_output(
            ["-n", "/ERROR/p"],
            data,
            b"".join(ln for ln in lines if b"ERROR" in ln),
        )
        # Span multiple 64 KiB read chunks and cross the 128 KiB output flush threshold.
        big = b"INFO alpha\nERROR beta\nDEBUG gamma\n" * 6000
        self.check_output(["s/ERROR/FATAL/g"], big, big.replace(b"ERROR", b"FATAL"))
        self.check_output(
            ["-n", "/ERROR/p"],
            big,
            b"ERROR beta\n" * 6000,
        )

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
