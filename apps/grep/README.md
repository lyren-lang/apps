# lgrep

Search UTF-8 lines in standard input, one file or a directory tree.

```sh
lgrep [--no-config] [-j1] [-c] [-F] [--] PATTERN [PATH]
lgrep -c '^(warn|error) [0-9]{3}' server.log
lgrep -F 'a.b' src
printf 'red\nblue\n' | lgrep 'e$'
```

Omit PATH or use `-` for standard input. Use `--` before a pattern starting
with a dash. Options are separate arguments. The search is single-threaded
and reads no configuration, so `-j1` and `--no-config` are accepted as defaults.

The Lyren standard regex engine supports anchors, groups, alternatives,
character classes and repetition. Use `-F` for literal text. Matching is
case-sensitive. Each matching line appears once, with an LF ending.
The scanner strips a trailing CR and accepts an unterminated last line.
With `-c`, only non-zero counts appear, one per matching file.

For regex searches, lgrep follows unique incoming byte transitions backwards
from the accepting state to look for a required suffix. If it finds a fixed
byte, it precomputes which ASCII bytes can follow it at each of the next
eight positions. When another position fixes all but at most one bit,
the scanner advances two views of the input together. Each step tests two
groups of eight positions. Once either view has fewer than 16 bytes left,
the scanner checks the remaining literal candidates one at a time. The
second check compares only the low seven bits. An alias in a UTF-8 sequence
may pass this filter, so the first non-ASCII byte still stops the scan. The
forward matcher checks every surviving candidate, including the rest of a
longer suffix. If the expression starts with a compulsory byte, matching can skip
an ASCII prefix without that byte.

For literals and fixed suffix bytes, the scanner skips complete ASCII lines
without the required byte. An exact literal hit can settle a count without
locating the start of the line. The scanner still stops at non-ASCII bytes
to validate the line, even when the pattern cannot match. Partial lines
carry over to the next read.

Directory searches prefix output with the path and a colon, in filesystem
order. They include hidden files, apply no ignore rules and skip symlinks
and special files. An explicit path must be a regular file or directory.
Invalid UTF-8 is an error. Input is streamed with a reusable scanner.
The scanner and compiled expression share a 64 MiB arena. Match counts
use 64 bits. Matching lines are written before each new read or when
the batch reaches 64 KiB. A longer line goes directly to the output
after earlier matches have been written. Runtime
text storage and stack limits also apply to large outputs and deep trees.

Exit status is 0 for a match, 1 for no match and 2 for usage, pattern or
I/O errors. Use `--help` to print the synopsis.
