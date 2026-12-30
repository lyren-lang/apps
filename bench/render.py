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
COLOURS = {"lyren": "#0369a1", "blood": "#be3a50", "rival": "#64748b"}
BG_TINTS = {"lyren": "#e0f2fe", "blood": "#ffe4e6", "rival": "#f1f5f9"}
ROLES = ("lyren", "blood", "rival")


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


def fastest_role(timings):
    return min(ROLES, key=lambda role: ms(timings[role]))


def role_label(role, rival):
    if role == "rival":
        return rival
    return role.title()


def scorecard(cases):
    wins = dict.fromkeys(ROLES, 0)
    beats_blood = 0
    beats_rival = 0
    for row in cases:
        timings = row["timings"]
        wins[fastest_role(timings)] += 1
        if ms(timings["lyren"]) < ms(timings["blood"]):
            beats_blood += 1
        if ms(timings["lyren"]) < ms(timings["rival"]):
            beats_rival += 1
    return wins, beats_blood, beats_rival


def table(data):
    host = data["host"]
    total = len(data["cases"])
    wins, beats_blood, beats_rival = scorecard(data["cases"])
    yield f"## {host['system']} {host['machine']} · {processor(host)}"
    yield ""
    yield (
        f"Fastest overall: **Lyren {wins['lyren']}/{total}** · "
        f"Blood {wins['blood']}/{total} · Reference {wins['rival']}/{total} "
        f"(Lyren beats Blood {beats_blood}/{total}, beats Reference {beats_rival}/{total})."
    )
    yield ""
    yield (
        f"{data['runs']} timed runs after {data['warmups']} warm-up(s). "
        "Times are median ± MAD in ms. Lower is better. Bold marks the fastest time."
    )
    yield ""
    yield f"Lyren `{data['lyren'][:12]}` · Blood {data['blood_compiler']} · Apps `{data['revision'][:12]}`"
    fields = ["Case", "Fastest", "Lyren", "Blood", "Reference", "Blood / Lyren"]
    if data["candidate"]:
        fields += ["Candidate", "Lyren / candidate"]
        yield f" · Candidate `{data['candidate'][:12]}`"
    if data.get("baseline"):
        fields += ["Previous apps", "Previous / current"]
        yield f" · Previous apps `{data['baseline'][:12]}`"
    yield ""
    yield " | ".join(fields)
    yield " | ".join(["---", "---", *(["---:"] * (len(fields) - 2))])
    for row in data["cases"]:
        timings = row["timings"]
        winner = fastest_role(timings)
        winner_name = role_label(winner, row["rival"])
        lyren_text = time_cell(timings["lyren"])
        blood_text = time_cell(timings["blood"])
        rival_text = f"{row['rival']} {time_cell(timings['rival'])}"
        if winner == "lyren":
            lyren_text = f"**{lyren_text}**"
        elif winner == "blood":
            blood_text = f"**{blood_text}**"
        else:
            rival_text = f"**{rival_text}**"
        cells = [
            f"`{row['tool']}/{row['name']}`",
            f"**{winner_name}**",
            lyren_text,
            blood_text,
            rival_text,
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
    total = len(data["cases"])
    wins, beats_blood, beats_rival = scorecard(data["cases"])
    width = 1190
    header_height = 176
    row_height = 52
    height = header_height + row_height * total + 38
    yield (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
        f'viewBox="0 0 {width} {height}" role="img" aria-labelledby="title desc">'
    )
    title = "Apple silicon · macOS" if host["system"] == "Darwin" else "Linux · x86-64"
    yield f'<title id="title">{title} CLI benchmark medians</title>'
    yield (
        '<desc id="desc">Milliseconds per invocation. Each row highlights the fastest '
        "implementation with a full-opacity bar, winner badge and bold time.</desc>"
    )
    yield f'<rect width="{width}" height="{height}" fill="#ffffff" rx="12"/>'
    yield '<g font-family="system-ui, -apple-system, sans-serif" fill="#172033" font-size="14">'

    def label(x, y, value, attrs=""):
        return f'<text x="{x}" y="{y}" {attrs}>{escape(str(value))}</text>'

    def pill(x, y, w, h, fill, stroke, text, text_fill, font_size=12):
        cx = x + w / 2
        cy = y + h / 2 + 4
        return (
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{h / 2:.1f}" '
            f'fill="{fill}" stroke="{stroke}" stroke-width="1"/>'
            f'<text x="{cx:.1f}" y="{cy:.1f}" fill="{text_fill}" font-size="{font_size}" '
            f'font-weight="700" text-anchor="middle">{escape(str(text))}</text>'
        )

    yield label(24, 36, title, 'font-size="22" font-weight="700"')
    yield label(
        width - 24,
        35,
        f"{data['created'][:10]} · {data['revision'][:10]}",
        'text-anchor="end" fill="#475569"',
    )
    yield label(
        24,
        61,
        f"{processor(host)}  ·  {data['runs']} runs  ·  median ms  ·  shorter is faster",
        'fill="#475569" font-size="13"',
    )
    yield label(
        24,
        82,
        f"Lyren {data['lyren'][:12]}  ·  Blood {data['blood_compiler']} / {data['blood_apps'][:10]}",
        'fill="#64748b" font-size="12.5"',
    )

    # Top scoreboard pills so the overall winner is visible immediately.
    yield pill(
        24,
        96,
        166,
        28,
        BG_TINTS["lyren"],
        "#7dd3fc",
        f"Fastest: Lyren {wins['lyren']}/{total}",
        COLOURS["lyren"],
        12.5,
    )
    yield pill(
        200,
        96,
        124,
        28,
        BG_TINTS["blood"],
        "#fda4af",
        f"Blood {wins['blood']}/{total}",
        COLOURS["blood"],
        12.5,
    )
    yield pill(
        334,
        96,
        136,
        28,
        BG_TINTS["rival"],
        "#cbd5e1",
        f"Reference {wins['rival']}/{total}",
        COLOURS["rival"],
        12.5,
    )
    yield pill(
        486,
        96,
        196,
        28,
        "#dcfce7",
        "#86efac",
        f"Lyren beats Blood: {beats_blood}/{total}",
        "#15803d",
        12.5,
    )
    yield pill(
        692,
        96,
        214,
        28,
        "#f0fdf4",
        "#bbf7d0",
        f"Lyren beats Ref: {beats_rival}/{total}",
        "#166534",
        12.5,
    )

    yield f'<rect y="140" width="{width}" height="34" fill="#edf2f7"/>'
    yield label(24, 162, "Command / workload", 'font-weight="600" fill="#334155"')
    yield label(
        276, 162, "Fastest", 'font-weight="600" fill="#334155" text-anchor="middle"'
    )
    yield label(
        344,
        162,
        "Median ms (per-row scale · bright = fastest)",
        'font-weight="600" fill="#334155" font-size="13"',
    )
    for x, (role, colour) in zip((784, 882, 980), COLOURS.items(), strict=True):
        name = "Reference" if role == "rival" else role.title()
        yield label(
            x, 162, name, f'fill="{colour}" text-anchor="end" font-weight="700"'
        )
    yield label(
        1056, 162, "vs Blood", 'text-anchor="end" font-weight="600" fill="#334155"'
    )
    yield label(
        1166, 162, "Ref CLI", 'text-anchor="end" font-weight="600" fill="#334155"'
    )

    bar_x = 344
    bar_max_w = 340
    time_xs = (784, 882, 980)

    for i, row in enumerate(data["cases"]):
        y = header_height + i * row_height
        if i % 2:
            yield f'<rect y="{y}" width="{width}" height="{row_height}" fill="#f8fafc"/>'
        timings = row["timings"]
        winner = fastest_role(timings)
        winner_name = role_label(winner, row["rival"])
        maximum = max(ms(timings[r]) for r in ROLES)

        yield label(24, y + 31, row["tool"], 'font-weight="700"')
        yield label(78, y + 31, row["name"], 'fill="#334155"')
        yield pill(
            228,
            y + 14,
            96,
            24,
            BG_TINTS[winner],
            COLOURS[winner],
            winner_name,
            COLOURS[winner],
            11.5,
        )

        for j, role in enumerate(ROLES):
            colour = COLOURS[role]
            val = ms(timings[role])
            is_winner = role == winner
            bar_w = max(2.0, bar_max_w * val / maximum)
            bar_h = 9 if is_winner else 7
            bar_y = y + 9 + 12 * j - (1 if is_winner else 0)
            opacity = "1" if is_winner else "0.35"
            yield (
                f'<rect x="{bar_x}" y="{bar_y}" width="{bar_w:.2f}" height="{bar_h}" '
                f'rx="2.5" fill="{colour}" opacity="{opacity}"/>'
            )
            if is_winner:
                yield (
                    f'<rect x="{time_xs[j] - 84}" y="{y + 14}" width="90" height="24" '
                    f'rx="5" fill="{BG_TINTS[role]}"/>'
                )
            weight = "700" if is_winner else "400"
            t_opacity = "1" if is_winner else "0.72"
            yield label(
                time_xs[j],
                y + 31,
                f"{val:.3f}",
                f'fill="{colour}" text-anchor="end" font-family="monospace" '
                f'font-weight="{weight}" opacity="{t_opacity}"',
            )

        ratio = ms(timings["blood"]) / ms(timings["lyren"])
        ratio_fill = "#15803d" if ratio >= 1.0 else "#b91c1c"
        ratio_weight = "700" if ratio >= 1.0 else "600"
        yield label(
            1056,
            y + 31,
            f"{ratio:.2f}×",
            f'fill="{ratio_fill}" text-anchor="end" font-family="monospace" font-weight="{ratio_weight}"',
        )
        yield label(
            1166,
            y + 31,
            row["rival"],
            'text-anchor="end" fill="#475569" font-size="13"',
        )

    yield label(
        24,
        height - 14,
        "vs Blood = Blood / Lyren (> 1.00× means Lyren is faster). Raw samples and MADs are in the JSON report.",
        'fill="#64748b" font-size="12.5"',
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
