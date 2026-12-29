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

The sort is single-threaded and accepts only `--parallel=1`. The line
scanner tests two groups of eight bytes for LF, in order. Lexical
comparisons read four bytes at a time within each record. Both handle
the remaining bytes individually.

A stable radix sort alternates between two record tables. It skips the common
prefix of a lexical group before counting buckets. For groups of at least
48 records, it checks whether every suffix has two bytes and the high
nibble of each byte is constant across the group. In that case the two
low nibbles form one radix digit in byte order. A short suffix or a change
in either high nibble selects the ordinary single-byte partition.

Each lexical partition stores the digit in the row's spare key field while
counting. The scatter pass uses that digit without revisiting the record's
bytes. Numeric partitions keep the full key and extract the current digit
from it in both passes.

Once the counts cover the group, the remaining buckets are empty. The
sort copies a finished group back only if it ends in the spare table.
It partitions lexical groups from 24 records and numeric groups from 48.
Stable insertion sort handles runs of fewer than 24 records. Larger runs
below the radix threshold or beyond the depth limit use merge sort.

For plain integers with a single spelling per value, lsort can keep a
count and one input slice per key. The table and the general numeric sort
share a signed prefix parser. It checks the first four bytes together and
combines four digits in pairs. Shorter prefixes and the remaining digits
use the same saturating decimal scan. Numeric order follows the table keys.
Lexical order visits decimal prefixes before their extensions, first for
negative magnitudes and then for non-negative values. It skips branches
that cannot intersect the observed range and repeats each slice as needed.
The table uses 64 to 262,144 slots according to input size. It starts with
empty slots in blocks of eight. The sign occupies zero or one byte, so
that width also gives the sign of the numeric key without a second test.
If the key range exceeds the table or a record needs decimal or tie handling, the
whole input goes through the general sort. For numeric order it uses a
saturating integer prefix and compares decimals exactly for ties.

The input, two record tables and buffered output must fit a 512 MiB arena.
The numeric count table has a separate 8 MiB arena.
Capacity growth and the longest record affect the usable input size.
There is no disk spill, multi-file merge, locale collation or field selection.
