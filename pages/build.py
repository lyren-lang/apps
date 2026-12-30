"""Render the validated, paired CLI reports into a standalone page."""

import html
import json
import math
import re
import subprocess
import sys
from datetime import UTC, datetime
from pathlib import Path

OWNER = "lyren-lang"
SLUG = f"{OWNER}/apps"
REPO = f"https://github.com/{SLUG}"
SECTION = "apps"
TITLE = "CLI benchmarks"
INTRO = "Native Lyren commands against Blood and established tools, on the same files with the same expected output."
NOTES = (
    "The clock covers process start, input and output. Compilation, warm-ups and "
    "output verification are outside timed samples. Each implementation must "
    "match the expected exit status, byte count and digest on every run. Shared "
    "runners introduce noise. Compare within a row and platform."
)


def measurements(root, rev):
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "bench"))
    import shlex

    from render import processor, validate

    reports = {}
    source = None
    for key, platform in (("linux", "linux-x86_64"), ("macos", "darwin-arm64")):
        path = root / f"{platform}.json"
        if not path.is_file() or path.is_symlink():
            raise ValueError(f"Missing regular file: {path.name}")
        report = json.loads(path.read_text())
        source = source or report["revision"]
        validate(report, platform, source)
        rows = []
        for case in report["cases"]:
            values = []
            for role, name in (
                ("lyren", "Lyren"),
                ("blood", "Blood"),
                ("rival", case["rival"]),
            ):
                timing = case["timings"][role]
                values.append(
                    {
                        "kind": role,
                        "name": name,
                        "ms": checked_number(timing["median_ns"] / 1e6, positive=True),
                        "mad": checked_number(timing["mad_ns"] / 1e6),
                        "command": shlex.join(case["commands"][role]),
                    }
                )
            size = case["output"]["bytes"]
            order = "sorted lines" if case["order"] == "sorted" else "exact order"
            rows.append(
                {
                    "group": case["tool"],
                    "name": case["name"],
                    "scope": "Single worker",
                    "values": values,
                    "raw": f"https://raw.githubusercontent.com/{SLUG}/{rev}/{path.name}",
                    "cpu": processor(report["host"]),
                    "runs": report["runs"],
                    "warmups": report["warmups"],
                    "note": f"Verified output: {size:,} bytes, {order}. Expected exit status {case['status']}.",
                }
            )
        reports[key] = {"date": utc_date(report["created"]), "rows": rows}
    return {
        "compiler": report["lyren"],
        "blood": report["blood_compiler"],
        "source": source,
        "reports": reports,
    }


def checked_number(value, *, positive=False):
    if type(value) not in (float, int) or not math.isfinite(value):
        raise ValueError("Expected a finite number")
    if value < 0 or (positive and not value):
        raise ValueError("Invalid time measurement")
    return value


def revision(root):
    sha = subprocess.check_output(
        ["git", "-C", str(root), "rev-parse", "HEAD"], text=True
    ).strip()
    if not re.fullmatch("[0-9a-f]{40}", sha):
        raise ValueError("Expected a full report revision")
    return sha


def utc_date(timestamp):
    value = datetime.fromisoformat(timestamp)
    if value.tzinfo is None:
        raise ValueError("Missing measurement timezone")
    return value.astimezone(UTC).strftime("%Y-%m-%d %H:%M UTC")


def build(snapshot, destination):
    rev = revision(snapshot)
    data = measurements(snapshot, rev)
    template = Path(__file__).with_name("index.html").read_text()
    for name, value in [
        ("TITLE", TITLE),
        ("INTRO", INTRO),
        ("NOTES", NOTES),
        ("REPO", REPO),
        ("PAGES", f"https://{OWNER}.github.io"),
        ("LYREN", f"https://github.com/{OWNER}/lyren"),
    ]:
        template = template.replace(f"@@{name}@@", html.escape(value))
    data.update(snapshot=rev, repo=REPO, section=SECTION)
    payload = json.dumps(data, separators=(",", ":"), allow_nan=False)
    document = template.replace("@@DATA@@", payload.replace("<", "\\u003c"))
    destination.mkdir()
    (destination / "index.html").write_text(document)
    (destination / "version.json").write_text(json.dumps({"snapshot": rev}) + "\n")
    print(f"Rendered {TITLE} from {rev}")


if __name__ == "__main__":
    build(Path(sys.argv[1]).resolve(), Path(sys.argv[2]))
