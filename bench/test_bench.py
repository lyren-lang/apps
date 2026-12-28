"""Exercise the comparison and publication gates without any timing thresholds."""

import io
import json
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from xml.etree import ElementTree

from cases import CASES
from corpus import MANIFEST
from measure import ENV, execute, measure, output_key, summary
from render import ROOT, svg, table, validate


def fingerprint(data, sorted_lines=True):
    output = io.BytesIO(data)
    output.seek(0, 2)
    return output_key(output, sorted_lines)


def bins(case):
    return {
        "lyren": Path("l" + case.tool),
        "blood": Path(case.blood_name),
        "rival": Path(case.rival),
    }


class Comparison(unittest.TestCase):
    def test_order_is_the_only_ignored_difference(self):
        data = b"one\ntwo\none\n"
        self.assertEqual(fingerprint(data), fingerprint(b"one\none\ntwo\n"))
        for variant in (
            b"one\ntwo\n",
            b"one\ntwo\none",
            b"one\ntwo\none\n\n",
            b"one\ntwo\r\none\n",
        ):
            self.assertNotEqual(fingerprint(data), fingerprint(variant))
        self.assertNotEqual(
            fingerprint(data, False), fingerprint(b"one\none\ntwo\n", False)
        )

    def test_unexpected_status_or_stderr(self):
        case = next(c for c in CASES if c.tool == "diff")
        with tempfile.TemporaryDirectory() as d:
            for status, err in ((0, b""), (1, b"warning")):
                proc = subprocess.CompletedProcess([], status, stderr=err)
                with (
                    patch("measure.subprocess.run", return_value=proc),
                    self.assertRaises(RuntimeError),
                ):
                    execute(case, Path(d) / "inputs", "diff", "rival")

    def test_repeated_run_must_match(self):
        good = (10, {"bytes": 1})
        with (
            patch("measure.execute", side_effect=[good] * 6 + [(11, {"bytes": 0})]),
            self.assertRaisesRegex(ValueError, "changed output"),
        ):
            measure(CASES[0], None, bins(CASES[0]), good[1], 6, 1)

    def test_du_exclusion_is_limited_to_the_reference(self):
        case = next(c for c in CASES if c.tool == "du")
        for different in ("rival", "lyren", "blood"):

            def execute_case(_case, _root, _exe, role, different=different):
                return (50, 2 if role == different else 1)

            with patch("measure.execute", side_effect=execute_case):
                if different == "rival":
                    row = measure(case, None, bins(case), 1, 6, 1)
                    self.assertEqual(set(row["excluded"]), {"rival"})
                    self.assertEqual(set(row["timings"]), {"blood", "lyren"})
                else:
                    with self.assertRaises(ValueError):
                        measure(case, None, bins(case), 1, 6, 1)

    def test_balanced_order_and_raw_mad(self):
        self.assertEqual(summary([10, 11, 14, 101])["mad_ns"], 2)
        with patch("measure.execute", return_value=(10, "key")):
            row = measure(CASES[0], None, bins(CASES[0]), "key", 6, 1)
        for position in zip(*row["rounds"], strict=True):
            self.assertEqual(position.count("lyren"), 2)
            self.assertEqual(position.count("rival"), 2)
            self.assertEqual(position.count("blood"), 2)


def fixture():
    nodes = json.loads((ROOT / "flake.lock").read_text())["nodes"]
    expected = json.loads((ROOT / "bench" / "expected.json").read_text())
    rows = []
    executables = {}
    for case in CASES:
        with patch("measure.execute", return_value=(100, expected[case.name])):
            rows.append(measure(case, None, bins(case), expected[case.name], 6, 1))
        for role, exe in bins(case).items():
            executables[f"{role}/{exe.name}"] = {"bytes": 100, "sha256": "a" * 64}
    return {
        "format": 1,
        "revision": "b" * 40,
        "candidate": None,
        "created": "2026-01-01T00:00:00Z",
        "host": {"system": "Linux", "machine": "x86_64", "cpu": "A & B"},
        "lyren": nodes["lyren"]["locked"]["url"].split("/")[-1].removesuffix(".tar.gz"),
        "blood_apps": nodes["blood-src"]["locked"]["url"].split("/")[-1],
        "blood_compiler": "0.0.26",
        "runs": 6,
        "warmups": 1,
        "env": ENV,
        "corpus": MANIFEST,
        "cases": rows,
        "executables": executables,
    }


class Publication(unittest.TestCase):
    def test_complete_run(self):
        report = fixture()
        validate(report, "linux-x86_64", "b" * 40)
        ElementTree.fromstring("\n".join(svg(report)))
        self.assertIn("wc/tsv_words", "\n".join(table(report)))

    def test_wrong_host_commit_or_candidate(self):
        report = fixture()
        for host, revision, candidate in (
            ("darwin-arm64", "b" * 40, None),
            ("linux-x86_64", "c" * 40, None),
            ("linux-x86_64", "b" * 40, "d" * 64),
        ):
            report["candidate"] = candidate
            with self.assertRaises(ValueError):
                validate(report, host, revision)

    def test_incomplete_or_inconsistent_result(self):
        for change in (
            lambda r: r["cases"].pop(),
            lambda r: r["cases"][0]["timings"]["lyren"].update(median_ns=1),
            lambda r: r["cases"][1]["timings"].pop("blood"),
            lambda r: r["cases"][2]["rounds"][0].pop(),
            lambda r: r["cases"][3].update(output={}),
            lambda r: r["cases"][4]["commands"]["lyren"].pop(),
        ):
            report = fixture()
            change(report)
            with self.assertRaises(ValueError):
                validate(report, "linux-x86_64", "b" * 40)


if __name__ == "__main__":
    unittest.main()
