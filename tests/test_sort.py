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

    def test_decimal_prefix_order(self):
        self.check_output(b"0\n", b"0\n")
        self.check_output(b"1\n0\n-1\n0", b"-1\n0\n0\n1\n")
        for start in (-999999999, -10005, -121, 0, 95, 999999720):
            rows = [str(start + i).encode() for i in range(0, 270, 3)] * 32
            self.check_output(lines(rows), lines(sorted(rows)))
            self.check_output(
                lines(rows), lines(sorted(set(rows), reverse=True)), "-ru"
            )

    def test_two_byte_partitions(self):
        prefix = b"\x00\xff" * 9
        rows = [
            prefix + bytes((0x80 + a, 0xF0 + b)) + tail
            for a in range(16)
            for b in range(16)
            for tail in (b"z", b"", b"z", b"\x00")
        ]
        random.Random(419).shuffle(rows)
        for extra in ([], [b""], [b"\x81"], [b"\x90\xff"], [b"\x8a\xef"]):
            group = rows + [prefix + value for value in extra]
            self.check_output(lines(group), lines(sorted(group)))
            self.check_output(
                lines(group), lines(sorted(set(group), reverse=True)), "-ru"
            )

    def test_first_difference_in_a_block(self):
        for offset in range(8):
            prefix = b"p" * (17 + offset)
            rows = [prefix + bytes([v, 0, 128, 255]) * 4 for v in (255, 128, 1, 0)]
            self.check_output(lines(rows * 20), lines(sorted(rows * 20)))
            self.check_output(lines(rows), lines(sorted(rows)))

    def test_prefixes(self):
        rows = [b"z" * 2048 + str(i).encode() for i in range(200)]
        rows += [b"z" * 2048] * 80
        self.check_output(lines(rows), lines(sorted(rows)))
        rows = [b"a" * i for i in range(180, 0, -1)]
        self.check_output(lines(rows), lines(sorted(rows)))

    def test_sparse_groups_after_a_common_prefix(self):
        for width in (0, 3, 4, 63, 64, 129):
            with self.subTest(width=width):
                prefix = b"p" * width
                rows = [prefix + b"\xffz", prefix + b"\xffa", prefix] * 24
                rows.extend([prefix + b"\x00", prefix + b"\x00\xff"] * 24)
                rows.extend([prefix + b"\x01"] * 24)
                self.check_output(lines(rows), lines(sorted(rows)))
                self.check_output(
                    lines(rows), lines(sorted(set(rows), reverse=True)), "-ru"
                )

    def test_mixed_partition_depths(self):
        rows = [b"", b"z", b"z\0", b"z\xff"]
        for depth in (1, 2, 3, 4, 7, 64, 129):
            prefix = bytes([depth]) * depth
            rows.extend([prefix] * 60)
            rows.extend(prefix + bytes([i]) for i in range(255) if i != 10)
        random.Random(419).shuffle(rows)
        data = lines(rows) + b"last"
        rows.append(b"last")
        self.check_output(data, lines(sorted(rows)))
        self.check_output(data, lines(sorted(set(rows), reverse=True)), "-ru")

    def test_nested_partitions_replace_stored_digits(self):
        rows = [
            bytes((a, b, c)) + tail
            for a in (0, 65, 255)
            for b in range(96, 112)
            for c in (0, 11, 128, 255)
            for tail in (b"", b"q", b"q") * 20
        ]
        rows += [bytes((65, b)) for b in range(96, 112)] + [b"", b"A"] * 30
        random.Random(9157).shuffle(rows)
        data = lines(rows)
        self.check_output(data, lines(sorted(rows)))
        self.check_output(data, lines(sorted(rows, reverse=True)), "-r")
        self.check_output(data, lines(sorted(set(rows))), "-u")
        self.check_output(data, lines(sorted(set(rows), reverse=True)), "-ru")

    def test_word_boundaries(self):
        for n in range(12):
            prefix = b"\x8a" * n
            rows = [prefix + tail for tail in (b"\xff", b"\x00", b"", b"\x0b", b"\r")]
            self.check_output(lines(rows).rstrip(b"\n"), lines(sorted(rows)))

    def test_line_feed_borrow_and_radix_groups(self):
        rng = random.Random(4081)
        rows = []
        for i, size in enumerate((15, 16, 23, 24, 25, 47, 48, 49)):
            prefix = b"\x0b" + bytes([65 + i]) + b"\x8a" * i
            group = [prefix + bytes([j % 9, 255 - j]) for j in range(size)]
            rng.shuffle(group)
            rows.extend(group)
        data = lines(rows)
        self.check_output(data, lines(sorted(rows)))
        self.check_output(data, lines(sorted(rows, reverse=True)), "-r")

    def test_signed_count_table_boundaries(self):
        for edge in (31, 32):
            with self.subTest(edge=edge):
                values = [0, -32, edge, -1, 1, -32, edge, 0]
                records = [str(n).encode() for n in values]
                data = lines(records)
                self.check_output(data, lines(sorted(set(records))), "-u")
                self.check_output(data, lines(sorted(records, reverse=True)), "-r")
                self.check_output(
                    data, lines(str(n).encode() for n in sorted(values)), "-n"
                )

    def test_dense_integers(self):
        rng = random.Random(17)
        for offset in (-999999999, -11, 0, 999999976):
            numbers = [offset + rng.randrange(24) for _ in range(2049)]
            data = b"\n".join(str(n).encode() for n in numbers)
            for flags in ("-n", "-nr", "-nu", "-nru"):
                expected = sorted(
                    set(numbers) if "u" in flags else numbers, reverse="r" in flags
                )
                self.check_output(data, lines(str(n).encode() for n in expected), flags)

    def test_lexical_order_of_repeated_numbers(self):
        rows = [b"10", b"1", b"2", b"0", b"-9", b"-1", b"-11", b"11"] * 600
        data = lines(rows)
        self.check_output(data, lines(sorted(rows)), "-")
        self.check_output(data, lines(sorted(rows, reverse=True)), "-r")
        self.check_output(data, lines(sorted(set(rows))), "-u")
        self.check_output(data, lines(sorted(set(rows), reverse=True)), "-ru")
        mixed = rows + [b"01", b"-0", b"1.0", b"1 "]
        self.check_output(lines(mixed), lines(sorted(set(mixed))), "-u")

    def test_signed_range_and_repeated_output(self):
        for high in (62, 63, 64):
            values = [high, -1, 0, high, -1, 1]
            data = lines(str(n).encode() for n in values)
            self.check_output(
                data, lines(str(n).encode() for n in sorted(values)), "-n"
            )
            self.check_output(data, f"{high}\n1\n0\n-1\n".encode(), "-nru")
        repeated = b"-1\n" * 70000
        self.check_output(repeated, repeated, "-n")
        self.check_output(repeated, b"-1\n", "-nu")

    def test_first_non_integer_after_plain_records(self):
        prefix = [b"2", b"0", b"-1"] * 300
        for value in (b"", b"-", b"-0", b"+1", b"00", b".0", b" ", b"0suffix"):
            rows = prefix + [value, b"-2", b"2.50"]
            expected = [b"-2"] + [b"-1"] * 300 + sorted([b"0"] * 300 + [value])
            self.check_output(
                lines(rows), lines(expected + [b"2"] * 300 + [b"2.50"]), "-n"
            )
            self.check_output(lines(rows), b"2.50\n2\n0\n-1\n-2\n", "-nru")
        for value in (b" 2", b"02", b"2 ", b"2.00", b"2z"):
            self.check_output(lines(prefix + [value]), b"-1\n0\n2\n", "-nu")
        extra = [b"1000000000", b"1000000001", b"12345678901234567890"]
        ordered = [b"-1"] * 300 + [b"0"] * 300 + [b"2"] * 300 + extra
        self.check_output(lines(prefix + extra[::-1]), lines(ordered), "-n")

    def test_numeric_prefix_stops_at_the_first_non_digit(self):
        rows = []
        for width in range(4):
            prefix = b"123"[:width]
            for byte in range(256):
                if byte == 10 or 48 <= byte <= 57:
                    continue
                row = prefix + bytes([byte]) + b"x97"
                rows.append((int(prefix or b"0"), row))
        rows.extend((n, str(n).encode()) for n in (1, 11, 111, 1111, 1234, 91234))
        expected = lines(row for _, row in sorted(rows))
        self.check_output(lines(row for _, row in reversed(rows)), expected, "-n")

    def test_four_digit_prefix_and_saturated_ties(self):
        values = [
            0,
            9,
            99,
            999,
            1000,
            1001,
            1234,
            9999,
            10000,
            999999999,
            10**9,
            10**18,
        ]
        values += [-n for n in values if n]
        for tail in (b"7", b"-12", b"999", b"-1234", b"10001"):
            rows = [str(n).encode() for n in values] + [tail]
            data = b"\n".join(rows)
            with self.subTest(tail=tail):
                self.check_output(data, lines(sorted(rows, key=int)), "-n")
                self.check_output(data, lines(sorted(rows, reverse=True)), "-r")

    def test_numeric_partition_ties(self):
        first = [b"-99999999999", b"-.01", b"-0", b"2", b"99999999999"]
        later = [b"-099999999999", b"-0.010", b"none", b"02.0", b"99999999999.0"]
        data = lines((first + later) * 100) + b"2.0001"
        self.check_output(data, lines(first[:4] + [b"2.0001", first[4]]), "-nu")
        self.check_output(
            data, lines([first[4], b"2.0001", *reversed(first[:4])]), "-nru"
        )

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
            for args in [
                ("-x",),
                ("-nrux",),
                ("--parallel=2",),
                ("-", "-"),
                ("missing",),
                (tmp,),
            ]:
                with self.subTest(args=args):
                    proc = invoke(*args, cwd=tmp)
                    self.assertEqual(proc.returncode, 2)
                    self.assertTrue(proc.stderr)
                    self.assertEqual(proc.stdout, b"")

    def test_help(self):
        proc = invoke("--help")
        self.assertEqual(proc.returncode, 0)
        self.assertIn(b"Usage: lsort", proc.stdout)

    def test_eight_byte_prefix_ties_and_streaming_distinct_runs(self):
        # Exercise cached 8-byte lexical prefixes across lengths 0..10 and extreme bytes.
        rows = [
            b"",
            b"\x00",
            b"\x00" * 7,
            b"\x00" * 8,
            b"\x00" * 8 + b"\x00",
            b"\x00" * 8 + b"\x01",
            b"abcdefgh",
            b"abcdefg",
            b"abcdefgh0",
            b"abcdefgh\xff",
            b"abcdefgi",
            b"\xff" * 7,
            b"\xff" * 8,
            b"\xff" * 8 + b"\x00",
            b"\xff" * 9,
        ] * 40
        rng = random.Random(2026)
        rng.shuffle(rows)
        data = lines(rows)
        self.check_output(data, lines(sorted(rows)))
        self.check_output(data, lines(sorted(rows, reverse=True)), "-r")
        self.check_output(data, lines(sorted(set(rows))), "-u")
        self.check_output(data, lines(sorted(set(rows), reverse=True)), "-ru")

        # Exercise streaming distinct integer output in forward and reverse order.
        nums = [
            str(n).encode() for n in (-500, -100, -9, -1, 0, 1, 9, 10, 99, 100, 500)
        ] * 25
        rng.shuffle(nums)
        ndata = lines(nums)
        self.check_output(ndata, lines(sorted(set(nums))), "-u")
        self.check_output(ndata, lines(sorted(nums, reverse=True)), "-r")
        self.check_output(ndata, lines(sorted(set(nums), reverse=True)), "-ru")

        # Exercise SIMD newline scanning across 16/32B boundaries, shared >8B prefixes,
        # mixed-prefix backfill, and keyed insertion sort on small buckets.
        shared = [
            f"2026-12-10T12:{i % 60:02}:{i % 59:02}Z {'x' * (i % 40)} id={i:04}".encode()
            for i in range(120)
        ]
        rng.shuffle(shared)
        self.check_output(lines(shared), lines(sorted(shared)))
        mixed = shared[:30] + [b"0000", b"zzzz", b"a" * 33, b"b" * 16] + shared[30:60]
        self.check_output(lines(mixed), lines(sorted(mixed)))
        self.check_output(lines(mixed), lines(sorted(mixed, reverse=True)), "-r")


if __name__ == "__main__":
    unittest.main()
