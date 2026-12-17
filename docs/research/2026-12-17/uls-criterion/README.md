# Replay the ordinary criterion study

Read the [frozen protocol](protocol.md). Use Bash, Git, GNU tar,
sha256sum and the pinned [Linux container](../uls-receivers/run.sh).
Use the repository root and fresh disposable directories within the
storage limits. Every fixture is an isolated local main history.
The two publication challenges branch from the same unrecorded
repair evidence commit in separate clones. No upstream writes.

## Offline audit

```bash
set -euo pipefail
export K=$PWD/docs/research/2026-12-17/uls-criterion
export C=$PWD/docs/research/2026-12-17/uls-cursor
export P=$PWD/docs/research/2026-12-17/uls-receivers
export W=$(mktemp -d "$HOME/.cache/lesscode/uls-criterion-review.XXXXXX")
(cd "$K" && sha256sum --quiet -c SHA256SUMS && sha256sum --quiet -c freeze.hash)
bash "$K/prepare.sh"
bash "$K/kit.sh"
run_fixture() { K="$W/kit" bash "$P/run.sh" "$@"; }
run_fixture python3 -B /kit/fixtures.py > "$W/heads"
cmp "$W/heads" "$K/heads.txt"
(cd "$W" && sha256sum --quiet -c "$K/frozen.sha256")
tar xf "$K/records.tar.xz" -C "$W"
cp "$K/audit.py" "$W/"
for i in 1 2; do
    run_fixture env PYTHONPATH=/kit timeout 15 python3 -Bu audit.py > "$W/audit$i"
    cmp "$W/audit$i" "$K/audit.txt"
done
```

[Setup](kit.sh) verifies the frozen [Group A binary](../../2026-12-16/uls-a/README.md).
The offline audit needs only the Python and Git files. If the binary
is unavailable, replace the kit.sh line with the following and omit
only the tools/core row from the frozen.sha256 check.

```bash
mkdir "$W/kit"
cp "$K"/{fixtures,study,cursor}.py "$W/kit/"
cp docs/research/2026-12-16/uls-{b/observe.py,c/runner.sh} "$W/kit/"
```

The [archive](records.tar.xz) contains records/commands with one
array per invocation giving label, directory, arguments, UTC start
and end in Unix nanoseconds and exit status. Combine LABEL.out and
LABEL.err with records/live.txt. Each check folder includes the
declaration, verdict, both run configurations and receipts, and
any criterion evidence and cursor observation. The protected folder
also includes the four first-run test logs. The bundles preserve
the exact descendant histories. The [audit](audit.py) verifies the
five checks, identifies the mismatched provisional evidence and
challenges the cursor, mutation summary and verdict digest on copies.
A successful audit reproduces the unexpected acceptance. It does
not certify that decision.

## New checks

Start in a different fresh directory. Repeat the initial block
through frozen.sha256 verification with the verified binary present.
Use uv with the pinned packages already cached.

```bash
B="$PWD/docs/research/2026-12-17/uls-binding" bash "$P/packages.sh"
bash "$K/live.sh"
```

This runs the native check, record and guard commands in the
[controller](study.py). Preserve standard output and error, plus
the protected step-run first-run logs under work/protected.
The study included these in the archive after execution. Keep
the failed final evidence decision visible. No step should be
published outside these disposable copies. Expect differences in
times, worker assignment and ledger dates. Compare outcomes, file
hashes and the actual mutations. Preserve evidence before cleanup.
