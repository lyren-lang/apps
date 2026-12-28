# ldu

Report apparent bytes for files and directory trees, one tab-separated size
and path per line. Use `-b` for every directory in post-order or `-sb` for
one line per operand. With no paths, scan `.`. The walk is single-threaded.

```sh
ldu -j 1 -sb src
ldu -j 1 -b src
ldu -b -s -- -file other
```

Directory entries contribute no bytes of their own. A symlink contributes
the length of its target text, including a dangling link. A trailing slash
requires a real directory. Intermediate path components are resolved by the
OS. Hard links count once per name. Lyren exposes neither inode identity nor
allocated blocks, so block modes such as `-sk` are unsupported.

The walk uses symlink metadata and never opens files to read their contents.
Names must be UTF-8. Use stable trees because a path can change between
reading a directory and inspecting one of its entries.

Usage errors exit with 2. Access errors go to stderr and leave status 1,
with any partial totals on stdout. Runtime limits can stop a scan with 3.
