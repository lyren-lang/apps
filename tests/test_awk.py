import os
import subprocess
import tempfile
import unittest
from pathlib import Path

LAWK = Path(os.environ.get("LYREN_APPS_BIN", ".work/bin")).resolve() / "lawk"


class AwkTests(unittest.TestCase):
    def invoke(self, *args, data=b""):
        return subprocess.run(
            [LAWK, *args], input=data, capture_output=True, timeout=10, check=False
        )

    def check_output(self, expected, *args, data=b""):
        result = self.invoke(*args, data=data)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stderr, b"")
        self.assertEqual(result.stdout, expected)

    def test_help(self):
        result = self.invoke("--help")
        self.assertEqual(result.returncode, 0)
        self.assertIn(b"lawk", result.stdout)

    def test_file_sum(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "two columns"
            path.write_bytes(b"first\t4294967296\nsecond\t-7\nthird\t+19")
            self.check_output(
                b"4294967308\n",
                "-F",
                r"\t",
                r'{ bytes_2 += $2; } END {printf "%.0f\n", bytes_2}',
                path,
            )

    def test_filter_count(self):
        self.check_output(
            b"2\n",
            "-F,",
            "NR>1 && $2==403 && $3<=9 {hits++} END{print hits}",
            data=b"header,403,0\na,403,9\nb,403,10\nc,200,1\nd,403,-5\n",
        )

    def test_fields(self):
        self.check_output(
            b"002\n\n\n", "-F:", "{print $2}", "-", data=b"a:002:z\nb::z\nno colon"
        )
        self.check_output(b"b\n\n", "{ print $2 }", data=b"  a \t b  \n\n")
        self.check_output(b"a\tb\n", "{print}", data=b"a\tb")
        self.check_output(b"last\n", "END {print $0}", data=b"first\nlast\n")

    def test_numeric_predicates(self):
        data = b"-3 2\n1 1\n5 -2\n"
        self.check_output(b"1\n", "$1<$2 {print NR}", data=data)
        self.check_output(b"5\n", "$1>=0 && $2!=1 {print $1}", data=data)
        self.check_output(b"6", r'{NRsum+=NR}; END{printf "%d",NRsum}', data=data)
        self.check_output(b"8\n", "{sum+=4} END{print sum}", data=b"x\ny")

    def test_short_circuit(self):
        self.check_output(
            b"1\n", "NR>1 && $1==1 {print $1}", data=b"999999999999999999999999999\n1"
        )

    def test_counted_equality_fast_path_and_multi_block_rows(self):
        # Cover NR>k / NR>=k / k<NR with column==literal and literal==column across >64B lines.
        rows = [b"header,a,b,c,99999999999999999999999999999"]
        expected = 0
        for k in range(1, 70):
            val = 500 if k % 3 == 0 else 200
            if val == 500:
                expected += 1
            rows.append(
                f"{'x' * k},{'y' * (k % 7)},{'z' * (k % 11)},{'w' * (k % 13)},{val},tail{'t' * k}".encode()
            )
        data = b"\n".join(rows) + b"\n"
        self.check_output(
            f"{expected}\n".encode(),
            "-F,",
            "NR>1 && $5==500 {n++} END{print n}",
            data=data,
        )
        self.check_output(
            f"{expected}\n".encode(),
            "-F,",
            "NR>=2 && 500==$5 {n++} END{print n}",
            data=data,
        )
        self.check_output(
            f"{expected}\n".encode(),
            "-F,",
            "1<NR && $5==500 {n++} END{print n}",
            data=data,
        )
        self.check_output(
            f"{len(rows)}\n".encode(),
            "-F,",
            "NR>1 && $5==500 {n++} END{print NR}",
            data=data,
        )
        self.check_output(
            b"\n",
            "-F,",
            "NR>1 && $5==500 {n++} END{print n}",
            data=b"header,a,b,c,500\n",
        )
        self.check_output(
            b"0\n",
            "-F,",
            r'NR>1 && $5==500 {n++} END{printf "%d\n", n}',
            data=b"header,a,b,c,500\n",
        )
        self.check_output(
            b"1\n",
            "-F,",
            "NR>1 && $5==0 {n++} END{print n}",
            data=b"h,1,2,3,0\na,b,c,d,\n",
        )
        # Overflow after skipped header must still fail with exit 2.
        res = self.invoke(
            "-F,",
            "NR>1 && $5==500 {n++} END{print n}",
            data=b"h,1,2,3,9999999999999999999999999\na,b,c,d,9223372036854775808\n",
        )
        self.assertEqual(res.returncode, 2)
        self.assertEqual(res.stdout, b"")
        self.assertEqual(res.stderr, b"lawk: integer out of range\n")

    def test_empty(self):
        self.check_output(b"0\n", "END{print NR}")
        self.check_output(b"\n", "$1>0 {n++} END{print n}", data=b"-2\n")
        self.check_output(b"0\n", r'{x+=$1} END{printf "%.0f\n",x}')

    def test_literal_boundaries(self):
        data = b"|a||d|\nshort\n||c|\x00z\n|b|x|last"
        self.check_output(b"d\n\n\x00z\nlast\n", "-F|", "{print $4}", data=data)
        self.check_output(b"last\n", "-F|", "END {print $4}", data=data)
        self.check_output(b"\n" * 4, "-F|", "{print $4294967295}", data=data)
        self.check_output(b"12\n", "-F3", "{n+=$1} END {print n}", data=b"1234")
        self.check_output(b"7\n", "-F-", "{n+=$2} END {print n}", data=b"a-7-9")
        self.check_output(b"\n", "-F\t", "{print $2}", data=b"a\t\t9")

    def test_column_sum_with_short_rows_and_end(self):
        data = b"a|12x|3\nshort\nc||9\nd|-1|2\ne|+2\nf| 3\nlast|4|77"
        self.check_output(b"20\n", "-F|", "{s+=$2} END{print s}", data=data)
        self.check_output(b"7\n", "-F|", "{s+=$2} END{print NR}", data=data)
        self.check_output(b"77\n", "-F|", "{s+=$2} END{print $3}", data=data)
        self.check_output(b"0\n", "-F|", "{s+=$4294967295} END{print s}", data=data)
        self.check_output(b"\n", "-F|", "{s+=$2} END{print s}")
        self.check_output(b"0\n", "-F|", "{s+=$2} END{print s}", data=b"a|\n")
        for suffix in (b"9223372036854775808", b"9223372036854775807\nb|1"):
            result = self.invoke("-F|", "{s+=$2} END{print s}", data=b"a|" + suffix)
            self.assertEqual(result.returncode, 2)
            self.assertEqual(result.stdout, b"")

    def test_column_sum_four_byte_prefix(self):
        fields = [b"0000", b"1234", b"98765x", b" -4321", b"+6789", b"00001234"]
        expected = 1234 + 98765 - 4321 + 6789 + 1234
        for stop in (b"/", b":", b"\x00", b"\x80", b"\xff", b"|"):
            for width in range(5):
                fields.append(b"9" * width + stop + b"1234")
                expected += 10**width - 1
        data = b"".join(b"x||y||" + field + b"\n" for field in fields)
        self.check_output(
            f"{expected}\n".encode(), "-F|", "{s+=$5} END{print s}", data=data
        )

    def test_file_sum_across_reads(self):
        program = "{s+=$2} END{print s}"
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "split"
            for cut in range(5):
                with self.subTest(cut=cut):
                    pad = b"x" * (65536 - len(b"a|7\n|") - cut)
                    path.write_bytes(b"a|7\n" + pad + b"|12345\nb|-19\nc|6789")
                    self.check_output(b"19122\n", "-F|", program, path)
            path.write_bytes(b"x|9223372036854775807\n" + b"x" * 65536 + b"|1\ny|-1")
            result = self.invoke("-F|", program, path)
            self.assertEqual(result.returncode, 2)
            self.assertEqual(result.stdout, b"")
            self.assertEqual(result.stderr, b"lawk: integer out of range\n")

    def test_column_sum_partial_boundaries(self):
        # Ten copies fall 15 short of the largest 32-bit partial sum.
        small = [429496728] * 9
        for values in (
            small + [429496728, 15, 1],
            small + [15, 429496728],
            small + [16, 429496728],
            small * 3,
            [429496728, 429496729, 429496730, 4294967295, 4294967296, 1],
            small + [-7, 0, 5] + small + [-4000000000, 3],
        ):
            data = "".join(f"x|{value}|y\n" for value in values).encode()
            with self.subTest(values=values):
                self.check_output(
                    f"{sum(values)}\n".encode(),
                    "-F|",
                    "{s+=$2} END{print s}",
                    data=data,
                )

    def test_column_sum_overflow_from_the_partial_sum(self):
        limit = 9223372036854775807
        fits = f"a|{limit - 10}\nb|4\nc|6\n".encode()
        self.check_output(
            f"{limit}\n".encode(), "-F|", "{s+=$2} END{print s}", data=fits
        )
        self.check_output(
            f"{limit - 1}\n".encode(),
            "-F|",
            "{s+=$2} END{print s}",
            data=fits + b"d|-1",
        )
        # A later negative value must not hide an earlier overflow.
        for tail in (b"d|1", b"d|1\ne|-9", b"d|1\ne|\nf|-9\n"):
            for program in ("{s+=$2} END{print s}", "{s+=$2} END{print NR}"):
                with self.subTest(tail=tail, program=program):
                    result = self.invoke("-F|", program, data=fits + tail)
                    self.assertEqual(result.returncode, 2)
                    self.assertEqual(result.stdout, b"")
                    self.assertEqual(result.stderr, b"lawk: integer out of range\n")

    def test_literal_fields_respect_line_feeds_and_the_last_byte(self):
        rows = [b"x" * n + b"|" + b"y" * (n % 5) + b"|7" for n in range(40)]
        self.check_output(b"7\n" * 40, "-F|", "{print $3}", data=b"\n".join(rows))
        for tail in (b"", b"\n", b"\nx", b"\n|", b"\nx|"):
            with self.subTest(tail=tail):
                self.check_output(
                    b"280\n",
                    "-F|",
                    "{s+=$3} END{print s}",
                    data=b"\n".join(rows) + tail,
                )
        self.check_output(
            b"0\n", "-F", "\n", "{s+=$2} END{print s}", data=b"5\n8\n13\n21\n"
        )

    def test_column_starts_and_line_feeds_at_each_byte_of_a_block(self):
        # A later row can have a column that is missing in the first row.
        records = []
        for offset in range(65):
            pad = b"\xff" * offset
            records.extend((pad, pad + b"|7|90", pad + b"||5", pad + b"|-3|6"))
        records.extend((b"|" * 32 + b"999", b"end|+5|19"))
        data = b"\n".join(records)
        for end, expected in (("s", 65 * 4 + 5), ("NR", len(records)), ("$3", 19)):
            with self.subTest(end=end):
                self.check_output(
                    f"{expected}\n".encode(),
                    "-F|",
                    "{s+=$2} END{print " + end + "}",
                    data=data,
                )
        self.check_output(b"999\n", "-F|", "{s+=$33} END{print s}", data=data)
        self.check_output(b"0\n", "-F|", "{s+=$4294967295} END{print s}", data=data)

    def test_column_masks_distinguish_adjacent_bytes(self):
        # The byte after a separator may differ from it only in bit zero.
        rows = [b"x" * n + b"|}|8\n\v|9|4\n" for n in range(34)]
        self.check_output(b"408\n", "-F|", "{s+=$3} END{print s}", data=b"".join(rows))
        for end in (b"\n", b""):
            with self.subTest(end=end):
                self.check_output(
                    b"0\n",
                    "-F",
                    "\n",
                    "{s+=$2} END{print s}",
                    data=b"13\n" * 32 + b"89" + end,
                )

    def test_decimal_width_and_non_digits(self):
        for value in (
            b"4294967289",
            b"4294967290",
            b"4294967295",
            b"4294967296",
            b"9223372036854775807",
        ):
            with self.subTest(value=value):
                self.check_output(
                    value + b"\n",
                    "-F|",
                    "{s+=$2} END{print s}",
                    data=b"a|" + b"0" * 30 + value + b"\xff8|1",
                )
        for byte in (0, 47, 58, 63, 128, 255):
            for width in range(10):
                with self.subTest(byte=byte, width=width):
                    prefix = b"7" * width
                    self.check_output(
                        (prefix or b"0") + b"\n",
                        "-F|",
                        "{s+=$2} END{print s}",
                        data=b"x|" + prefix + bytes([byte]) + b"8888|0\n",
                    )

    def test_decimal_overflow_after_leading_zeroes(self):
        for value in (b"9223372036854775808", b"18446744073709551616"):
            result = self.invoke(
                "-F|", "{s+=$2} END{print s}", data=b"x|000" + value + b"\xff"
            )
            self.assertEqual(result.returncode, 2)
            self.assertEqual(result.stdout, b"")
            self.assertEqual(result.stderr, b"lawk: integer out of range\n")

    def test_integer_prefixes(self):
        self.check_output(
            b"-7\n0\n0\n42\n",
            "-F,",
            r'{printf "%d\n",$2}',
            data=b"a, \t-007x,9\nb,+,3\nc,--1\nd,\r+42.9",
        )
        self.check_output(
            b"-9223372036854775808\n",
            "{n+=$1} END {print n}",
            data=b"-009223372036854775807x\n-1",
        )

    def test_range_errors(self):
        for data in [
            b"9223372036854775808",
            b"-9223372036854775808",
            b"9223372036854775810",
            b"-9223372036854775807\n-2",
            b"9223372036854775807\n1",
        ]:
            with self.subTest(data=data):
                result = self.invoke("{n+=$1} END {print n}", data=data)
                self.assertEqual(result.returncode, 2)
                self.assertEqual(result.stdout, b"")
                self.assertEqual(result.stderr, b"lawk: integer out of range\n")

    def test_invalid(self):
        for args in [
            (),
            ("-F",),
            ("-F", "", "{print}"),
            ("-F::", "{print}"),
            ("--bogus",),
            ("",),
            ("{print $}",),
            ("{print print}",),
            ("{n++} END{print other}",),
            ("{1++}",),
            ("NR>1 && {print}",),
            ("{n++} END{print n} trailing",),
            ('{printf "%s",$1}',),
            ("{print}", "-", "-"),
            ("{print}", "missing-directory/no-file"),
            ("{print $4294967296}",),
            ("{sum+=$1} END{print sum}",),
        ]:
            with self.subTest(args=args):
                result = self.invoke(*args, data=b"9223372036854775807\n1")
                self.assertEqual(result.returncode, 2, result)
                self.assertEqual(result.stdout, b"")
                self.assertIn(b"lawk:", result.stderr)


if __name__ == "__main__":
    unittest.main()
