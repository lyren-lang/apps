# lsort

Sort LF-delimited byte records from standard input or one file in C-locale
order. Each output record ends with LF, including a final input record that
had no terminator. Empty input produces no output. CR, NUL and non-UTF-8
bytes are ordinary record content.

```sh
lyr build apps/sort/main.lyr --out .work/bin/lsort
printf '10\n2\n02\n' | .work/bin/lsort -nu
.work/bin/lsort --parallel=1 -r -- records.txt
```

- Use `-` or omit the file for standard input. Use `--` before a name
  starting with a dash.
- `-n` compares decimal prefixes exactly. It skips spaces and tabs, accepts
  an optional minus and a decimal point, and treats missing numbers as zero.
  A plus sign or exponent has no special meaning. Whole records break ties.
- `-u` keeps the first input record for each distinct key. Combined with
  `-n`, this suppresses the whole-record tie-break.
- `-r` reverses the order. Short flags can be combined.
- `--help` prints usage. Argument, I/O and arena allocation errors return 2.

The sort is single-threaded and accepts only `--parallel=1`. A stable radix
sort partitions record offsets by byte, skipping common prefixes. Small
groups and deep partitions use stable merge sort. Numeric keys use a
saturating integer prefix with exact decimal comparisons for ties.

The input, two record tables and buffered output must fit a 512 MiB arena.
Capacity growth and the longest record affect the usable input size.
There is no disk spill, multi-file merge, locale collation or field selection.
