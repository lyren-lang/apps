"""Reproduce Blood's cli-suite-corpus-v3 (vendor/blood/apps/bdev/bench/cli/corpus.blood)."""

import hashlib
import json
from pathlib import Path

MANIFEST = json.loads(Path(__file__).with_suffix(".json").read_text())


def sequence(a, b, count=500_000):
    for _ in range(count):
        a = (a * 251 + 11) % 32749
        b = (b * 241 + 7) % 32719
        yield a * 32719 + b


def generate(root):
    root.mkdir()
    words = [
        "alpha",
        "beta",
        "gamma",
        "delta",
        "epsilon",
        "zeta",
        "eta",
        "theta",
        "iota",
        "kappa",
        "lambda",
        "mu",
    ]
    levels = ["ERROR", "WARN", "DEBUG"] + ["INFO"] * 17
    with (root / "log50m.txt").open("w") as log:
        for i, r in enumerate(sequence(7, 11)):
            extra = " NEEDLE_A" if i % 997 == 0 else ""
            log.write(
                f"2026-12-10T12:{i // 60 % 60:02}:{i % 60:02}Z level={levels[r % 20]} "
                f"svc=svc-{r % 32:02} host=node-{r % 128:03} req={i:07} ms={r % 900 + 1:03} "
                f"trace={r:08x} msg={words[r % 12]}{extra}\n"
            )

    levels = ["info", "warn", "error", "debug"]
    with (
        (root / "events.ndjson").open("w") as ndjson,
        (root / "array15m.json").open("w") as arr,
    ):
        arr.write("[")
        for i, r in enumerate(sequence(23, 17, 100_000), 1):
            status = 500 if r % 10 == 0 else 404 if r % 5 == 0 else 200
            event = {
                "id": i,
                "level": levels[r % 4],
                "status": status,
                "ms": r % 900 + 1,
                "user": f"u{r % 99999:05}",
                "path": f"/api/v1/items/{r % 5000}",
                "shard": r % 64,
                "ok": status == 200,
                "message": f"request {i} completed",
            }
            line = json.dumps(event, separators=(",", ":"))
            ndjson.write(line + "\n")
            arr.write(("" if i == 1 else ",") + line)
        arr.write("]\n")

    regions = ["us-east", "us-west", "eu-west", "eu-central", "ap-south"]
    with (
        (root / "rows500k.tsv").open("w") as tsv,
        (root / "rows500k.csv").open("w") as csv,
    ):
        csv.write("id,region,bytes,ms,status\n")
        for i, r in enumerate(sequence(41, 29), 1):
            status = 500 if r % 10 == 0 else 200
            row = f"{i},{regions[r % 5]},{r % 100000},{r % 2000},{status}\n"
            tsv.write(row.replace(",", "\t"))
            csv.write(row)

    with (root / "old50k.txt").open("w") as old, (root / "new50k.txt").open("w") as new:
        for i in range(1, 50_001):
            line = f"base line {i:06} value={i * 37 % 1000}"
            old.write(line + "\n")
            if i % 97 == 0:
                new.write(line + " CHANGED\n")
            elif i % 4999:
                new.write(line + "\n")
            if i % 1000 == 0:
                new.write(f"inserted line {i:06}\n")

    with (root / "nums500k.txt").open("w") as nums:
        nums.writelines(f"{r % 100001 - 50000}\n" for r in sequence(53, 31))

    extensions = ["log"] * 4 + ["txt"] * 3 + ["blood"] * 2 + ["json"]
    for d in range(100):
        folder = root / "tree" / f"d{d:02}"
        folder.mkdir(parents=True)
        for f in range(100):
            i = d * 100 + f
            middle = " delta" if i % 37 else "\nNEEDLE_A file"
            (folder / f"file_{f:03}.{extensions[i % 10]}").write_text(
                f"alpha beta gamma{middle} {i}\n"
            )


def digest(path):
    with path.open("rb") as source:
        return hashlib.file_digest(source, "sha256").hexdigest()


def verify(root):
    for item in MANIFEST["artifacts"]:
        path = root / item["path"]
        if "files" in item:
            names = hashlib.sha256()
            contents = hashlib.sha256()
            paths = sorted(p for p in path.rglob("*") if p.is_file())
            for entry in paths:
                name = str(entry.relative_to(root)).encode()
                names.update(name + b"\n")
                contents.update(
                    name + b"\x00" + hashlib.sha256(entry.read_bytes()).digest()
                )
            actual = {
                "files": len(paths),
                "names_sha256": names.hexdigest(),
                "content_sha256": contents.hexdigest(),
            }
        else:
            actual = {"bytes": path.stat().st_size, "sha256": digest(path)}
        if any(item[key] != value for key, value in actual.items()):
            raise ValueError(f"corpus mismatch for {item['id']}: {actual}")
