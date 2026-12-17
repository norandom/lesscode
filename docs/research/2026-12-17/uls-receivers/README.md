# Replay the signer attempts

Read the [frozen protocol](protocol.md) and [additional review](review.md).
Use Bash, Git, GNU tar, jq, sha256sum and Docker on Linux x86-64.
The [image](run.sh), cached crates for the [existing lock](../uls-binding/lock.txt)
and [R311 evidence](../uls-binding/README.md) are required. Follow the
repository storage limits. Start at the repository root.

## Archive and failed control

```bash
set -euo pipefail
export K=$PWD/docs/research/2026-12-17/uls-receivers
export B=$PWD/docs/research/2026-12-17/uls-binding
export W=$(mktemp -d "$HOME/.cache/lesscode/uls-receiver-review.XXXXXX")
(cd "$K" && sha256sum --quiet -c SHA256SUMS && sha256sum --quiet -c freeze.hash)
bash "$K/setup.sh"
bash "$K/run.sh" timeout 120 cargo build --locked --offline --manifest-path probe/Cargo.toml
(cd "$W" && sha256sum --quiet -c "$K/binary.sha256")
tar xf "$K/records.tar.xz" -C "$W"
for i in 1 2; do
    bash "$K/run.sh" timeout 20 python3 -u /kit/study.py audit > "$W/replay$i"
    cmp "$W/replay$i" "$K/live.txt"
done
rc=0
bash "$K/run.sh" timeout 20 python3 /kit/review.py > "$W/result" 2> "$W/error" || rc=$?
test "$rc" = 1 && grep -q AssertionError "$W/error"
cmp "$W/result" "$K/omission.json"
```

The study used a single [build](build.txt) and restored the archive in
a second directory using the same verified executable. The last
assertion in [review.py](review.py) must fail to reproduce the finding.
Inspect the [two outputs](omission.json) and [exception](omission.err).
The second output claims an unused fallback despite a recorded success
by that fallback. The correct result here would be an evidence gap.

The [archive](records.tar.xz) retains records/commands with one JSON
array per command giving key, arguments, working directory, environment
overrides, UTC start and end in Unix nanoseconds and exit code. The key
names the .out and .err files. ATTEMPT identifies both worker streams
(.gw0 and .gw1) and the separate pytest controller reports (.pytest).
The experiment keeps exceptions by type and records selected settings.
The [offline controller](study.py) rechecks inputs, runs the Rust
reader on archived packets and requires identical native output.
It does not rerun pytest. Reported command times are the original ones.

## Fresh comparison

Repeat the first block in a fresh directory only through binary
verification. Use uv with the cached packages and leave assertions on.

```bash
bash "$K/packages.sh"
bash "$K/run.sh" timeout 180 python3 -u /kit/study.py live
```

Expect differences in process times, worker assignment and diagnostics.
Inspect any mismatch in outcomes, paths or identities. Save the records
before removing the disposable project copies and isolated build.
