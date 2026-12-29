import os
import subprocess
import tempfile
import unittest
from pathlib import Path

LWC = Path(os.environ.get("LYREN_APPS_BIN", ".work/bin")).resolve() / "lwc"


class Counts(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)

    def run_wc(self, *args, data=b"", status=0):
        p = subprocess.run(
            [LWC, *args],
            input=data,
            cwd=self.root,
            capture_output=True,
            timeout=10,
            check=False,
        )
        self.assertEqual(p.returncode, status, p.stderr)
        self.assertEqual(bool(p.stderr), status != 0)
        return p.stdout

    def test_stdin(self):
        self.assertEqual(self.run_wc(data=b"a b\n"), b"      1       2       4\n")
        self.assertEqual(self.run_wc("-l", "-", data=b"line\nlast"), b"1 -\n")
        self.assertEqual(self.run_wc("--bytes"), b"0\n")

    def test_c_locale(self):
        text = b"ab c\tq\nXX\r\x00X\xff"
        self.assertEqual(
            self.run_wc("-clwmL", data=text),
            b"      1       5      13      13       9\n",
        )
        self.assertEqual(self.run_wc("--chars", data="été".encode()), b"5\n")
        self.assertEqual(self.run_wc("--words", data=b"a\fb\vc\rd\te\nf g"), b"7\n")
        self.assertEqual(
            self.run_wc("--max-line-length", data=b"x\tx\rzzzzzz\fzz"), b"9\n"
        )

    def test_word_and_column_cross_a_read_boundary(self):
        for n in (65535, 65536, 65537, 131073):
            data = b"x" * n + b"y z\n"
            with self.subTest(size=n):
                out = self.run_wc("-wlL", data=data)
                self.assertEqual(out, f"{1:7} {2:7} {n + 3:7}\n".encode())

    def test_counts_in_every_byte_position(self):
        for n in range(8):
            data = b"\xff" * n + (bytes(range(256)) + b"\n\n\v\x8a\x00\n") * 269
            with self.subTest(start=n):
                self.assertEqual(
                    self.run_wc("-l", data=data), f"{data.count(10)}\n".encode()
                )

                self.assertEqual(
                    self.run_wc("-w", data=data), f"{len(data.split())}\n".encode()
                )

    def test_word_masks_around_c_locale_whitespace(self):
        # Isolate each byte both between spaces and inside a word. Non-ASCII
        # bytes whose low seven bits spell whitespace must stay in the word.
        for value in (8, 9, 10, 11, 12, 13, 14, 31, 32, 33):
            for byte in (value, value | 128):
                x = bytes([byte])
                for sample in (b" " + x + b" ", b" a" + x + b"b "):
                    data = sample * (65536 // len(sample) + 1)
                    with self.subTest(sample=sample):
                        self.assertEqual(
                            self.run_wc("-w", data=data),
                            f"{len(data.split())}\n".encode(),
                        )

    def test_alternating_words_and_high_bytes(self):
        for size in (7, 8, 9, 65535, 65536, 65537):
            data = (b"x y\tz\x0b\x89\r\x8a\x0c\xa0\n" * 6000)[:size]
            with self.subTest(size=size):
                self.assertEqual(
                    self.run_wc("-w", data=data), f"{len(data.split())}\n".encode()
                )

    def test_packed_groups_and_short_tails(self):
        for n in range(65):
            data = (b"\n" * 32 + 2 * b"\x00\xff\x89\x8a\x8b\x8c\x8d\xa0a b\tc\rd\n")[:n]
            with self.subTest(size=n):
                self.assertEqual(
                    self.run_wc(data=data),
                    f"{data.count(10):7} {len(data.split()):7} {n:7}\n".encode(),
                )

    def test_line_masks_across_ascii_and_binary_blocks(self):
        ascii_block = b"\n\x0b\x7f\x00" * 8
        for lane in range(32):
            binary = bytearray(ascii_block)
            binary[lane] = 0x8A
            data = ascii_block * 2047 + binary + ascii_block + b"\n"
            with self.subTest(lane=lane):
                self.assertEqual(
                    self.run_wc("-l", data=data), f"{data.count(10)}\n".encode()
                )

    def test_word_transitions_across_groups_and_reads(self):
        for n in (8, 16, 24, 32, 64, 65536):
            for boundary in (b"ab", b"a ", b"\tb", b"\n\n"):
                data = b"x" * (n - 1) + boundary + b"z" * 32
                with self.subTest(offset=n, boundary=boundary):
                    self.assertEqual(
                        self.run_wc("-lw", data=data),
                        f"{data.count(10):7} {len(data.split()):7}\n".encode(),
                    )

    def test_failed_operand_between_words(self):
        (self.root / "words").write_bytes(b"x" * 16)
        self.assertEqual(
            self.run_wc("-w", "words", "missing", "words", status=1),
            b"      1 words\n      1 words\n      2 total\n",
        )

    def test_file_operands(self):
        (self.root / "first").write_bytes(b"abc\n")
        (self.root / "-").write_bytes(b"ab\ncd\n")
        self.assertEqual(self.run_wc("--lines", "--", "-"), b"2 -\n")
        self.assertEqual(
            self.run_wc("-clL", "--", "first", "-"),
            b" 1  4  3 first\n 2  6  2 -\n 3 10  3 total\n",
        )

    def test_a_fresh_buffer_for_each_operand(self):
        (self.root / "a").write_bytes(b"x\n")
        self.assertEqual(
            self.run_wc("-w", *(["a"] * 60)), b"  1 a\n" * 60 + b" 60 total\n"
        )

    def test_usage_and_io_errors(self):
        self.assertIn(b"Usage: lwc", self.run_wc("--help"))
        self.assertEqual(self.run_wc("-LZ", status=2), b"")
        self.assertEqual(self.run_wc("missing", status=1), b"")
        self.assertEqual(self.run_wc("-m", ".", status=1), b"")
