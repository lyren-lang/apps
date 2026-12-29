# ljq

Run a pipeline on UTF-8 JSON or newline-delimited JSON. With no files, or
with a file named `-`, ljq reads standard input. Each result ends in a newline.

```sh
ljq -r '.user.name' events.ndjson
ljq -c 'select(.latency > 2.5) | {id, latency}' events.ndjson
printf '%s\n' '[{"n":5},{"n":7}]' | ljq '.[] | select(.n >= 6) | .n'
ljq '.groups[0].rows[] | .name' report.json
```

- `-r` or `--raw-output` writes strings without JSON quoting.
- `-c` or `--compact-output` removes indentation. Combine as `-rc` or `-cr`.
- Use `.` for identity, dot-separated ASCII letters, digits and underscores
  for fields, and unsigned bracket indices for arrays. Missing values yield
  null. A trailing `[]` visits each array element in order.
- `select(PATH OP NUMBER)` supports `==`, `!=`, `<`, `<=`, `>` and `>=`.
  Null and booleans sort before numbers, and strings and containers after.
  Whole numbers compare as signed 64-bit integers where possible. Mixed
  comparisons use double precision.
- End a pipeline with `{key, other}` to project distinct fields in that order.

This is a subset of jq. It omits quoted paths, object iteration, expressions
and computed projection fields. Each input is held in memory. ljq tries a
single document first, then processes non-blank lines individually.
Duplicate input keys and nesting beyond 128 levels are
rejected. Errors can follow output from earlier records.

For a single field or a projection after optional single-field selections,
ljq tries to read a complete object directly from the input, both for a
single document and for each line of a stream. It checks every field and
stores byte offsets in a reusable table. Every lookup checks the
name and whether the slot belongs to the current record. Escapes, nested
values, possible duplicate keys and numbers outside the simple integer
case send the document or line to the standard JSON decoder. A later line
can use the table again.

When `.[]` is followed by the single-field or projection pipeline above,
the direct scan checks the closing bracket and trailing whitespace before
writing any result. Once a page of output is full, it continues validation
and remembers where to resume rendering. A failed scan discards the
pending page before trying the standard decoder. The standard decoder
evaluates elements in order, so a later type error can follow earlier
output.
