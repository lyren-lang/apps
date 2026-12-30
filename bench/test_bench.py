"""Exercise the comparison and publication gates without any timing thresholds."""

import io
import json
import os
import subprocess
import sys
import tempfile
import unittest
from contextlib import chdir, redirect_stderr
from pathlib import Path
from unittest.mock import patch
from xml.etree import ElementTree

from build import (
    NOTICES,
    PROJECT,
    TOOLCHAIN,
    baseline_sources,
    inventory,
    verify_snapshot,
)
from cases import CASES
from cli import arguments
from compare_runners import pair
from corpus import MANIFEST
from measure import ENV, execute, measure, output_key, summary
from render import svg, table, validate


def fingerprint(data, sorted_lines=True):
    output = io.BytesIO(data)
    output.seek(0, 2)
    return output_key(output, sorted_lines)


def bins(case, baseline=None):
    result = {"lyren": Path("l" + case.tool)}
    if baseline:
        result["baseline"] = Path("old") / result["lyren"]
    result["blood"] = Path(case.blood_name)
    result["rival"] = Path(case.rival)
    return result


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

    def test_verification_checks_every_role_without_timing(self):
        case = CASES[0]
        binaries = bins(case, "a" * 40)
        empty = fingerprint(b"", sorted_lines=False)
        with (
            tempfile.TemporaryDirectory() as tmp,
            patch(
                "measure.subprocess.run",
                return_value=subprocess.CompletedProcess([], 0, stderr=b""),
            ) as run,
            patch("measure.time.perf_counter_ns", side_effect=AssertionError),
        ):
            row = measure(case, Path(tmp) / "inputs", binaries, empty, 0, 0)
        self.assertEqual(run.call_count, len(binaries))
        self.assertEqual(row["rounds"], [])
        self.assertEqual(row["timings"], {})

    def test_repeated_run_must_match(self):
        good = (10, {"bytes": 1})
        with (
            patch("measure.execute", side_effect=[good] * 6 + [(11, {"bytes": 0})]),
            self.assertRaisesRegex(ValueError, "changed output"),
        ):
            measure(CASES[0], None, bins(CASES[0]), good[1], 6, 1)

    def test_du_requires_full_matching_output_from_every_role(self):
        for case in (c for c in CASES if c.tool == "du"):
            good = b"3\ttree\n" if not case.sorted_lines else b"3\ttree/sub\n3\ttree\n"
            expected = fingerprint(good, case.sorted_lines)
            for bad in (b"", b"3\ttree/sub\n", b"4\ttree\n", b"garbage\n"):
                wrong = fingerprint(bad, case.sorted_lines)
                for role in bins(case):
                    outputs = [
                        (50, wrong if k == role else expected) for k in bins(case)
                    ]
                    with (
                        patch("measure.execute", side_effect=outputs),
                        self.assertRaisesRegex(ValueError, f"{role} returned"),
                    ):
                        measure(case, None, bins(case), expected, 6, 1)

    def test_licences_and_notices_must_match_the_locked_source(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            source, copy = root / "source", root / "copy"
            for package in (source, copy):
                (package / "apps").mkdir(parents=True)
                (package / "apps" / "entry").write_bytes(b"app")
                for name in NOTICES:
                    (package / name).write_bytes(name.encode() + b"\n")

            def check():
                verify_snapshot(source, copy, "apps", NOTICES)

            check()
            for name in NOTICES:
                with self.subTest(name=name):
                    notice = copy / name
                    notice.write_bytes(b"changed")
                    with self.assertRaisesRegex(ValueError, name):
                        check()
                    notice.unlink()
                    with self.assertRaisesRegex(ValueError, name):
                        check()
                    notice.symlink_to(source / name)
                    with self.assertRaisesRegex(ValueError, name):
                        check()
                    notice.unlink()
                    notice.write_bytes((source / name).read_bytes())
                    check()
            (copy / "apps" / "entry").chmod(0o755)
            with self.assertRaisesRegex(ValueError, "entry"):
                check()

    def test_vendor_links_are_not_input_files(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            (root / "apps").mkdir()
            (root / "outside").mkdir()
            (root / "apps" / "extra").symlink_to(root / "outside")
            with self.assertRaises(ValueError):
                inventory(root / "apps")

    def test_balanced_order_and_raw_mad(self):
        self.assertEqual(summary([10, 11, 14, 101])["mad_ns"], 2)
        with patch("measure.execute", return_value=(10, "key")):
            row = measure(CASES[0], None, bins(CASES[0]), "key", 6, 1)
        for position in zip(*row["rounds"], strict=True):
            self.assertEqual(position.count("lyren"), 2)
            self.assertEqual(position.count("rival"), 2)
            self.assertEqual(position.count("blood"), 2)


def fixture(baseline=None):
    nodes = json.loads((PROJECT / "flake.lock").read_text())["nodes"]
    expected = json.loads((PROJECT / "bench" / "expected.json").read_text())
    rows = []
    executables = {}
    for case in CASES:
        binaries = bins(case, baseline)
        with patch("measure.execute", return_value=(100, expected[case.name])):
            rows.append(measure(case, None, binaries, expected[case.name], 6, 1))
        for role, exe in binaries.items():
            executables[f"{role}/{exe.name}"] = {"bytes": 100, "sha256": "a" * 64}
    return {
        "format": 1,
        "revision": "b" * 40,
        "candidate": None,
        **({"baseline": baseline} if baseline else {}),
        "created": "2026-01-01T00:00:00Z",
        "host": {"system": "Linux", "machine": "x86_64", "cpu": "A & B"},
        "lyren": nodes["lyren"]["locked"]["url"].split("/")[-1].removesuffix(".tar.gz"),
        "blood_apps": nodes["blood-src"]["locked"]["url"].split("/")[-1],
        **TOOLCHAIN,
        "runs": 6,
        "warmups": 1,
        "env": ENV,
        "corpus": MANIFEST,
        "cases": rows,
        "executables": executables,
    }


class AppComparison(unittest.TestCase):
    def test_uses_the_requested_commit_and_only_regular_sources(self):
        with (
            tempfile.TemporaryDirectory() as tmp,
            chdir(tmp),
            patch.dict(
                os.environ,
                {"GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_NOSYSTEM": "1"},
            ),
        ):

            def git(*args):
                return subprocess.check_output(["git", *args], text=True).strip()

            git("init", "-b", "main")
            git("config", "user.name", "Test")
            git("config", "user.email", "test@example.org")
            source = Path("apps/wc/main.lyr")
            source.parent.mkdir(parents=True)
            source.write_text("earlier")
            helper = source.with_name("extra.lyr")
            helper.write_text("helper")
            Path("apps/wc/test.py").write_text("outside the comparison")
            git("add", "apps/wc/main.lyr", "apps/wc/extra.lyr", "apps/wc/test.py")
            git("commit", "-m", "Earlier apps")
            earlier = git("rev-parse", "HEAD")
            source.write_text("current")
            helper.unlink()
            helper.symlink_to("main.lyr")
            git("add", "apps/wc/main.lyr", "apps/wc/extra.lyr")
            git("commit", "-m", "Linked app")
            root = baseline_sources(Path("base"), earlier)
            self.assertEqual((root / source).read_text(), "earlier")
            self.assertEqual((root / helper).read_text(), "helper")
            self.assertFalse((root / "apps/wc/test.py").exists())
            self.assertEqual(source.read_text(), "current")
            with self.assertRaises(ValueError):
                baseline_sources(Path("symlink"), git("rev-parse", "HEAD"))
            with self.assertRaises(ValueError):
                baseline_sources(Path("tree"), git("rev-parse", "HEAD^{tree}"))

    def test_only_one_variable_changes(self):
        baseline = "a" * 40
        for args in (
            ["build", "--baseline", baseline],
            ["bench", "--baseline", "main"],
            ["bench", "--baseline", "a" * 64],
            [
                "bench",
                "--baseline",
                baseline,
                "--compare-lyr",
                "lyr",
                "--compare-revision",
                "a" * 64,
            ],
        ):
            with (
                self.subTest(args=args),
                patch.object(sys, "argv", ["cli", *args]),
                redirect_stderr(io.StringIO()),
                self.assertRaises(SystemExit) as caught,
            ):
                arguments()
            self.assertEqual(caught.exception.code, 2)
        with patch.object(sys, "argv", ["cli", "verify", "--baseline", baseline]):
            options = arguments()
        self.assertEqual(options.baseline, baseline)
        self.assertEqual(options.runs, 0)

    def test_baseline_requires_identical_commands_and_complete_rotation(self):
        baseline = "a" * 40
        report = fixture(baseline)
        validate(report, "linux-x86_64", report["revision"], baseline=baseline)
        with self.assertRaises(ValueError):
            validate(report, "linux-x86_64", report["revision"])
        row = report["cases"][0]
        row["timings"]["baseline"] = summary([200] * report["runs"])
        self.assertIn("Previous / current", "\n".join(table(report)))
        self.assertIn("2.00×", "\n".join(table(report)))
        for change in (
            lambda r: r.update(baseline="c" * 40),
            lambda r: r["cases"][0]["commands"]["baseline"].append("other"),
            lambda r: r["cases"][0]["rounds"][0].reverse(),
            lambda r: r["cases"][0]["timings"].pop("baseline"),
            lambda r: r["executables"]["baseline/lawk"].update(sha256="invalid"),
        ):
            report = fixture(baseline)
            change(report)
            with self.assertRaises(ValueError):
                validate(report, "linux-x86_64", report["revision"], baseline=baseline)

    def test_paired_runs_cannot_publish(self):
        baseline = "a" * 40
        report = fixture(baseline)
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            data = root / "input.json"
            data.write_text(json.dumps(report))
            dest = root / "published"
            proc = subprocess.run(
                [
                    sys.executable,
                    "-B",
                    PROJECT / "bench/render.py",
                    data,
                    "--platform",
                    "linux-x86_64",
                    "--revision",
                    report["revision"],
                    "--baseline",
                    baseline,
                    "--publish",
                    dest,
                ],
                capture_output=True,
                check=False,
            )
            self.assertEqual(proc.returncode, 2)
            self.assertIn(b"cannot update", proc.stderr)
            self.assertFalse(dest.exists())

    def test_eight_rounds_balance_all_four_positions(self):
        case = CASES[0]
        binaries = bins(case, "a" * 40)
        with patch("measure.execute", return_value=(10, "ok")):
            result = measure(case, None, binaries, "ok", 8, 1)
        for position in zip(*result["rounds"], strict=True):
            for role in binaries:
                self.assertEqual(position.count(role), 2)


class Runners(unittest.TestCase):
    def setUp(self):
        self.big, self.small = fixture(), fixture()
        for report, size in ((self.big, 32), (self.small, 8)):
            report["clang"] = "clang"
            report["host"].update(
                runner=f"blacksmith-{size}vcpu-ubuntu-2404", logical_cpus=size
            )

    def summary(self):
        return "\n".join(
            pair(self.big, self.small, "linux-x86_64", self.big["revision"])
        )

    def test_matches_and_labels_changed_binaries(self):
        self.assertEqual(self.summary().count("+0.0%"), len(CASES))
        self.small["executables"][f"lyren/l{CASES[0].tool}"]["sha256"] = "f" * 64
        self.assertIn("different", self.summary())

    def test_both_sizes_require_the_same_app_baseline(self):
        previous = "a" * 40
        big, small = fixture(previous), fixture(previous)
        for report, origin in ((big, self.big), (small, self.small)):
            report.update(host=origin["host"], clang=origin["clang"])

        def render():
            return "\n".join(
                pair(big, small, "linux-x86_64", big["revision"], baseline=previous)
            )

        self.assertEqual(render().count("| baseline |"), len(CASES))
        small["baseline"] = "f" * 40
        with self.assertRaises(ValueError):
            render()

    def test_refuses_different_inputs_or_machines(self):
        for change in ({"clang": "other"}, {"revision": "f" * 40}, {"corpus": {}}):
            with patch.dict(self.small, change), self.assertRaises(ValueError):
                self.summary()
        self.small["host"] = self.big["host"]
        with self.assertRaises(ValueError):
            self.summary()


class Publication(unittest.TestCase):
    def test_page_pairs_the_same_source_and_escapes_metadata(self):
        with patch.object(sys, "path", [str(PROJECT), *sys.path]):
            from pages import build as site

            with tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp)
                report = fixture()
                report["host"]["cpu"] = "</script><p>cpu</p>"
                (root / "linux-x86_64.json").write_text(json.dumps(report))
                report["host"].update(system="Darwin", machine="arm64")
                mac = root / "darwin-arm64.json"
                mac.write_text(json.dumps(report))
                with patch.object(site, "revision", return_value="e" * 40):
                    site.build(root, root / "public")
                page = (root / "public/index.html").read_text()
                self.assertNotIn("</script><p>cpu</p>", page)
                self.assertNotIn("@@DATA@@", page)
                self.assertIn("darwin-arm64.json", page)
                self.assertIn("linux-x86_64.json", page)
                report["revision"] = "c" * 40
                mac.write_text(json.dumps(report))
                with self.assertRaises(ValueError):
                    site.measurements(root, "e" * 40)

    def test_reports_have_their_own_history(self):
        with tempfile.TemporaryDirectory(prefix="bench publish ") as tmp:
            root = Path(tmp)
            output = root / "verified"
            output.mkdir()
            env = {
                "PATH": os.environ["PATH"],
                "HOME": tmp,
                "GIT_CONFIG_NOSYSTEM": "1",
                "RUNNER_TEMP": tmp,
            }

            def git(*args):
                return subprocess.check_output(
                    ["git", *args], cwd=root, env=env, text=True, stderr=subprocess.PIPE
                ).strip()

            def publish():
                subprocess.run(
                    ["bash", PROJECT / "bench" / "publish.sh"],
                    cwd=root,
                    env=env,
                    capture_output=True,
                    check=True,
                )

            def remote(*args):
                return git("--git-dir=remote.git", *args)

            git("init", "-b", "main")
            git("init", "--bare", "-b", "main", "remote.git")
            git("config", "user.name", "Test")
            git("config", "user.email", "test@example.org")
            git("remote", "add", "origin", str(root / "remote.git"))
            source = root / "README.md"
            source.write_text("source")
            git("add", "README.md")
            git("commit", "-m", "source")
            git("push", "origin", "HEAD:main")
            env["GITHUB_SHA"] = git("rev-parse", "HEAD")
            source.write_text("next")
            git("add", "README.md")
            index = git("write-tree")
            names = sorted(
                f"{host}.{ext}"
                for host in ("linux-x86_64", "darwin-arm64")
                for ext in ("md", "svg", "json")
            )
            for name in [*names, "unrelated"]:
                (output / name).write_text("first")
            publish()
            first = remote("rev-parse", "benchmarks")
            self.assertEqual(remote("rev-list", "--parents", "-1", first), first)
            self.assertEqual(
                remote("ls-tree", "--name-only", first).splitlines(), names
            )
            self.assertEqual(remote("rev-parse", "main"), env["GITHUB_SHA"])
            self.assertEqual(git("write-tree"), index)
            publish()
            self.assertEqual(remote("rev-parse", "benchmarks"), first)
            report = output / names[0]
            report.write_text("second")
            publish()
            second = remote("rev-parse", "benchmarks")
            self.assertEqual(remote("rev-parse", "benchmarks^"), first)
            self.assertEqual(remote("show", f"benchmarks:{report.name}"), "second")
            git("commit", "-m", "newer main")
            git("push", "origin", "HEAD:main")
            git("switch", "--detach", env["GITHUB_SHA"])
            report.write_text("late")
            publish()
            self.assertEqual(remote("rev-parse", "benchmarks"), second)
            report.unlink()
            with self.assertRaises(subprocess.CalledProcessError):
                publish()
            self.assertEqual(remote("rev-parse", "benchmarks"), second)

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
            lambda r: r.update(blood_compiler="unknown"),
            lambda r: r.update(blood_build=["build"]),
            lambda r: r.pop("lyren_build"),
            lambda r: r["cases"][3]["timings"].pop("rival"),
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
