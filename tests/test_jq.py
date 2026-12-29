import os
import subprocess
import tempfile
import unittest
from pathlib import Path

LJQ = Path(os.environ.get("LYREN_APPS_BIN", ".work/bin")).resolve() / "ljq"


class JqTests(unittest.TestCase):
    def invoke(self, *args, data=b"", success=True):
        result = subprocess.run(
            [LJQ, *args], input=data, capture_output=True, timeout=15, check=False
        )
        if success:
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(result.stderr, b"")
        else:
            self.assertNotEqual(result.returncode, 0)
            self.assertIn(b"ljq:", result.stderr)
        return result.stdout

    def test_help_and_invalid_filters(self):
        self.assertIn(b"Usage: ljq", self.invoke("--help"))
        for args in [
            (),
            ("-r",),
            ("--unknown", "."),
            ("",),
            (".a..b",),
            ("select(.n >= )",),
            ("select(. < true)",),
            ("{x,}",),
            ("{x,x}",),
            (".[] | {x} | .x",),
            (".[bad]",),
            (". |",),
        ]:
            with self.subTest(args=args):
                self.invoke(*args, data=b"[]", success=False)

    def test_raw_lines_and_escapes(self):
        data = rb'{"n\u0061me":"A\n\t\"\\\ud83d\ude00"}' + b'\r\n\n{}\n{"name":42}'
        self.assertEqual(
            self.invoke("-r", ".name", data=data), 'A\n\t"\\😀\nnull\n42\n'.encode()
        )

    def test_long_output_and_a_late_error(self):
        data = b'{"s":"abc"}\n' * 17001
        expected = b"abc\n" * 17001
        self.assertEqual(self.invoke("-r", ".s", data=data), expected)
        self.assertEqual(
            self.invoke("-r", ".s", data=data + b"bad\n", success=False),
            expected,
        )
        self.assertEqual(
            self.invoke("-r", ".", data=b'"' + b"x" * 65536 + b'"'),
            b"x" * 65536 + b"\n",
        )
        self.assertEqual(
            self.invoke("-c", ".[] | {x}", data=b'[{"x":1},2]', success=False),
            b'{"x":1}\n',
        )

    def test_nested_array_projection(self):
        data = b'{"rows":[\n{"a":1}, {"a":2,"b":"x\\ny"}, {"a":3}]}'
        query = ".rows[] | select(.a>=2) | {b, a}"
        self.assertEqual(
            self.invoke("-c", query, data=data),
            b'{"b":"x\\ny","a":2}\n{"b":null,"a":3}\n',
        )
        self.assertEqual(
            self.invoke("--raw-output", ".rows[1].b", data=data), b"x\ny\n"
        )
        self.assertEqual(self.invoke(".rows[3].b", data=data), b"null\n")

    def test_output_failure_at_threshold_and_final_flush(self):
        for size in (1, 65536):
            with self.subTest(size=size), open(os.devnull, "rb") as read_only:
                result = subprocess.run(
                    [LJQ, "-r", "."],
                    input=b'"' + b"x" * size + b'"',
                    stdout=read_only,
                    stderr=subprocess.PIPE,
                    check=False,
                    timeout=15,
                )
                self.assertNotEqual(result.returncode, 0)
                self.assertIn(b"ljq:", result.stderr)

    def test_comparison_boundaries(self):
        for op, expected in [
            ("<", b"-2\n"),
            ("<=", b"-2\n1\n"),
            ("==", b"1\n"),
            ("!=", b"-2\n3\n"),
            (">=", b"1\n3\n"),
            (">", b"3\n"),
        ]:
            with self.subTest(op=op):
                self.assertEqual(
                    self.invoke(f".[] | select(. {op} 1)", data=b"[-2,1,3]"), expected
                )
        self.assertEqual(
            self.invoke("select(.v.n < -1.2e0) | .id", data=b'{"id":5,"v":{"n":-1.3}}'),
            b"5\n",
        )

    def test_files_and_stdin(self):
        with tempfile.TemporaryDirectory() as directory:
            file = Path(directory) / "name with spaces"
            file.write_bytes(b'{"x":[1]}')
            self.assertEqual(
                self.invoke("--compact-output", ".", file, "-", file, data=b"true"),
                b'{"x":[1]}\ntrue\n{"x":[1]}\n',
            )
            self.invoke(".", file.with_suffix(".absent"), success=False)

    def test_empty_and_pretty(self):
        self.assertEqual(self.invoke(".", data=b" \n\t"), b"")
        self.assertEqual(self.invoke(".[]", data=b"[]"), b"")
        self.assertEqual(
            self.invoke("{x}", data=b'{"x":false}'), b'{\n  "x": false\n}\n'
        )

    def test_bad_input(self):
        for bad in [
            b"\xff",
            b'{"x":}',
            b"1\nbad",
            b"[1,]",
            rb'"\ud800"',
            rb'"\z"',
            b'{"x":1,"x":2}',
            b"01",
        ]:
            with self.subTest(bad=bad):
                self.invoke(".", data=bad, success=False)
        self.invoke(".[]", data=b"null", success=False)
        self.invoke(".x", data=b"1", success=False)

    def test_unobserved_fields_still_validate(self):
        prefix = b'{"x":1,"unused":'
        for value in [
            b"01",
            b"1.",
            b"1e",
            b"1e9999",
            b"true"[:-1],
            b"false"[:-1] + b"E",
            b"null"[:-1],
            b'"bad\x1f"',
            rb'"\z"',
            rb'"\ud800"',
            b'"\xff"',
            b"[0,]",
            b'{"a":1,"a":2}',
            b"[" * 128 + b"0" + b"]" * 128,
        ]:
            with self.subTest(value=value):
                bad = prefix + value + b"}"
                self.assertEqual(self.invoke(".x", data=bad, success=False), b"")
                self.assertEqual(
                    self.invoke(
                        ".[] | .x", data=b'[{"x":2},' + bad + b"]", success=False
                    ),
                    b"",
                )
        for key in [b"unused", rb"un\u0075sed"]:
            bad = prefix + b'0,"' + key + b'":true}'
            self.assertEqual(
                self.invoke(".x", data=b'{"x":2}\n' + bad, success=False), b"2\n"
            )

    def test_field_selection_and_fallback(self):
        data = (
            b'[ {"n":0,"s":"first","a":null},\r\n'
            rb'{"n":3,"\u0073":"A\nB","nested":[true]},'
            b'{"s":"last","n":999999999999999999,"flag":false} ]'
        )
        self.assertEqual(
            self.invoke("-cr", ".[] | select(.n > 0) | {s,n}", data=data),
            b'{"s":"A\\nB","n":3}\n{"s":"last","n":999999999999999999}\n',
        )
        data = b'{"x":1,"y":2,"z":3}'
        self.assertEqual(self.invoke("-c", "select(.x > 0)", data=data), data + b"\n")
        self.assertEqual(
            self.invoke("select(.y > 1) | select(.z < 4) | .x", data=data), b"1\n"
        )
        self.assertEqual(
            self.invoke(".x", data=b'{"skip":"' + b"a" * 131072 + b'","x":0}'), b"0\n"
        )

    def test_whitespace_and_repeated_selection(self):
        records = (
            b'{"x":1,"y":false}\n \t\r\n'
            b' { "y" : 0 ,\t"x"\r : 2 } \n{"x":3,"extra":[null]}'
        )
        self.assertEqual(self.invoke("select(.x > 1) | .x", data=records), b"2\n3\n")
        arrays = b'[{"x":1}]\n[{"x":2},{"x":3}]\n'
        self.assertEqual(self.invoke(".[] | .x", data=arrays), b"1\n2\n3\n")
        for control in (b"\0", b"\v", b"\f", b"\x1f"):
            bad = b'{"x":1,' + control + b'"y":2}'
            self.assertEqual(self.invoke(".x", data=bad, success=False), b"")

    def test_resume_after_large_array_item(self):
        first = b"x" * (1 << 20)
        second = b"y" * (1 << 20)
        data = b'[{"x":"' + first + b'"},{"x":"' + second + b'"}]'
        self.assertEqual(
            self.invoke("-r", ".[] | .x", data=data), first + b"\n" + second + b"\n"
        )
        self.assertEqual(
            self.invoke("-r", ".[] | .x", data=data + b"!", success=False), b""
        )

    def test_projection_flushes_only_complete_objects(self):
        records = b'{"x":1}\n' * 8193 + b"null\n{}\nfalse\n"
        expected = b'{"x":1}\n' * 8193 + b'{"x":null}\n' * 2
        self.assertEqual(
            self.invoke("-c", "{x}", data=records, success=False), expected
        )
        self.assertEqual(
            self.invoke(".[] | {x}", data=b'[{"x":2},3]', success=False),
            b'{\n  "x": 2\n}\n',
        )

    def test_whitespace_at_object_and_array_delimiters(self):
        query = ".[] | {x}"
        for gap in (b"", b" ", b"\t", b"\r", b"\n", b" \t\r\n"):
            with self.subTest(gap=gap):
                data = gap.join([b"[{", b'"x"', b":1", b',"y":2', b"}", b",{}", b"]"])
                self.assertEqual(
                    self.invoke("-c", query, data=data), b'{"x":1}\n{"x":null}\n'
                )
        for bad in (b'{"x"\x0b:1}', b'{"x":1\0}', b'{"x":1}\x1f', b'{"x":1'):
            with self.subTest(bad=bad):
                self.assertEqual(
                    self.invoke("-c", query, data=b"[" + bad + b"]", success=False),
                    b"",
                )

    def test_colliding_names_and_integer_boundaries(self):
        data = b'{"abcde":1,"axcye":2}'
        self.assertEqual(self.invoke(".axcye", data=data), b"2\n")
        self.assertEqual(self.invoke(".abcde", data=b'{"axcye":2}'), b"null\n")
        for number in [b"999999999999999999", b"1000000000000000000", b"-1"]:
            with self.subTest(number=number):
                data = b'{"x":' + number + b',"ignore":true}'
                self.assertEqual(self.invoke(".x", data=data), number + b"\n")

    def test_single_record_and_line_dispatch(self):
        query = "select(.id >= 7) | {name, missing}"
        record = b' \n{\n  "id": 7,\r\n  "name": "ok", "active": true\n} \t\r\n'
        expected = b'{"name":"ok","missing":null}\n'
        self.assertEqual(self.invoke("-c", query, data=record), expected)
        self.assertEqual(
            self.invoke("-c", query, data=record + b"! ", success=False), b""
        )
        rows = b'{"id":7,"name":"ok"}\n{"name":"skip"}\n{"id":7,"name":"o\\u006b"}'
        self.assertEqual(self.invoke("-c", query, data=rows), expected * 2)
        data = b'{"name":"' + b"x" * 65536 + b'"}'
        self.assertEqual(self.invoke("-r", ".name", data=data), b"x" * 65536 + b"\n")
        self.assertEqual(self.invoke(".name", data=data + b"{}", success=False), b"")

    def test_late_filter_error_does_not_replay_the_document(self):
        data = b'[{"a":{"x":1}}, {"a":false}]'
        self.assertEqual(self.invoke(".[] | .a.x", data=data, success=False), b"1\n")

    def test_reused_fields_and_fallback_boundary(self):
        data = b'{"abcde":1}\n{}\n{"axcye":2}\n{"abcde":"a\\tb"}\n'
        self.assertEqual(
            self.invoke("-r", ".abcde", data=data), b"1\nnull\nnull\na\tb\n"
        )
        self.assertEqual(self.invoke(".x", data=b'\n{\n"x":1\n}'), b"1\n")
        for tail in (b'{"x":2}{}', b'{"y":0,"y":1}', b'{\n"x":2\n}'):
            with self.subTest(tail=tail):
                self.assertEqual(
                    self.invoke(".x", data=b'{"x":1}\n' + tail, success=False), b"1\n"
                )

    def test_array_output_waits_for_the_entire_document(self):
        prefix = b"[" + b'{"x":123456},' * 10000
        for tail in (b"]", b"{}", b"{}]x", b'{"a":1,"a":2}]'):
            with self.subTest(tail=tail):
                self.assertEqual(
                    self.invoke(".[] | .x", data=prefix + tail, success=False), b""
                )

    def test_resume_output_after_validating_an_array(self):
        data = b" \t[\n" + b' {"x":"ab"} ,\r\n' * 30000 + b'{"x":"last"}\n] \t\n'
        self.assertEqual(
            self.invoke("-r", ".[] | .x", data=data), b"ab\n" * 30000 + b"last\n"
        )
        data = b"[" + b'{"x":123456},' * 10000 + b'{"x":"a\\tb"}]'
        self.assertEqual(
            self.invoke("-r", ".[] | .x", data=data), b"123456\n" * 10000 + b"a\tb\n"
        )

    def test_alternate_decoders_on_adjacent_lines(self):
        rows = b'{"x":0}\n{"x":"a\\tb"}\r\n{}\n{"x":-1}\n{"x":"done"}\n'
        self.assertEqual(
            self.invoke("-r", ".x", data=rows), b"0\na\tb\nnull\n-1\ndone\n"
        )

    def test_skipped_fields_still_validate_literals_and_control_bytes(self):
        good = (
            b'{"id":1,"flag":true,"other":false,"none":null,"note":"ok"}\r\n'
            b'\n{"id":2,"flag":false,"other":true,"none":null,"note":"last"}'
        )
        self.assertEqual(self.invoke("-r", ".id", data=good), b"1\n2\n")
        for bad in (
            b'{"id":1,"flag":' + b"true"[:-1] + b"}\n",
            b'{"id":1,"other":' + b"false"[:-1] + b"}\n",
            b'{"id":1,"none":' + b"null"[:-1] + b"}\n",
            b'{"id":1,"note":"bad\x01"}\n',
        ):
            with self.subTest(bad=bad):
                self.assertEqual(self.invoke("-r", ".id", data=bad, success=False), b"")

    def test_swar_string_boundaries_and_utf8_lanes(self):
        # Cover every 8-byte SWAR lane offset (0..17) for closing quotes, escapes,
        # control bytes, and multibyte UTF-8 bytes >= 0x80 alongside ASCII.
        for pad in range(18):
            val = b"a" * pad + b"Z"
            row = b'{"skip":"' + b"k" * pad + b'","v":"' + val + b'"}\n'
            self.assertEqual(self.invoke("-r", ".v", data=row), val + b"\n")
            esc = b'{"v":"' + b"a" * pad + rb"\"ok" + b'"}\n'
            self.assertEqual(self.invoke("-r", ".v", data=esc), b"a" * pad + b'"ok\n')
            ctrl = b'{"v":"' + b"a" * pad + b"\x1f" + b'end"}\n'
            self.assertEqual(self.invoke("-r", ".v", data=ctrl, success=False), b"")
            utf8 = b"a" * pad + "日本語".encode() + b"b" * 9
            row_u = b'{"v":"' + utf8 + b'"}\n'
            self.assertEqual(self.invoke("-r", ".v", data=row_u), utf8 + b"\n")
        # Exercise 64-byte SIMD UTF-8 validation across valid ASCII, multibyte, and bad tail.
        long_ascii = b'{"v":"' + b"x" * 192 + b'"}\n'
        self.assertEqual(self.invoke("-r", ".v", data=long_ascii), b"x" * 192 + b"\n")
        bad_tail = b'{"v":"' + b"x" * 192 + b'\xff"}\n'
        self.assertEqual(self.invoke("-r", ".v", data=bad_tail, success=False), b"")
