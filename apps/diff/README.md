# ldiff

Compare two UTF-8 texts using Lyren's `env.std.text.diff.unified`. Exit 0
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

Both inputs and the patch must fit in memory. Comparing very different
texts can be expensive. When several shortest edits exist, Lyren can pick
different matching lines from other diff tools. Directory traversal, binary
comparison and other patch formats are outside this command's scope.
