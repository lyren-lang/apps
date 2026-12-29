# lsed

A byte-oriented stream editor. Read one file, or standard input when the file
is omitted or `-`. Commands run in order on each line. By default the final
line content is printed unless a command deletes it.

```sh
lsed 's/old/new/g' notes.txt
lsed -n -e '2,5p' -e '8p' notes.txt
lsed -E -e 's/job-([0-9]+)/J\1/' -e '/cancelled/d' jobs.log
```

- Give one command as the script, or one command per `-e`. Use `-n` to
  suppress automatic printing and `-E` to enable extended captures.
- Prefix a command with a positive line number, an inclusive numeric range,
  or `/literal/` to select lines containing that literal. Line numbers start
  at one. A range ending before it starts selects just its first line.
- `p` prints the current content. `d` skips the rest of the line's commands
  and suppresses automatic printing.
- `s/old/new/` replaces the first match. Append `g` for all non-overlapping
  matches. Choose another ASCII delimiter if needed, e.g. `s#/tmp#/var#g`.
  The pattern is a non-empty literal or, with `-E`, an optional literal
  prefix followed by one greedy ASCII range capture such as `([a-z]+)`.
  The replacement accepts `&` for the match, `\1` for the capture, `\&`
  for a literal ampersand and `\\` for a backslash.

This subset excludes other regular expressions, escaped delimiters, multiple
commands within one script, in-place editing and multiple input files.
Unsupported scripts and input errors return status 2. LF separates lines.
Other bytes are preserved, including CR and an unterminated final line.

Input arrives in 64 KiB blocks. The editor checks once per stream whether
a single global literal substitution, literal deletion or quiet literal
print can search all the complete lines in a block together. The remaining
slice determines how many pairs of eight-byte words the scanner can inspect
before it switches to individual bytes. To find the start of a matching line it
skips LF-free words backwards, then checks the last word byte by byte.
The editor reads complete lines directly
from the input block until the first successful substitution. Two reusable
buffers hold partial lines and successive edits. Output is batched per
block. Commands, partial lines and expanded output must fit a 32 MiB arena.
Line numbers use 32 bits.
