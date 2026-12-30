"""Build from the locked compiler and a checked copy of the vendored apps."""

import json
import os
import shutil
import stat
import subprocess
import sys
from pathlib import Path

from corpus import digest

PROJECT = Path(__file__).resolve().parents[1]
TOOLCHAIN = json.loads((PROJECT / "bench" / "toolchain.json").read_text())
VENDOR = PROJECT / "vendor" / "blood"
NOTICES = ("LICENSE", "THIRD-PARTY-NOTICES.md", "UNICODE-LICENSE.txt")


def signature(path):
    mode = path.lstat().st_mode
    if not stat.S_ISREG(mode):
        raise ValueError(f"Expected a regular file: {path}")
    return digest(path), bool(mode & 0o111)


def inventory(root):
    if not stat.S_ISDIR(root.lstat().st_mode):
        raise ValueError(f"Expected a directory: {root}")
    return {
        path.relative_to(root): signature(path)
        for path in root.rglob("*")
        if not stat.S_ISDIR(path.lstat().st_mode)
    }


def verify_snapshot(source, copy, tree, files):
    expected = {name: signature(source / name) for name in map(Path, files)}
    expected.update(
        (Path(tree) / path, detail) for path, detail in inventory(source / tree).items()
    )
    actual = inventory(copy)
    for path in sorted(actual.keys() | expected.keys()):
        if actual.get(path) != expected.get(path):
            raise ValueError(
                f"vendored {copy.name}/{path} differs from the locked source"
            )


def prepare_blood(work):
    source = Path(os.environ["BLOOD_SOURCE"])
    verify_snapshot(source, VENDOR, "apps", NOTICES)

    workspace = work / "blood"
    workspace.mkdir()
    for name in ("workspace.blood", "package.blood"):
        shutil.copyfile(source / name, workspace / name)
    for name in ("std", "compiler", "pkg", "docs", "bench"):
        shutil.copytree(source / name, workspace / name, symlinks=True)
    shutil.copytree(VENDOR / "apps", workspace / "apps")
    return workspace


def blood_bins(work, cases):
    workspace = prepare_blood(work)
    cache = work / "cache"
    cache.mkdir(mode=0o700)
    env = dict(
        os.environ, BLOOD_TOOLCHAIN="local", BLOOD_CACHE_DIR=str(cache), BLOOD_JOBS="2"
    )
    bins = work / "reference"
    bins.mkdir()
    for app in sorted({case.blood_name for case in cases}):
        print(f"Building {app}", flush=True)
        subprocess.run(
            [
                os.environ["BLOOD"],
                *TOOLCHAIN["blood_build"],
                f"{app}.main",
                "-o",
                bins / app,
            ],
            cwd=workspace,
            env=env,
            check=True,
            timeout=600,
        )
    return bins


def baseline_sources(work, revision):
    """Read just the regular Lyren sources from an immutable apps commit."""
    git = [os.environ.get("LYREN_APPS_GIT", "git"), "--no-replace-objects"]
    if subprocess.check_output([*git, "cat-file", "-t", revision]) != b"commit\n":
        raise ValueError("The apps baseline must be a commit")
    entries = subprocess.check_output(
        [*git, "ls-tree", "--full-tree", "-rz", revision, "--", "apps/"]
    )
    for entry in entries.split(b"\0"):
        if not entry:
            continue
        meta, name = entry.split(b"\t", 1)
        mode, _, blob = meta.split()
        path = Path(os.fsdecode(name))
        if (
            path.parts[0] != "apps"
            or ".." in path.parts
            or mode not in (b"100644", b"100755")
        ):
            raise ValueError(f"Expected an ordinary app file: {path}")
        if path.suffix == ".lyr":
            output = work / path
            output.parent.mkdir(parents=True, exist_ok=True)
            with output.open("xb") as source:
                subprocess.run(
                    [*git, "cat-file", "blob", blob], stdout=source, check=True
                )
    return work


def lyren_bins(work, compiler, tools, project=PROJECT):
    # The compiler discovers the project and creates its cache relative to the workspace.
    work.mkdir()
    bins = work / "bin"
    bins.mkdir()
    for tool in tools:
        folder = Path("apps") / tool
        shutil.copytree(project / folder, work / folder)
        source = folder / "main.lyr"
        subprocess.run([compiler, "fmt", "--check", source], cwd=work, check=True)
        subprocess.run(
            [compiler, *TOOLCHAIN["lyren_build"], source, "--out", bins / f"l{tool}"],
            cwd=work,
            check=True,
            timeout=300,
        )
    return bins


def tests(bins, tools):
    suite = [str(PROJECT / "tests" / f"test_{tool}.py") for tool in tools]
    subprocess.run(
        [sys.executable, "-B", "-E", "-s", "-m", "unittest", *suite],
        cwd=PROJECT / "tests",
        check=True,
        timeout=300,
        env=dict(os.environ, LYREN_APPS_BIN=str(bins), LC_ALL="C"),
    )


if __name__ == "__main__":
    verify_snapshot(Path(os.environ["BLOOD_SOURCE"]), VENDOR, "apps", NOTICES)
    verify_snapshot(
        Path(os.environ["BCOW_SOURCE"]),
        PROJECT / "vendor" / "bcow",
        "src",
        ("LICENSE", "README.md", "package.blood"),
    )
