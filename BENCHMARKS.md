# Cloud benchmarks

Run development measurements on GitHub-hosted runners through GitHub Actions. Each pull
request gets its own jobs. To compare a worktree before opening a pull request, push its
branch and run the workflow on that branch. Only files in the pushed commit reach the
runner. Keep each experiment on a separate branch. Never send private inputs or
credentials.

```sh
branch=$(git branch --show-current)
gh workflow run bench.yml --repo lyren-lang/apps --ref "$branch"
gh run list --repo lyren-lang/apps --workflow bench.yml --branch "$branch"
```

To compare an app change on one machine, specify the full commit of the earlier
apps in this repository. Use 24 runs for three complete rotations through the
four implementations. Each runner builds both app revisions with the pinned
compiler and checks both against the current tests and expected outputs. Only
Lyren source files come from the earlier commit. All tests, build flags, Blood
sources and workload definitions come from the selected branch.

```sh
gh workflow run bench.yml --repo lyren-lang/apps --ref "$branch" \
  -f baseline=FULL_40_DIGIT_APPS_COMMIT -f runs=24
```

A **Previous / current** ratio above one means the branch took less time.
Use the CPU model, runner and spread reported for that job. Each runner has
its own comparison. Different jobs may run on different processors.

Use `-f candidate=FULL_64_DIGIT_COMMIT` for a compiler comparison instead.
Choose one of `baseline` and `candidate` per run. App, compiler, pull request
and non-main branch runs leave the published measurements untouched. Normal runs
of the pinned tools on `main` publish only after verification succeeds.

| Platform | Runner | Architecture |
| --- | --- | --- |
| Linux x86-64 | `ubuntu-24.04` | GitHub-hosted |
| macOS arm64 | `macos-15` | GitHub-hosted |

Each row gives the median and median absolute deviation in milliseconds in the
reports. Shared GitHub-hosted runners add noise; compare languages within one job
and repeat the same commit before drawing conclusions from small differences.

```sh
gh run download RUN_ID --repo lyren-lang/apps --pattern 'cli-*' --dir .work/run-RUN_ID
```

## Pull requests

[The repository settings](.github/repository.json) permit pull requests from
collaborators only and enable only **Rebase and merge**. The script checks the
GitHub repository name and immutable ID before changing the five managed fields.
It leaves other settings and branch rules alone. Run from the checkout with
Python 3 and an authenticated GitHub CLI.

```sh
python3 scripts/repository.py diff
python3 scripts/repository.py apply
```

`diff` exits with 0 for a match, 1 for drift and 2 for an error. `apply` needs
repository admin access to change settings. It skips a matching configuration and
verifies GitHub's response after an update.
