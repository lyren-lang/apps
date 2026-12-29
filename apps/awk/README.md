# lawk

Run one record rule and an optional END rule over a file or standard input.
Omit the file or use `-` for stdin.

```sh
lawk -F '\t' '{bytes += $3} END {printf "%.0f\n", bytes}' rows.tsv
lawk -F, 'NR > 1 && $5 == 500 {errors++} END {print errors}' rows.csv
lawk '$2 >= 10 {print $1}' < scores
```

Records end at LF or EOF. The default separator and `-F ' '` fold runs of
spaces and tabs. Other separators are one literal byte or `\t` and preserve
empty fields. Both `-F,` and `-F ,` work. CSV quoting and regexes are unsupported.

- Compare signed decimal integers, `NR` (one-based record number) and fields
  with `== != < <= > >=`. Join comparisons with `&&` in evaluation order.
- Use one statement per block. Accumulate with `name++` or `name += operand`.
  The one accumulator starts numerically at zero and prints as empty until set.
- `print` emits the record, or one operand followed by LF. `$0` is the whole
  record. Fields retain their original bytes and missing fields print as empty.
  `printf` takes one numeric operand and a double-quoted `%d` or `%.0f` format
  with an optional trailing `\n`. END accepts either output statement and sees
  the final record. END can also run alone.

Numeric field conversion reads a signed integer prefix, defaulting to zero.
Fractions and exponents are outside this subset. Input magnitudes must fit
in 63 bits. Addition checks signed 64-bit overflow. Input is buffered in a
64 MiB arena including vector growth. Syntax, range, allocation and I/O errors
return status 2. There is no BEGIN block, string expression or multi-file mode.

Literal field lookup counts separators in one pass and returns a slice of
the record. Whitespace splitting skips runs separately. Decimal conversion
checks the prefix and final digit against the 63-bit magnitude limit before
multiplication, without dividing for each digit. An unconditional sum over
one column with a non-digit literal separator reads the field while locating
the record boundary. END still sees the complete final record.

Conversion starts in 32 bits. Once the prefix reaches 429496729, another
digit may require a wider integer. Conversion continues from that point
with the same checked 63-bit magnitude limit.
For unconditional column sums, a non-empty digit prefix below that threshold
can be added directly if the accumulator has room. Signs, leading whitespace,
large prefixes and possible overflow use the full checked field conversion
and addition path. This may read the first digits of a large field twice.
