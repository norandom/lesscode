# Selection and migration replay

Use Bash in the checkout at 85261a25 with [R320's prerequisites](../../2026-12-17/uls-snapshot/README.md).
In its first setup block set S to the absolute uls-snapshot directory,
K to this directory, and NODE to the R318 Linux executable. Use only a
fresh lesscode-owned W. Export L, G, E, S, NODE and W.

```bash
set -euo pipefail
P=$PWD/docs/research/2026-12-17/uls-receivers
trial(){ K="$W/kit" bash "$P/run.sh" "$@"; }
for kit in "$L/uls-a" "$L/uls-d" "$G" "$E" "$S"; do
  (cd "$kit"
   sha256sum --quiet -c SHA256SUMS)
done
bash "$S/setup.sh"
trial sh /kit/resolve.sh
xzcat "$S/review.diff.xz" | patch -s -p1 -d "$W/source"
(cd "$W"
 sha256sum --quiet -c "$S/build-inputs.sha256")
xzcat "$K/change.diff.xz" | patch -s -p1 -d "$W/source/native/src"
cp "$G/controls.json" "$K"/{probe.py,tests.sh} "$W/kit/"
mkdir "$W/archive"
tar xf "$S/results.tar.xz" -C "$W/archive"
trial python3 -B /kit/cases.py
trial sh /kit/build.sh
trial python3 -B /kit/probe.py
trial sh -ec 'export CARGO_HOME=/trial/local CARGO_INCREMENTAL=0 CARGO_PROFILE_DEV_DEBUG=0 RUSTUP_TOOLCHAIN=1.98.1-x86_64-unknown-linux-gnu
cargo build --manifest-path source/native/Cargo.toml --locked --offline --example toy_check -j2
sh /kit/tests.sh'
```

[Evidence](evidence.tar.xz) retains logs, both nextest runs, budget receipt
and first-trial/results. Each log line contains the case name, exit, UTC
start and end in seconds, arguments and review environment. Match stdout
and stderr by case. The first R320 case-manifest check incorrectly
requested the old executable and unused extra.py. Restoring those in
archive/core and kit and substituting the archive path in the hash check
verified every prior hash. The current inputs have separate hashes.

For CI, apply [the complete formatted patch](ci.diff.xz) to an isolated
export of 85261a25 using git apply -p2. This also registers both trial
files. Supply that directory to the [repository lane](../../../ci-validation.md)
using local-working-tree as revision. Check the exported exit codes
even when the export command itself succeeds. This version violates
the function limits. See the [revised comparison](../uls-scope-limits/protocol.md).
