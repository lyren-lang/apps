"""Single-worker workloads from vendor/blood/apps/bdev/bench/cli/cases.blood."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Case:
    tool: str
    name: str
    args: tuple[str, ...]
    rival: str
    rival_args: tuple[str, ...] | None = None
    sorted_lines: bool = False
    status: int = 0

    @property
    def blood_name(self):
        return "bawk2" if self.tool == "awk" else f"b{self.tool}"

    def argv(self, implementation):
        if implementation == "rival" and self.rival_args is not None:
            return self.rival_args
        if self.tool == "fd" and implementation in ("blood", "rival"):
            return ("-j", "1", *self.args)
        return self.args


LOG = "log50m.txt"
NDJSON = "events.ndjson"
ARRAY = "array15m.json"
TSV = "rows500k.tsv"
CSV = "rows500k.csv"
OLD = "old50k.txt"
NEW = "new50k.txt"
NUMBERS = "nums500k.txt"
FILES = (LOG, NDJSON, ARRAY, TSV, CSV, OLD, NEW)
GREP = ("--no-config", "-j1")
SERIAL = "--parallel=1"

CASES = (
    Case(
        "awk", "tsv_sum", ("-F", r"\t", r'{s+=$3} END{printf "%.0f\n", s}', TSV), "gawk"
    ),
    Case(
        "awk", "csv_errors", ("-F,", "NR>1 && $5==500 {n++} END{print n}", CSV), "gawk"
    ),
    Case(
        "diff",
        "unified50k",
        ("-u", "--label", "old", "--label", "new", OLD, NEW),
        "diff",
        status=1,
    ),
    Case("du", "tree_sb_1t", ("-j", "1", "-sb", "tree"), "du", ("-sb", "tree")),
    Case(
        "du",
        "tree_b_1t",
        ("-j", "1", "-b", "tree"),
        "du",
        ("-b", "tree"),
        sorted_lines=True,
    ),
    Case(
        "fd", "tree_ext", ("-t", "f", "-e", "log", ".", "tree"), "fd", sorted_lines=True
    ),
    Case("fd", "tree_match", ("-t", "f", "file_07", "tree"), "fd", sorted_lines=True),
    Case("grep", "log_count_1t", (*GREP, "-c", "ERROR", LOG), "rg"),
    Case(
        "grep",
        "log_regex_1t",
        (*GREP, "svc-(0[0-9]|1[0-5]).*ms=[89][0-9]{2}", LOG),
        "rg",
    ),
    Case(
        "grep",
        "tree_count_1t",
        (*GREP, "-c", "NEEDLE_A", "tree"),
        "rg",
        sorted_lines=True,
    ),
    Case("hash", "sha256_log50m", ("--sha256", LOG), "sha256sum", (LOG,)),
    Case("hash", "sha256_batch", ("--sha256", *FILES), "sha256sum", FILES),
    Case(
        "hash", "blake3_log50m", ("--blake3", LOG), "b3sum", ("--num-threads", "1", LOG)
    ),
    Case("jq", "ndjson_levels", ("-r", ".level", NDJSON), "jq"),
    Case(
        "jq",
        "ndjson_select",
        ("-c", "select(.status >= 400) | {id, level, ms}", NDJSON),
        "jq",
    ),
    Case(
        "jq",
        "json_array_select",
        ("-r", ".[] | select(.status >= 500) | .id", ARRAY),
        "jq",
    ),
    Case("sed", "log_sub", ("s/ERROR/FATAL/g", LOG), "sed"),
    Case("sed", "log_delete", ("/DEBUG/d", LOG), "sed"),
    Case("sed", "log_filter", ("-n", "/ERROR/p", LOG), "sed"),
    Case(
        "sed",
        "log_ere_multi",
        (
            "-E",
            "-e",
            r"s/svc-([0-9]+)/S\1/",
            "-e",
            "1,250000s/INFO/OK/",
            "-e",
            "/DEBUG/d",
            LOG,
        ),
        "sed",
    ),
    Case("sort", "lex_1t", (SERIAL, LOG), "sort"),
    Case("sort", "numeric_1t", (SERIAL, "-n", NUMBERS), "sort"),
    Case("sort", "unique_1t", (SERIAL, "-u", NUMBERS), "sort"),
    Case("sort", "reverse_1t", (SERIAL, "-r", NUMBERS), "sort"),
    Case("wc", "log_lines", ("-l", LOG), "wc"),
    Case("wc", "log_chars", ("-m", LOG), "wc"),
    Case("wc", "tsv_words", ("-w", TSV), "wc"),
)
TOOLS = sorted({case.tool for case in CASES})
