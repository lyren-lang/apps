# lwc

Count the bytes, words and lines in files or a stream using C locale rules.

```sh
lwc -l server.log
lwc -w table.tsv
lwc -cmL file another
printf 'one two\n' | lwc
```

With no flags the columns are lines, words and bytes. Select columns with
`-l`, `-w`, `-m`, `-c` and `-L` in any combination. The long forms are
`--lines`, `--words`, `--chars`, `--bytes` and `--max-line-length`.
Multiple operands add a total line. Longest line lengths combine by maximum.

Lines count LF bytes, including consecutive ones. Words are runs of bytes
outside ASCII whitespace. Each byte counts as one character, even in UTF-8
input. Printable ASCII advances one column, tabs advance to an eight-column
stop, and LF, CR and form feed reset the column. An unterminated line
contributes to the maximum.

Options precede files. A single dash reads stdin until `--`, after which it
names a file. Data is read in blocks of up to 64 KiB. For a byte or character
count alone a non-empty regular file is measured by its recorded size,
so use a pipe when working with virtual files or files changing during a read.
An unreadable operand sets status 1. Invalid options set status 2.

The line and word counters scan four groups of eight bytes at a time. Each
byte contributes at most one hit, so adding the four groups before summing
their hits cannot carry into a neighbouring byte. The last byte's word
state passes to the next group, the short tail and the next read.

For word counts, each byte's high bit records whether it belongs to a word.
Testing the seven low bits for space and for the range from tab to carriage
return leaves the original high bit free to mark all non-ASCII bytes as word
characters. Combining each mask with the previous byte's state leaves one hit
for each run, including runs that span two reads.

For line counts, XOR with LF maps a match to zero. On an ASCII block
adding 127 to each byte sets its high bit exactly when it was non-zero.
If any byte has its high bit set, the counter masks it before adding,
then restores that bit so high bytes still count as non-matches.
