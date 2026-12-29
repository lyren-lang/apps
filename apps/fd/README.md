# lfd

Search one directory tree using a regular expression on each basename.

```sh
lfd -t f -e log . logs
lfd -H -d 3 -t d '^cache$' .
lfd -e txt -e md 'chapter[0-9]+'
```

With no pattern, every name matches. The default root is the current
directory. An explicit `.` keeps the `./` prefix. Paths print one per line
in traversal order, with a trailing slash for directories.

- `-t` / `--type` accepts `f` (file), `d` (dir or directory) and `l` (symlink).
- `-e` / `--extension` matches a dotted suffix ignoring ASCII case. The
  leading dot is optional in the argument. A name needs a stem before
  the suffix. Repeat either filter to include alternatives within it.
- `-d` / `--max-depth` takes an unsigned 32-bit integer. Children are at
  depth one. Zero checks the root and emits nothing.
- `-H` / `--hidden` includes dot entries and their descendants.
  `--no-hidden` restores the default.

Lyren's standard regex engine compiles the pattern once in a 4 MB arena.
Matching ignores ASCII case unless the pattern contains an ASCII capital.
The regex syntax and smart-case detection can differ from bfd. Paths must
be UTF-8. The walk never descends through links found within the tree.
An explicit root must resolve to a directory. The search follows a link
at the root and rejects a named pipe without waiting for a writer.

This subset does not process ignore files, follow discovered links, match
full paths, combine short flags or search multiple roots. Use `--help` for
supported options. A completed search exits 0 even without matches.
I/O failures stop the search with status 1. Invalid arguments and malformed
expressions exit 2.

The walk resolves type filters once per search and prepares a path prefix
once per directory. It builds full paths only for metadata lookups, queued
directories and output. One buffer spans the search. It flushes after
a complete line takes the buffer to 64 KiB or more, before a metadata
lookup and at the end of the walk. If a directory read fails, the
command writes any pending matches before reporting the error.
If allocation fails, it discards any incomplete line, writes the
completed matches and propagates the allocation failure.
