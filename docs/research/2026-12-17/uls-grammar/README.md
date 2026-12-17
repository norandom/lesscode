# Replay the isolated JavaScript grammar evaluation

Use Bash in the checkout root and a fresh directory within the
[storage limits](../../../../AGENTS.md#storage-gate-for-task-groups).
The [protocol](protocol.md) and [amendment](survivor.md) specify
the controls. The offline audit uses only the [existing image](../uls-receivers/run.sh),
Python 3.11 and the archived inputs, outputs, mutants and statuses.

```bash
set -euo pipefail
export L=$PWD/docs/research/2026-12-16 K=$PWD/docs/research/2026-12-17/uls-grammar
export P=$PWD/docs/research/2026-12-17/uls-receivers
export W=$(mktemp -d "$HOME/.cache/lesscode/uls-grammar-review.XXXXXX")
for d in "$K" "$L/uls-a" "$L/uls-d"; do (cd "$d"; sha256sum --quiet -c SHA256SUMS); done
mkdir -p "$W"/{cargo/registry,kit,replay}
cp "$K/"{*.py,controls.json} "$W/kit/"
trial(){ K="$W/kit" bash "$P/run.sh" "$@"; }
for f in "$K/results" "$L/uls-a/inputs" "$L/uls-a/real"; do tar xf "$f.tar.xz" -C "$W/replay"; done
trial sh -ec 'cd replay; python3 -B /kit/audit.py' | diff -u "$K/audit.txt" -
```

For a live comparison set NODE to the absolute path of Linux x64
Node 24.22.1 and put cargo-nextest 0.9.152 on PATH. The original
R299 executable must be present in ~/.cache/lesscode/uls-a-evidence.
The offline Cargo registry needs the original locked packages.
Only preparation retrieves the verified JS archive. Resolution seeds
a separate sparse index with the pinned registry line. The exported
tree is the only one edited. The [diff](candidate.diff.xz) includes
the resulting Cargo.lock. Compare binary hashes only on the same
image, compiler, sources, caches and paths.

```bash
bash "$K/prepare.sh"
(cd "$W"; sha256sum --quiet -c "$K/inputs.sha256")
trial sh /kit/resolve.sh
trial sh /kit/build.sh
(cd "$W"; sha256sum --quiet -c "$K/candidate.sha256")
rc=0
trial sh /kit/test.sh > "$W/tests.log" 2>&1 || rc=$?
test "$rc" = 100
grep -F '12 passed, 1 failed' "$W/tests.log"
grep -F 'shipped_and_model_written_packs_are_admitted' "$W/tests.log"
trial python3 -B /kit/probe.py
trial python3 -B /kit/survivor.py
trial python3 -B /kit/audit.py | diff -u "$K/audit.txt" -
```

The [test batch](nextest.txt) is expected to be red at the
[four-pack assertion](tests.md). Keep this separate from [admission](controls.json).
Read runs/calls as label, exit, UTC start and end in seconds since
epoch, argv and working directory. Each label has .out and .err
files. The native CLI produced the structural receipts. The
[external controller](probe.py) ran the actual JS tests. The
[additional assertion](survivor.py) has its own three results.
