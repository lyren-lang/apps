# Cloud benchmarks

Run development measurements on Blacksmith through GitHub Actions. Each pull request
gets its own jobs. To compare a worktree before opening a pull request, push its branch
and run the workflow on that branch. Only files in the pushed commit reach the runner.
Keep each experiment on a separate branch. Never send private inputs or credentials.

```sh
branch=$(git branch --show-current)
gh workflow run bench.yml --repo ubugeeei-prod/lyren-apps --ref "$branch"
gh run list --repo ubugeeei-prod/lyren-apps --workflow bench.yml --branch "$branch"
```

To compare an app change on one machine, specify the full commit of the earlier
apps in this repository. Use 24 runs for three complete rotations through the
four implementations. Each runner builds both app revisions with the pinned
compiler and checks both against the current tests and expected outputs. Only
Lyren source files come from the earlier commit. All tests, build flags, Blood
sources and workload definitions come from the selected branch.

```sh
gh workflow run bench.yml --repo ubugeeei-prod/lyren-apps --ref "$branch" \
  -f baseline=FULL_40_DIGIT_APPS_COMMIT -f runs=24
```

A **Previous / current** ratio above one means the branch took less time.
Use the CPU model, runner and spread reported for that job. Each runner has
its own comparison. Different jobs may run on different processors.

Use `-f candidate=FULL_64_DIGIT_COMMIT` for a compiler comparison instead.
Choose one of `baseline` and `candidate` per run.
Either comparison can include both runner sizes with `-f compare_runners=true`.
App, compiler, pull request, non-main branch and size comparison runs leave
the published measurements untouched. Normal runs of the pinned tools on `main`
publish only after verification succeeds.

| Platform | Standard | Extra runner in the comparison |
| --- | --- | --- |
| Linux x86-64, Ubuntu 24.04 | 32 vCPUs | 8 vCPUs |
| macOS 15, Apple silicon | 12 vCPUs | 6 vCPUs |

Read **Compare** in the workflow summary. The percentage is
`100 × (compact median / standard median − 1)`. Positive values mean the compact
runner took longer. Each row gives the median and median absolute deviation in
milliseconds. The summary flags differing binary hashes. The raw reports record the
runner label, CPU model and number of visible logical CPUs. CPU generation, host load
and binaries can also change, so the comparison cannot attribute a difference solely
to core count. Compare languages within one job. Repeat the same commit before
drawing conclusions from small differences.

```sh
gh run download RUN_ID --repo ubugeeei-prod/lyren-apps --pattern 'cli-*' --dir .work/run-RUN_ID
```

## Blacksmith account

GitHub Actions uses the organisation's runner integration. It needs no personal
Blacksmith credentials. To inspect the runner catalogue, use the pinned CLI from
either checkout. Sign in once for both repositories and all their worktrees.

```sh
nix run .#blacksmith -- auth login --organization ubugeeei-prod --non-interactive
nix run .#blacksmith -- auth status
nix run .#blacksmith -- runners catalog --format table
```

The CLI uses `$XDG_STATE_HOME/ubugeeei-prod/.blacksmith`, falling back to
`~/.local/state/ubugeeei-prod/.blacksmith` when the state path is absent or relative.
The directory is private to its owner. The wrapper keeps the usual home directory
for Git so that global ignore rules still apply. It never falls back to another
organisation's login.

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
