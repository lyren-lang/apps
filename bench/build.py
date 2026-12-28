"""Build from the locked compiler and a checked copy of the vendored apps."""

import os
import shutil
import subprocess
import sys
from pathlib import Path

from corpus import digest

PROJECT = Path(__file__).resolve().parents[1]
VENDOR = PROJECT / "vendor" / "blood"
NOTICES = ("LICENSE", "THIRD-PARTY-NOTICES.md", "UNICODE-LICENSE.txt")


def inventory(root):
    return {
        path.relative_to(root): (digest(path), bool(path.stat().st_mode & 0o111))
        for path in root.rglob("*")
        if path.is_file()
    }


def prepare_blood(work):
    source = Path(os.environ["BLOOD_SOURCE"])
    if inventory(source / "apps") != inventory(VENDOR / "apps"):
        raise ValueError("vendored apps differ from the locked Blood source")
    for name in NOTICES:
        if digest(source / name) != digest(VENDOR / name):
            raise ValueError(f"vendored {name} differs from the locked Blood source")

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
                "build",
                "--release",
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


def lyren_bins(work, compiler, tools):
    # The compiler discovers the project and creates its cache relative to the workspace.
    work.mkdir()
    bins = work / "bin"
    bins.mkdir()
    for tool in tools:
        folder = Path("apps") / tool
        shutil.copytree(PROJECT / folder, work / folder)
        source = folder / "main.lyr"
        subprocess.run([compiler, "fmt", "--check", source], cwd=work, check=True)
        subprocess.run(
            [compiler, "build", source, "--out", bins / f"l{tool}"],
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
