"""Summarise independent pairs of verified CLI runs on two Blacksmith sizes."""

import json
import os
import re
import sys
from pathlib import Path

from render import HOSTS, ms, processor, time_cell, validate


def pair(standard, compact, platform, revision, candidate=None):
    for report in (standard, compact):
        validate(report, platform, revision, candidate)
    sizes = [
        re.fullmatch(r"blacksmith-([0-9]+)vcpu-(.+)", d["host"]["runner"])
        for d in (standard, compact)
    ]
    if (
        not all(sizes)
        or sizes[0][2] != sizes[1][2]
        or int(sizes[0][1]) <= int(sizes[1][1])
        or any(standard[k] != compact[k] for k in ("clang", "warmups", "runs"))
    ):
        raise ValueError("Expected matching runs on standard and compact runners")
    yield f"### {platform}"
    yield ""
    yield f"Standard {processor(standard['host'])} · Compact {processor(compact['host'])}"
    yield ""
    yield "| Workload | Compiler | Standard | Compact | Change | Binary |"
    yield "|---|---|---:|---:|---:|---|"
    roles = ("lyren", "candidate") if candidate else ("lyren",)
    for a, b in zip(standard["cases"], compact["cases"], strict=True):
        for role in roles:
            left, right = a["timings"][role], b["timings"][role]
            change = ms(right) / ms(left) - 1
            key = f"{role}/l{a['tool']}"
            same = standard["executables"][key] == compact["executables"][key]
            yield (
                f"| {a['name']} | {role} | {time_cell(left)} | {time_cell(right)} "
                f"| {change:+.1%} | {'same' if same else 'different'} |"
            )
    yield ""


def compare(root, revision, candidate):
    yield "## Blacksmith runner comparison"
    yield ""
    yield (
        f"Source `{revision}`. Median ± MAD in ms. Change is compact time relative "
        "to standard time. A positive value means slower. CPU models, builds and host "
        "load can vary. This does not isolate the effect of core count."
    )
    yield ""
    for platform in HOSTS:
        reports = [
            json.loads(
                (root / f"cli-{platform}{suffix}" / f"{platform}.json").read_text()
            )
            for suffix in ("", "-compact")
        ]
        yield from pair(*reports, platform, revision, candidate)


if __name__ == "__main__":
    lines = compare(
        Path(sys.argv[1]), os.environ["GITHUB_SHA"], os.getenv("CANDIDATE") or None
    )
    print("\n".join(lines))
