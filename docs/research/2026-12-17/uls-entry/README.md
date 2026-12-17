# Replay the JS entry selection trial

Run from the checkout root in Bash under the repository storage
limits. Use the [R318 prerequisites](../uls-grammar/README.md).
The offline comparison reads results only. Keep the two [challenge
failures](challenge.md) and the [audit correction](diagnosis.md)
visible when interpreting the [protocol](protocol.md).

```bash
set -euo pipefail
export L=$PWD/docs/research/2026-12-16 K=$PWD/docs/research/2026-12-17/uls-entry
export G=$PWD/docs/research/2026-12-17/uls-grammar P=$PWD/docs/research/2026-12-17/uls-receivers
export W=$(mktemp -d "$HOME/.cache/lesscode/uls-entry-review.XXXXXX")
for d in "$K" "$G" "$L/uls-a" "$L/uls-d"; do (cd "$d"; sha256sum --quiet -c SHA256SUMS); done
mkdir -p "$W"/{cargo/registry,kit,replay/earlier}
cp "$K"/*.py "$W/kit/"
trial(){ K="$W/kit" bash "$P/run.sh" "$@"; }
tar xf "$K/results.tar.xz" -C "$W/replay"
tar xf "$G/results.tar.xz" -C "$W/replay/earlier"
(cd "$W/replay"; grep -E ' (files|plan).json$' "$K/cases.sha256" | sha256sum --quiet -c -)
trial sh -ec 'cd replay; python3 -B /kit/audit.py' | diff -u "$K/audit.txt" -
```

For the live run set NODE to the R318 binary path used for the
input manifest. The common preparation copies it, but selection
never starts Node. Only preparation downloads the grammar archive.
The prior export uses the same native and vocabulary inputs.
The [new Rust file](entry.rs) and [wiring](wire.sh) apply only to
the isolated export. The dev build hash depends on the pinned setup.

```bash
K="$G" bash "$G/prepare.sh"
(cd "$W"; sha256sum --quiet -c "$G/inputs.sha256"
 tar xf "$L/uls-d/results.tar.xz" arms/base arms/equivalent runs/build/base.json runs/build/equivalent.json
 mv runs historical; mkdir earlier; tar xf "$G/results.tar.xz" -C earlier)
trial sh /kit/resolve.sh
bash "$K/wire.sh"
(cd "$W"; sha256sum --quiet -c "$K/build-inputs.sha256")
trial sh /kit/build.sh
trial python3 -B /kit/cases.py
(cd "$W"; sha256sum --quiet -c "$K/cases.sha256")
trial python3 -B /kit/run.py
rc=0
trial sh /kit/test.sh > "$W/tests.log" 2>&1 || rc=$?
test "$rc" = 100
grep -F '12 passed, 1 failed' "$W/tests.log"
grep -F 'shipped_and_model_written_packs_are_admitted' "$W/tests.log"
trial python3 -B /kit/challenge.py
trial python3 -B /kit/audit.py | diff -u "$K/audit.txt" -
```

The [archive](results.tar.xz) retains first, repeat and challenge.
Each log records label, exit, UTC start and end as epoch seconds,
and arguments. The first two logs omit the fixed tools/core prefix.
Match labels to .out and .err. The result trees contain the requested
output file and the allowed mutations. The challenge follows the
frozen plan and adds its own inputs afterwards. The [Rust tests](nextest.txt)
retain the known four-pack failure.
