"""Time one process. Compare its entire output outside the clock."""

import hashlib
import os
import statistics
import subprocess
import tempfile
import time

ENV = {
    "LC_ALL": "C",
    "LANG": "C",
    "BLOOD_THREADS": "1",
    "RAYON_NUM_THREADS": "1",
    "BGREP_NO_CACHE": "1",
}


def output_key(output, sort):
    size = output.tell()
    output.seek(0)
    if sort:
        # Preserve duplicates, CRs, empty lines and the presence of a final LF.
        rows = sorted(output)
        checksum = hashlib.sha256()
        for row in rows:
            checksum.update(len(row).to_bytes(8, "big"))
            checksum.update(row)
    else:
        checksum = hashlib.file_digest(output, "sha256")
    return {"bytes": size, "sha256": checksum.hexdigest()}


def execute(case, root, exe, role):
    argv = [exe, *case.argv(role)]
    env = {**ENV, "HOME": str(root.parent), "PATH": os.environ["PATH"]}
    with tempfile.TemporaryFile(dir=root.parent) as output:
        start = time.perf_counter_ns()
        proc = subprocess.run(
            argv,
            cwd=root,
            env=env,
            stdin=subprocess.DEVNULL,
            stdout=output,
            stderr=subprocess.PIPE,
            timeout=180,
            check=False,
        )
        elapsed = time.perf_counter_ns() - start
        if proc.returncode != case.status or proc.stderr:
            raise RuntimeError(
                f"{role} {case.name} exited {proc.returncode}, expected {case.status}: "
                f"{proc.stderr[:500]!r}"
            )
        return elapsed, output_key(output, case.sorted_lines)


def summary(samples):
    middle = statistics.median(samples)
    mad = statistics.median(abs(x - middle) for x in samples)
    return {"samples_ns": samples, "median_ns": middle, "mad_ns": mad}


def measure(case, root, binaries, expected, runs, warmups):
    row = {
        "tool": case.tool,
        "name": case.name,
        "rival": case.rival,
        "status": case.status,
        "order": "sorted" if case.sorted_lines else "exact",
        "commands": {
            role: [exe.name, *case.argv(role)] for role, exe in binaries.items()
        },
        "output": expected,
        "excluded": {},
        "rounds": [],
        "timings": {},
    }
    active = {}
    for role, exe in binaries.items():
        _, key = execute(case, root, exe, role)
        if key != expected:
            # GNU du includes each directory's own st_size. Blood counts the leaves.
            if case.tool == "du" and role == "rival":
                row["excluded"][role] = {
                    "reason": "different apparent size",
                    "output": key,
                }
                continue
            raise ValueError(f"{case.name} {role} returned {key}, expected {expected}")
        active[role] = exe

    if not runs:
        return row
    samples = {key: [] for key in active}
    for i in range(-warmups, runs):
        order = list(active)
        shift = (i // 2) % len(order)
        order = order[shift:] + order[:shift]
        if i % 2:
            order.reverse()
        if i >= 0:
            row["rounds"].append(order)
        for role in order:
            elapsed, key = execute(case, root, active[role], role)
            if key != expected:
                raise ValueError(
                    f"{case.name} {role} changed output in round {i}: {key}"
                )
            if i >= 0:
                samples[role].append(elapsed)
    row["timings"] = {key: summary(values) for key, values in samples.items()}
    return row
