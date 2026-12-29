"""Validate a complete benchmark run, then write the CI summary or published charts."""

import argparse
import json
import re
from html import escape
from pathlib import Path

from build import PROJECT, TOOLCHAIN
from cases import CASES
from corpus import MANIFEST
from measure import ENV, round_order, summary

HOSTS = {"linux-x86_64": ("Linux", "x86_64"), "darwin-arm64": ("Darwin", "arm64")}
COLOURS = {"lyren": "#0369a1", "blood": "#be3a50", "rival": "#6b7280"}


def validate(data, platform, revision, candidate=None, baseline=None):
    if baseline is not None and (
        candidate is not None or not re.fullmatch("[0-9a-f]{40}", baseline)
    ):
        raise ValueError(
            "Expected one full apps baseline without a compiler comparison"
        )
    host = data["host"]
    nodes = json.loads((PROJECT / "flake.lock").read_text())["nodes"]
    expected = json.loads((PROJECT / "bench" / "expected.json").read_text())
    if (host["system"], host["machine"]) != HOSTS[platform]:
        raise ValueError(f"Wrong host for {platform}")
    if (
        data["format"] != 1
        or data["revision"] != revision
        or data["candidate"] != candidate
        or data.get("baseline") != baseline
        or data["corpus"] != MANIFEST
        or data["env"] != ENV
        or any(data.get(k) != value for k, value in TOOLCHAIN.items())
        or data["lyren"]
        != nodes["lyren"]["locked"]["url"].split("/")[-1].removesuffix(".tar.gz")
        or data["blood_apps"] != nodes["blood-src"]["locked"]["url"].split("/")[-1]
        or data["runs"] < 6
        or data["warmups"] < 1
    ):
        raise ValueError("Incorrect provenance or run count")
    if not re.fullmatch(r"[0-9a-f]{40}", revision):
        raise ValueError("A full lyren-apps commit is required")
    for case, row in zip(CASES, data["cases"], strict=True):
        if (
            row["name"] != case.name
            or row["tool"] != case.tool
            or row["rival"] != case.rival
            or row["output"] != expected[case.name]
            or row["status"] != case.status
            or row["order"] != ("sorted" if case.sorted_lines else "exact")
        ):
            raise ValueError(f"Case mismatch for {case.name}")
        roles = {
            "lyren": "l" + case.tool,
            "blood": case.blood_name,
            "rival": case.rival,
        }
        if candidate:
            roles["candidate"] = "l" + case.tool
        if baseline:
            roles["baseline"] = "l" + case.tool
            order = ("lyren", "baseline", "blood", "rival")
            if any(
                values != round_order(order, i)
                for i, values in enumerate(row["rounds"])
            ):
                raise ValueError(f"Incorrect baseline rotation for {case.name}")
        commands = {k: [v, *case.argv(k)] for k, v in roles.items()}
        if row["commands"] != commands:
            raise ValueError(f"Commands differ for {case.name}")
        for role, exe in roles.items():
            binary = data["executables"][f"{role}/{exe}"]
            if (
                not re.fullmatch(r"[0-9a-f]{64}", binary["sha256"])
                or binary["bytes"] <= 0
            ):
                raise ValueError(f"Missing binary identity for {exe}")
        if (
            row["timings"].keys() != roles.keys()
            or len(row["rounds"]) != data["runs"]
            or any(sorted(order) != sorted(roles) for order in row["rounds"])
        ):
            raise ValueError(f"Incomplete rounds for {case.name}")
        for role, stats in row["timings"].items():
            samples = stats["samples_ns"]
            if (
                len(samples) != data["runs"]
                or any(type(x) is not int or x <= 0 for x in samples)
                or summary(samples) != stats
            ):
                raise ValueError(f"Invalid samples for {case.name}/{role}")


def ms(stats):
    return stats["median_ns"] / 1e6


def time_cell(stats):
    return f"{ms(stats):.3f} ± {stats['mad_ns'] / 1e6:.3f}"


def processor(host):
    if host.get("runner"):
        return f"{host['cpu']} · {host['runner']} · {host['logical_cpus']} visible CPUs"
    return host["cpu"]


def table(data):
    host = data["host"]
    yield f"## {host['system']} {host['machine']} · {processor(host)}"
    yield ""
    yield (
        f"{data['runs']} timed runs after {data['warmups']} warm-up(s). "
        "Times are median ± MAD in ms. Lower is better."
    )
    yield ""
    yield f"Lyren `{data['lyren'][:12]}` · Blood {data['blood_compiler']} · Apps `{data['revision'][:12]}`"
    fields = ["Case", "Lyren", "Blood", "Reference", "Blood / Lyren"]
    if data["candidate"]:
        fields += ["Candidate", "Lyren / candidate"]
        yield f" · Candidate `{data['candidate'][:12]}`"
    if data.get("baseline"):
        fields += ["Previous apps", "Previous / current"]
        yield f" · Previous apps `{data['baseline'][:12]}`"
    yield ""
    yield " | ".join(fields)
    yield " | ".join(["---", *(["---:"] * (len(fields) - 1))])
    for row in data["cases"]:
        timings = row["timings"]

        cells = [
            f"`{row['tool']}/{row['name']}`",
            time_cell(timings["lyren"]),
            time_cell(timings["blood"]),
            f"{row['rival']} {time_cell(timings['rival'])}",
            f"{ms(timings['blood']) / ms(timings['lyren']):.2f}×",
        ]
        if data["candidate"]:
            cells.extend(
                [
                    time_cell(timings["candidate"]),
                    f"{ms(timings['lyren']) / ms(timings['candidate']):.2f}×",
                ]
            )
        if data.get("baseline"):
            cells.extend(
                [
                    time_cell(timings["baseline"]),
                    f"{ms(timings['baseline']) / ms(timings['lyren']):.2f}×",
                ]
            )
        yield " | ".join(cells)
    yield ""
    yield "Ratios above 1 favour the denominator."


def svg(data):
    host = data["host"]
    height = 179 + 49 * len(data["cases"])
    yield (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="1040" height="{height}" '
        f'viewBox="0 0 1040 {height}" role="img" aria-labelledby="title desc">'
    )
    title = "Apple silicon · macOS" if host["system"] == "Darwin" else "Linux · x86-64"
    yield f'<title id="title">{title} CLI benchmark medians</title>'
    yield '<desc id="desc">Milliseconds per invocation. Each row has its own scale. Shorter is faster.</desc>'
    yield '<rect width="100%" height="100%" fill="#fff" rx="12"/>'
    yield '<g font-family="system-ui, sans-serif" fill="#172033" font-size="15">'

    def label(x, y, value, attrs=""):
        return f'<text x="{x}" y="{y}" {attrs}>{escape(str(value))}</text>'

    yield label(24, 36, title, 'font-size="23" font-weight="700"')
    yield label(
        1016,
        35,
        f"{data['created'][:10]} · {data['revision'][:10]}",
        'text-anchor="end"',
    )
    yield label(
        24,
        62,
        f"{host['cpu']}  ·  {data['runs']} runs  ·  median ms  ·  shorter is faster  ·  scale varies by row",
    )
    yield label(
        24,
        87,
        f"Lyren {data['lyren'][:12]}  ·  Blood {data['blood_compiler']} / {data['blood_apps'][:10]}",
    )
    yield '<rect y="100" width="1040" height="32" fill="#edf2f7"/>'
    yield label(24, 121, "Command / workload", 'font-weight="600"')
    for x, (role, colour) in zip((677, 774, 880), COLOURS.items(), strict=True):
        name = "Reference" if role == "rival" else role.title()
        yield label(
            x, 121, name, f'fill="{colour}" text-anchor="end" font-weight="700"'
        )
    yield label(904, 121, "Reference CLI", 'font-weight="600"')
    for i, row in enumerate(data["cases"]):
        y = 132 + i * 49
        if i % 2:
            yield f'<rect y="{y}" width="1040" height="49" fill="#f6f8fb"/>'
        timings = row["timings"]
        maximum = max(ms(s) for s in timings.values())
        yield label(24, y + 30, row["tool"], 'font-weight="700"')
        yield label(79, y + 30, row["name"])
        for j, (role, colour) in enumerate(COLOURS.items()):
            width = 333 * ms(timings[role]) / maximum
            yield f'<rect x="252" y="{y + 9 + 11 * j}" width="{width:.2f}" height="8" rx="2" fill="{colour}"/>'
            value = f"{ms(timings[role]):.3f}"
            yield label(
                (677, 774, 880)[j],
                y + 30,
                value,
                f'fill="{colour}" text-anchor="end" font-family="monospace"',
            )
        yield label(904, y + 30, row["rival"])
    yield label(
        24,
        height - 16,
        "Raw samples, commands and median absolute deviations are in the JSON report.",
    )
    yield "</g></svg>"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("report", type=Path)
    parser.add_argument("--platform", required=True, choices=HOSTS)
    parser.add_argument("--revision", required=True)
    parser.add_argument("--candidate")
    parser.add_argument("--baseline")
    parser.add_argument("--publish", type=Path)
    args = parser.parse_args()
    data = json.loads(args.report.read_text())
    validate(data, args.platform, args.revision, args.candidate, args.baseline)
    if args.publish:
        if args.candidate or args.baseline:
            parser.error("comparison results cannot update the published benchmarks")
        args.publish.mkdir(exist_ok=True, parents=True)
        for suffix, lines in [("md", table(data)), ("svg", svg(data))]:
            (args.publish / f"{args.platform}.{suffix}").write_text(
                "\n".join(lines) + "\n"
            )
        (args.publish / f"{args.platform}.json").write_text(
            json.dumps(data, indent=2) + "\n"
        )
    else:
        print("\n".join(table(data)))


if __name__ == "__main__":
    main()
