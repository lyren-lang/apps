"""Build the native commands, validate all outputs and optionally collect timings."""

import argparse
import json
import os
import platform
import re
import shutil
import subprocess
import tempfile
from datetime import UTC, datetime
from pathlib import Path

import corpus
from build import PROJECT, TOOLCHAIN, baseline_sources, blood_bins, lyren_bins, tests
from cases import CASES, TOOLS
from measure import ENV, measure


def version(argv):
    p = subprocess.run(argv, capture_output=True, text=True, check=True, timeout=10)
    return (p.stdout or p.stderr).splitlines()[0]


def cpu():
    if platform.system() == "Darwin":
        return version(["/usr/sbin/sysctl", "-n", "machdep.cpu.brand_string"])
    for line in Path("/proc/cpuinfo").read_text().splitlines():
        if line.startswith("model name"):
            return line.partition(":")[2].strip()
    return platform.machine()


def provenance(options):
    nodes = json.loads((PROJECT / "flake.lock").read_text())["nodes"]
    lyren = nodes["lyren"]["locked"]["url"].split("/")[-1].removesuffix(".tar.gz")
    blood = nodes["blood-src"]["locked"]["url"].split("/")[-1]
    return {
        "format": 1,
        "created": datetime.now(UTC).isoformat(timespec="seconds"),
        "revision": os.environ["LYREN_APPS_REV"],
        "lyren": lyren,
        "candidate": options.compare_revision,
        "baseline": options.baseline,
        "blood_apps": blood,
        **TOOLCHAIN,
        "clang": version(["clang", "--version"]),
        "host": {
            "system": platform.system(),
            "machine": platform.machine(),
            "release": platform.release(),
            "cpu": cpu(),
            "logical_cpus": os.cpu_count(),
            "runner": os.environ.get("BENCHMARK_RUNNER"),
        },
        "env": ENV,
        "runs": options.runs,
        "warmups": options.warmups,
        "corpus": corpus.MANIFEST,
        "executables": {},
        "cases": [],
    }


def record(executables, binaries):
    for role, exe in binaries.items():
        key = f"{role}/{exe.name}"
        if key not in executables:
            data = {"sha256": corpus.digest(exe), "bytes": exe.stat().st_size}
            if role == "rival":
                data["version"] = version([exe, "--version"])
            executables[key] = data


def compare(work, options, groups, cases):
    reference = blood_bins(work, cases)
    root = work / "inputs"
    corpus.generate(root)
    corpus.verify(root)
    expected = json.loads((PROJECT / "bench" / "expected.json").read_text())
    report = provenance(options)
    for case in cases:
        rival = shutil.which(case.rival, path=os.environ["LYREN_APPS_RIVALS"])
        if not rival:
            raise FileNotFoundError(case.rival)
        binaries = {role: bins / f"l{case.tool}" for role, bins in groups.items()}
        binaries["blood"] = reference / case.blood_name
        binaries["rival"] = Path(rival)
        record(report["executables"], binaries)
        print(f"{case.tool}/{case.name}", flush=True)
        row = measure(
            case, root, binaries, expected[case.name], options.runs, options.warmups
        )
        report["cases"].append(row)
        for role, stats in row["timings"].items():
            print(f"  {role}: {stats['median_ns'] / 1e6:.3f} ms")
    corpus.verify(root)
    return report


def arguments():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=["build", "verify", "bench"])
    parser.add_argument("tools", metavar="COMMAND", nargs="*", help=", ".join(TOOLS))
    parser.add_argument("--runs", type=int, default=6)
    parser.add_argument("--warmups", type=int, default=1)
    parser.add_argument("--output", type=Path)
    parser.add_argument(
        "--compare-lyr", type=Path, help="additional Lyren compiler executable"
    )
    parser.add_argument(
        "--compare-revision", help="full compiler revision for --compare-lyr"
    )
    parser.add_argument(
        "--baseline", help="full lyren-apps commit to build with the pinned compiler"
    )
    options = parser.parse_intermixed_args()
    if set(options.tools) - set(TOOLS):
        parser.error("commands must be drawn from " + ", ".join(TOOLS))
    if options.mode != "bench":
        options.runs = options.warmups = 0
    elif options.runs < 6 or options.warmups < 1:
        parser.error("use at least six runs and one warm-up")
    if bool(options.compare_lyr) != bool(options.compare_revision):
        parser.error("--compare-lyr and --compare-revision must be set together")
    if options.compare_lyr and (
        options.mode == "build"
        or not re.fullmatch("[0-9a-f]{64}", options.compare_revision)
    ):
        parser.error("comparison needs verify or bench and a 64-digit Lyren revision")
    if options.baseline is not None and (
        options.mode == "build"
        or options.compare_lyr
        or not re.fullmatch("[0-9a-f]{40}", options.baseline)
    ):
        parser.error(
            "an apps baseline needs verify or bench, a full commit and no compiler comparison"
        )
    return options


def main():
    options = arguments()
    tools = sorted(set(options.tools)) or TOOLS
    with tempfile.TemporaryDirectory(prefix="lyren-apps-") as tmp:
        work = Path(tmp).resolve()
        bins = lyren_bins(work / "native", os.environ["LYR"], tools)
        if options.mode == "build":
            destination = options.output or Path(".work/bin")
            destination.mkdir(parents=True, exist_ok=True)
            for exe in sorted(bins.iterdir()):
                shutil.copy2(exe, destination / exe.name)
                print(destination / exe.name)
            return
        groups = {"lyren": bins}
        if options.compare_lyr:
            groups["candidate"] = lyren_bins(
                work / "candidate", options.compare_lyr.resolve(strict=True), tools
            )
        if options.baseline:
            project = baseline_sources(work / "previous", options.baseline)
            groups["baseline"] = lyren_bins(
                work / "baseline", os.environ["LYR"], tools, project
            )
        for group in groups.values():
            tests(group, tools)
        cases = [case for case in CASES if case.tool in tools]
        report = compare(work, options, groups, cases)
        print(f"Verified {len(cases)} cases for {len(tools)} commands")
        if options.mode == "bench" or options.output:
            path = options.output or Path(".work/results.json")
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(json.dumps(report, indent=2) + "\n")
            print(path)


if __name__ == "__main__":
    main()
