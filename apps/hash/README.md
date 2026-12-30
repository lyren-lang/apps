# lhash

Print a lowercase 256-bit checksum, two spaces and the input name for each
file, in argument order. BLAKE3 is the default. Select SHA-256 with
`--sha256`, `-a sha256` or `--algorithm sha256`. The last selection applies
to all files. Use `--tag` for BSD-style output.

```sh
lhash --sha256 first.bin second.bin
printf abc | lhash --blake3
lhash --tag -a sha256 - input.txt
lhash --sha256 -- -
```

With no files or a single dash, lhash reads standard input. A dash after
`--` names the file `./-`. An unreadable input produces a diagnostic on
stderr and leaves later inputs to run. Invalid options and I/O errors
give status 2. Successful runs give status 0.

Both algorithms run in native Lyren. SHA-256 reads 64 KiB at a time.
It loads four words together, then rotates and masks alternating bytes
to put each word in big-endian order.
Each step consumes four schedule words and, while the schedule is
incomplete, computes the four words sixteen positions ahead. The final
sixteen rounds need no more expansion. SHA-256 appends the bit length
at EOF.

Unkeyed BLAKE3 reads up to 64 KiB plus one byte of lookahead. The extra
byte distinguishes a complete 1 KiB chunk from the last chunk, which can
itself be the root. Groups of eight complete 1 KiB chunks run together in
one eight-lane vector compressor: each lane is one chunk, the sixteen
message words are transposed per block, and the state stays in a vector
array between rounds. The remaining complete chunks and the final short
chunk use the scalar compressor, which streams a leaf's sixteen blocks
through one loop. A stack of eight-word chaining values combines pairs of
equal-sized subtrees. Only the final compression uses the root flag.

This port generates checksums only. It omits checksum-list verification,
keyed hashing and extended output. Diagnostics use Lyren's host error
messages. File names are printed literally.
