# lyren-apps

[![CLI benchmarks](https://github.com/ubugeeei-prod/lyren-apps/actions/workflows/bench.yml/badge.svg)](https://github.com/ubugeeei-prod/lyren-apps/actions/workflows/bench.yml)

Ten native [Lyren](https://github.com/ubugeeei-prod/lyren) commands run 27 single-worker workloads from the [Blood CLI suite](vendor/blood/apps/bdev/bench/cli/cases.blood). Each command runs on files or standard input. The benchmark checks the output of every process before accepting its time.

## Try it

Use Nix with flakes enabled on x86-64 Linux or Apple silicon macOS. On macOS install the Xcode Command Line Tools for the system linker.

```sh
nix run .#build -- wc jq
printf 'one two\n' | .work/bin/lwc -w
printf '%s\n' '{"level":"info"}' | .work/bin/ljq -r .level
```

Omit the command names to build the full set. The binaries have an `l` prefix to keep them separate from system tools. Each guide describes the supported options and limits.

| Command | Workloads | Blood | Reference |
| --- | --- | --- | --- |
| [lawk](apps/awk) | Sum a TSV column and count CSV errors | bawk2 | gawk |
| [ldiff](apps/diff) | Unified diff of two 50,000-line files | bdiff | GNU diff |
| [ldu](apps/du) | Apparent bytes per directory and for the whole tree | bdu | GNU du |
| [lfd](apps/fd) | Find files by extension and name | bfd | fd |
| [lgrep](apps/grep) | Count log matches, match a regular expression and search a tree | bgrep | ripgrep |
| [lhash](apps/hash) | SHA-256 on a log or batch and BLAKE3 on a log | bhash | sha256sum, b3sum |
| [ljq](apps/jq) | Extract, select and project JSON or NDJSON | bjq | jq |
| [lsed](apps/sed) | Substitute, delete, filter and apply multiple rules | bsed | GNU sed |
| [lsort](apps/sort) | Lexical, numeric, unique and reverse sorts | bsort | GNU sort |
| [lwc](apps/wc) | Count lines, C-locale characters and words | bwc | GNU wc |

## Latest verified benchmarks

[**Explore the interactive results**](https://ubugeeei-prod.github.io/lyren-apps/) to switch platforms, filter commands and inspect the exact arguments, sample variation and raw measurements. The [language suites](https://ubugeeei-prod.github.io/blood-benchmarks/) cover kernels and library workloads.

The [`benchmarks` branch](https://github.com/ubugeeei-prod/lyren-apps/tree/benchmarks) holds the latest successful run and its history. CI publishes both platforms together. While a new run is pending or if it fails, the previous results stay visible. Each report names the source commit it measured.

Each row uses its own scale. **Shorter bars mean lower median wall time.** Compare implementations on the same row and runner. The two machines have different CPUs and filesystems. Shared runners add noise, particularly for short processes. The tables include the median absolute deviation (MAD). Each JSON file includes the commands, binary digests, input manifest, output checks, running order and individual samples.

### Linux · x86-64

[Table](https://github.com/ubugeeei-prod/lyren-apps/blob/benchmarks/linux-x86_64.md) · [Samples](https://raw.githubusercontent.com/ubugeeei-prod/lyren-apps/benchmarks/linux-x86_64.json)

![Linux CLI benchmark medians](https://raw.githubusercontent.com/ubugeeei-prod/lyren-apps/benchmarks/linux-x86_64.svg)

### macOS · Apple silicon

[Table](https://github.com/ubugeeei-prod/lyren-apps/blob/benchmarks/darwin-arm64.md) · [Samples](https://raw.githubusercontent.com/ubugeeei-prod/lyren-apps/benchmarks/darwin-arm64.json)

![macOS CLI benchmark medians](https://raw.githubusercontent.com/ubugeeei-prod/lyren-apps/benchmarks/darwin-arm64.svg)

## Reproduce a comparison

Use [Blacksmith CI](BENCHMARKS.md) to time a branch, compare runner sizes or check the repository's pull request settings. For output checks and independent reproduction, use the same Nix commands as the runners.

```sh
nix run .#check
nix run .#verify
nix run .#bench -- wc grep --runs 12 --output .work/search.json
nix run .#bench -- --output .work/results.json
```

`verify` runs the selected apps' tests and the output checks without collecting timings. `bench` also takes one warm-up and six timed samples by default. Use `--warmups` and `--runs` to increase them. A full run builds both sets of tools in a temporary directory.

The [Nix lock](flake.lock) pins the Lyren and Blood sources. The Lyren revision includes [the runtime fix for repeated filesystem lookups](https://github.com/ubugeeei-prod/lyren/pull/5451) and [native rotate instructions for complementary shifts](https://github.com/ubugeeei-prod/lyren/pull/5763). The [package definition](package.nix) pins Blood 0.0.26 release binaries by SHA-256.

With an existing nixpkgs package set, use `apps = pkgs.callPackage ./package.nix { };` directly. It builds `lyren-apps-verify` and exposes `apps.build`, `apps.bench`, `apps.check`, `apps.render`, `apps.compiler` and `apps.blood`. This uses the same locked sources without requiring flakes. Pass `revision` for a known checkout. Unlabelled local runs use `dirty` and cannot be published.

Use [Run workflow](https://github.com/ubugeeei-prod/lyren-apps/actions/workflows/bench.yml) to rerun both systems. Supply a full 64-digit `ubugeeei-prod/lyren` commit in **candidate** to build a second Lyren compiler and time it alongside the pinned one. Locally, pass `--compare-lyr /path/to/lyr --compare-revision REVISION` to `bench`. Both compilers must pass the same tests. Candidate and pull request results stay in the job summaries and downloadable artifacts. Only a successful run of both systems and the checks on the current `main` revision can update the charts.

### What the clock includes

1. [Generate](bench/corpus.py) Blood's `cli-suite-corpus-v3` and check the [manifest](bench/corpus.json) before and after the suite. It covers eight files and the names and contents of 10,000 files in the directory tree.
2. Run the [commands](bench/cases.py) with `LC_ALL=C`, a single worker and the Blood grep cache disabled. Require the expected exit status, empty stderr and the [pinned output](bench/expected.json) from the reference Blood apps. The unified diff returns 1 when files differ. Directory listings use sorted, length-prefixed lines to allow traversal order to vary while retaining duplicates and final newlines.
3. [Time](bench/measure.py) process creation through exit, including reading the input and writing stdout to a temporary file. Hashing, warm-ups, compilation and generating inputs are outside the timed samples. Rotate and reverse the execution order between rounds. Check output again after every warm-up and sample.
4. Show every measured case, including slower results. Lyren, Blood and the reference command must all match. Any discrepancy fails the run.

The scope is the single-worker CLI suite. Multi-worker grep and allocated blocks (`du -sk`) need capabilities outside the current ports. These tools implement the documented subsets of their respective command languages.

In the C locale a character is one byte. For `wc -m` on the non-empty regular log file, `lwc` checks that it can open the file and uses its recorded size. Use the line and word cases to compare scanning throughput.

## Blood source and licences

[The complete Blood apps tree](vendor/blood/apps) was copied from [anomalyco/blood at 3f40e349e167](https://github.com/anomalyco/blood/tree/3f40e349e167a8a4a0abe419c70c60bb938cefe0/apps). The build checks its file contents and executable bits against that revision and builds from the copy. Blood's original [MIT licence](vendor/blood/LICENSE), [third-party notices](vendor/blood/THIRD-PARTY-NOTICES.md) and [Unicode licence](vendor/blood/UNICODE-LICENSE.txt) accompany it unchanged. They apply to the corresponding upstream material.

The separate [bcow 0.1.0 reference](vendor/bcow) comes from
[vilmerfrost/bcow at aa6dc9384a54](https://github.com/vilmerfrost/bcow/tree/aa6dc9384a54d14578baeac2a9197cfb1d3430e1).
It preserves the package manifest, README, complete source tree and
[original MIT licence](vendor/bcow/LICENSE) from the bcow contributors.
`nix run .#check` checks both copies against their locked upstream sources.
bcow is a library with a C11 bridge for native copy-on-write operations.
It has no CLI workload and contributes no timing or score.
