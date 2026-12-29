# ldiff

Compare two UTF-8 texts and print a unified patch by default. Exit 0
means identical, 1 means different and 2 indicates a usage or I/O error.

```sh
ldiff -u --label old --label new before.txt after.txt
ldiff -U 0 before.txt - < after.txt
ldiff -q before.txt after.txt
```

Unified output is the default, with three context lines. Set the count with
`-U N` or use `-q` to print only a message when the inputs differ. Repeat
`--label` or `-L` to name each side. Unlabelled headers use paths without
timestamps. Names in headers must fit on one line. Use `--` before paths
beginning with a dash. A single dash reads standard input.

For unified output, ldiff indexes line starts in the old text and checks
unchanged runs against the new text in blocks of up to eight lines.
For each edit, it records the starting byte offset in the new text, even
for a deletion. Each inserted line adds its end offset.

A Bloom filter records which old lines may be present. A separate filter
tracks possible repeats once the first one is seen. Each filter has up to
262,144 64-bit words. A fingerprint includes the line break when present.
Inserted lines must be absent from the old text. A deleted line that occurs
only once in the old text cannot match a retained line. For a possible repeat, ldiff
builds a second filter on demand to check for absence from the new text.
If all retained lines match byte for byte in order, that alignment is the
only shortest one. Collisions can only force extra checks or a fallback
to Lyren's `env.std.text.diff.unified` for ambiguous alignments.

Both inputs, the indexes and the patch must fit in memory. Comparing very different
texts can be expensive. When several shortest edits exist, Lyren can pick
different matching lines from other diff tools. Directory traversal, binary
comparison and other patch formats are outside this command's scope.
