import os
import select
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

    def test_pair_scan_across_blocks(self):
        for offset in (0, 1, 7, 15, 16, 31, 32, 63):
            with self.subTest(offset=offset):
                pad = b"." * (65535 - offset)
                line = pad + b"abxxa abaaba\r\n"
                data = line + b"abxxa\naba\naba"
                self.assertEqual(self.search("-c", "aba", data=data), b"3\n")
                self.assertEqual(
                    self.search("aba", data=data), line[:-2] + b"\naba\naba\n"
                )
                self.search("-c", "aba", data=line + b"aba\xff\n", status=2)

    def test_prefix_alternatives_and_overlapping_starts(self):
        miss = b"a" * 160 + b"bz :A4\n"
        hit = b"aaabx :A4 :B3\n"
        wide = "燕aaby :B9\n".encode()
        data = miss + hit + wide + b"aabx :C2\n" + hit[:-1]
        for pattern in ("aab(x|y).*:[AB][0-9]", "aa+b(x|y).*:[AB][0-9]"):
            with self.subTest(pattern=pattern):
                self.assertEqual(self.search(pattern, data=data), hit + wide + hit)
                self.assertEqual(self.search("-c", pattern, data=data), b"3\n")
                self.assertEqual(self.search(pattern, data=miss, status=1), b"")
                self.search(pattern, data=miss + b"\xff\n", status=2)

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

    def test_literal_metacharacters_and_carriage_returns(self):
        pattern = r"$()*+.?[\]^{|}"
        line = pattern.encode() + b"!\n"
        self.assertEqual(self.search("-F", pattern, data=b"x\n" + line), line)
        self.assertEqual(
            self.search("-c", "-F", "x\r", data=b"x\r\nx\ry\nx\r\r\n"), b"2\n"
        )
        for data in (b"hit\xff\n", b"hit\n\xff\n", b"\xc2hit\n", b"hit\nx\xff"):
            self.assertEqual(self.search("-c", "hit", data=data, status=2), b"")

    def test_compulsory_pair_across_words(self):
        for gap in (0, 1, 6, 7, 8):
            pattern = "p.*:" + "[a-z]" * gap + "[89]"
            for pos in range(16):
                with self.subTest(gap=gap, pos=pos):
                    head = b"." * pos + b"p:" + b"x" * gap
                    found = head + b"8" + b"." * 23 + b"\n"
                    miss = head + b"7" + b"." * 23 + b"\n"
                    self.assertEqual(self.search(pattern, data=found), found)
                    self.assertEqual(self.search(pattern, data=miss + found), found)
                    bad = b":" + b"." * pos + b"\xff" + b"." * 32 + b"\n"
                    self.assertEqual(self.search(pattern, data=bad, status=2), b"")
                    self.assertEqual(
                        self.search(pattern, data=found + bad, status=2), found
                    )

    def test_non_ascii_targets_and_second_byte_aliases(self):
        for pos in range(16):
            with self.subTest(pos=pos):
                prefix = b"." * pos + b"p:"
                miss = prefix + "¢".encode() + b"." * 24 + b"\n"
                hit = prefix + b"B" + b"." * 24 + b"\n"
                wide = prefix + "燕8".encode() + b"." * 24 + b"\n"
                data = miss + hit + wide
                # The first byte of ¢ has the same low seven bits as B.
                self.assertEqual(self.search("p.*:[BC]", data=data), hit)
                self.assertEqual(self.search("p.*燕[89]", data=data), wide)
                self.assertEqual(self.search("-c", "燕", data=data), b"1\n")
                bad = prefix + b"\xc2" + b"." * 24 + b"\n"
                self.assertEqual(self.search("p.*:[BC]", data=hit + bad, status=2), hit)
                self.assertEqual(self.search("燕", data=wide + bad, status=2), wide)

    def test_short_second_window(self):
        pattern = "p.*:" + "[a-z]" * 7 + "[89]"
        for width in (15, 16, 17, 22, 23, 24, 25, 31, 32, 33, 39, 40, 41):
            with self.subTest(width=width):
                line = b"p" + b"." * (width - 11) + b":abcdefg9\n"
                self.assertEqual(self.search(pattern, data=line), line)
                truncated = line[:-2] + b"\n"
                self.assertEqual(self.search(pattern, data=truncated, status=1), b"")
                bad = line[:-2] + b"\xff\n"
                self.assertEqual(self.search(pattern, data=bad, status=2), b"")

    def test_boundaries(self):
        self.assertEqual(self.search("", status=1), b"")
        self.assertEqual(self.search("^$", data=b"\r\nx\n\n"), b"\n\n")
        line = b"x" * 65535 + "燕".encode() + b"y" * 65536
        self.assertEqual(self.search("燕", data=line), line + b"\n")

    def test_required_suffix(self):
        data = "p:1:72!\np:7\np:7x\nq:72\np:72:72\r\np燕:89".encode()
        self.assertEqual(
            self.search(r"p.*:[78][0-9]", data=data),
            "p:1:72!\np:72:72\np燕:89\n".encode(),
        )
        self.assertEqual(self.search("p.*燕", data=data), "p燕:89\n".encode())
        self.search("-c", "p.*:[78][0-9]", data=b"p:72\n\xff", status=2)

    def test_suffix_classes_after_a_fixed_byte(self):
        for width in (1, 7, 8, 9, 16, 65):
            with self.subTest(width=width):
                pattern = "p.*:" + "[0-9]" * width
                good = b"p:bad:" + b"1" * width
                short = b"p:" + b"1" * (width - 1)
                wrong = short + b"a"
                data = b"\n".join([short, wrong, good, b"q:" + b"1" * width]) + b"\n"
                self.assertEqual(self.search(pattern, data=data), good + b"\n")

    def test_suffix_keeps_utf8_and_invalid_bytes(self):
        data = "p:燕\np:あ\np:2\np:\n".encode()
        self.assertEqual(self.search("p.*:[燕2]", data=data), "p:燕\np:2\n".encode())
        self.assertEqual(
            self.search("p.*:[0-9]", data=data + b"p:\xff\n", status=2), b"p:2\n"
        )

    def test_optional_and_alternative_endings(self):
        data = b"a\nabc\nx\ny\n"
        for pattern in ("a(bc)?|x", "a|x", "^(a.*|x)$", "(?i)A|X"):
            with self.subTest(pattern=pattern):
                self.assertEqual(self.search(pattern, data=data), b"a\nabc\nx\n")
        self.assertEqual(self.search("-c", "a*", data=data), b"4\n")

    def test_overlapping_literals(self):
        data = b"aaaab\naaa\naabaab\r\naab"
        self.assertEqual(self.search("-c", "aab", data=data), b"3\n")
        self.assertEqual(self.search("-c", "", data=data), b"4\n")
        self.search("-c", "-F", "aab", data=data + b"\xff", status=2)

    def test_buffered_matches(self):
        small = b"ok\n" * 25000
        long = b"ok" + b"x" * 65536
        data = small + b"skip\n" + long + b"\r\nok"
        self.assertEqual(self.search("^ok", data=data), small + long + b"\nok\n")
        self.assertEqual(self.search("-c", "^ok", data=data), b"25002\n")
        self.assertEqual(
            self.search("ok", data=small + b"ok\n\xff\n", status=2), small + b"ok\n"
        )

    def test_skip_keeps_non_ascii_and_partial_lines(self):
        with tempfile.TemporaryDirectory() as root:
            path = Path(root) / "input"
            for offset in (65534, 65535, 65536, 65537, 131071):
                with self.subTest(offset=offset):
                    line = b"a" * offset + "燕hit\r\n".encode()
                    path.write_bytes(line + b"\nno\nhit\nmiss\nhit")
                    self.assertEqual(self.search("-c", "hit", path), b"3\n")
                    self.assertEqual(self.search("-c", r".*h[it]+", path), b"3\n")
                    self.assertEqual(self.search("-F", "燕", path), line[:-2] + b"\n")
                    path.write_bytes(line + b"no\n\xff\nhit")
                    for pattern in ("hit", r"a.*hi[t]"):
                        self.assertEqual(
                            self.search(pattern, path, status=2), line[:-2] + b"\n"
                        )

    def test_skip_at_each_byte_position(self):
        for offset in range(16):
            with self.subTest(offset=offset):
                line = b"." * offset + b"a\x60a\x60az!\n"
                data = line + b"none\naz\n"
                self.assertEqual(self.search("az", data=data), line + b"az\n")
                invalid = b"x" * offset + b"\xff\n" + b"." * 16 + b"Q\n"
                self.assertEqual(self.search("-c", "Q", data=invalid, status=2), b"")

    def test_first_match_before_invalid_utf8_in_the_next_word(self):
        for line in (b"ok\n", b".ok\n"):
            with self.subTest(line=line):
                data = line.ljust(8, b".") + b"\xff\n......ok\n"
                self.assertEqual(self.search("ok", data=data, status=2), line)
                self.assertEqual(self.search("-c", "ok", data=data, status=2), b"")

    def test_repeated_prefixes_before_a_multibyte_character(self):
        miss = b"a" * 64 + "燕\n".encode()
        hit = b"a" * 31 + "bab燕\n".encode()
        data = miss + hit + b"aba"
        self.assertEqual(self.search("-F", "ab", data=data), hit + b"aba\n")
        self.assertEqual(self.search("-c", "a[b]", data=data), b"2\n")
        self.assertEqual(self.search("ab", data=b"aa\xffab\n", status=2), b"")

    def test_match_before_next_read(self):
        with subprocess.Popen(
            [GREP, "-F", "hit"],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        ) as process:
            process.stdin.write(b"hit\n")
            process.stdin.flush()
            ready, _, _ = select.select([process.stdout], [], [], 5)
            output, errors = process.communicate(timeout=10)
            self.assertTrue(ready)
            self.assertEqual((process.returncode, output, errors), (0, b"hit\n", b""))

    def test_output_before_oversized_record(self):
        with tempfile.TemporaryDirectory() as root:
            path = Path(root) / "records"
            with path.open("wb") as data:
                data.write(b"hit\n")
                data.truncate(65 * 1024 * 1024)
            self.assertEqual(self.search("-F", "hit", path, status=2), b"hit\n")

    def test_write_error(self):
        with open(os.devnull, "rb") as read_only:
            for data in (b"x\n", b"x\n" * 33000, b"x" * 65536):
                with self.subTest(length=len(data)):
                    result = subprocess.run(
                        [GREP, "x"],
                        input=data,
                        stdout=read_only,
                        stderr=subprocess.PIPE,
                        timeout=10,
                        check=False,
                    )
                    self.assertEqual(result.returncode, 2)
                    self.assertTrue(result.stderr)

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
