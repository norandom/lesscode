# Replay the signer generator study

Use Bash, Git, GNU patch, jq, sha256sum and Docker on Linux x86-64.
Read the [protocol](protocol.md) and [execution interventions](continuation.md).
Use the local [image](../uls-receivers/run.sh), cached crates for
the [lock](../uls-binding/lock.txt) and a fresh directory within
the repository storage limits. Start at the Lesscode root.

## Archive without project execution

```bash
set -euo pipefail
export K=$PWD/docs/research/2026-12-17/uls-yields
export P=$PWD/docs/research/2026-12-17/uls-receivers
export B=$PWD/docs/research/2026-12-17/uls-binding
export W=$(mktemp -d "$HOME/.cache/lesscode/uls-yields-review.XXXXXX")
(cd "$K" && sha256sum --quiet -c SHA256SUMS && sha256sum --quiet -c freeze.hash)
bash "$K/prepare.sh"
cp "$P/omission.json" "$W/prior/"
run_study() { K="$W/kit" bash "$P/run.sh" "$@"; }
run_study timeout 120 cargo build --locked --offline --manifest-path probe/Cargo.toml
(cd "$W" && sha256sum --quiet -c "$K/binary.sha256")
tar xf "$K/records.tar.xz" -C "$W"
(cd "$W" && sha256sum --quiet -c "$K/first.sha256" && head -4 records/commands | cmp - first.commands)
for i in 1 2; do
    run_study timeout 20 python3 -u /kit/study.py audit > "$W/replay$i"
    cmp "$W/replay$i" "$K/continued.txt"
done
```

[Preparation](prepare.sh) reconstructs the source copies and previous
evidence. The three patches apply to copies of [R312](../uls-receivers/README.md)
only. The deployed scripts and Rust sources have [fixed hashes](assembled.sha256).
Verify the executable before comparing. Both recorded audits reused
the same binary in a fresh reconstruction. No rerun of pytest is needed.

[Archived commands](records.tar.xz) use the R312 format. Each line in
records/commands lists key, arguments, working directory, environment
overrides, UTC start and end in Unix nanoseconds and exit status.
Read KEY.out and KEY.err together. Under ATTEMPT, .pytest is the
controller outcome list. The .gw0 and .gw1 files hold worker events.
The corresponding .yields files contain the separate profile records.
The plain control omits the hooks. Compare by test identity within
the attempt. Timings printed in the audits are from the live run.

Read loss.out in [challenge order](verify_flow.py). The enclosing_gap
field gives the exception consistency result alone. The gap field
identifies the first failed check in the combined reader. The prior
ordinal error takes precedence over the exception check in case one.
Absent gaps in one field do not establish completeness.

## Fresh run

Use another new directory. Repeat the first block only through binary
verification. Keep the explicit copy of omission.json. Use the same
cached Python packages as R312 with assertions enabled.

```bash
bash "$P/packages.sh"
run_study timeout 180 python3 -u /kit/study.py live
```

These instructions supply the missing input up front. The actual
[continuation](continue.sh) was necessary only for the interrupted
study. Do not mix fresh and archived results. Worker assignment,
diagnostics and elapsed times may vary. Retain the output before
cleaning the disposable build and copies.
