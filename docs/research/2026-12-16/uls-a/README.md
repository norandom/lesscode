# Replay the Group A evidence

Read the [freeze](protocol.md) and [results](../10-language-alignment-inventory.md).
Each [matrix](matrix.tsv) row maps to `out/STAGE/CASE.stdout` and
`.stderr`. Each stage's `status.jsonl` records the case, exit code,
epoch start, duration in seconds and actual argv in order. Expected codes
are defined by the protocol. A refusal has no output pack identity.
Use `out/plan.json` for roots and files, `out/population.tsv` for roles
and omitted regular members, `out/*-files` for all archive entries and
`out/files.sha256` for selected inputs. `out/core.sha256` and
`out/build-inputs.sha256` apply to every row.

## Offline verification

Copy this directory into an empty disposable Linux container directory.
Use Python 3.11 with assertions enabled. Check [SHA256SUMS](SHA256SUMS)
against the committed checkout first. This example reads stored results
only. No compiler, network, project execution or CLI run is needed.

```bash
set -eu
sha256sum --quiet -c SHA256SUMS
for archive in inputs real controls repeat; do
    tar -xJf "$archive.tar.xz"
done
python3 audit.py > verified.tsv
cmp verified.tsv matrix.tsv
```

The [input archive](inputs.tar.xz) retains only selected unmodified
third-party files with their licence notices, synthetic controls and
build and A1 records. [A2](real.tar.xz), [A3](controls.tar.xz) and
[A4](repeat.tar.xz) contain the remaining raw results. The audit checks
the frozen manifests, selected inputs, argv, diagnostic classes, receipt
fields, pack identities and exact repeats. It does not rebuild or
authenticate the historical executable. For a substitution control in
the disposable directory, replace `out/A4/py-0.stdout` with
`out/A2/ts-0.stdout`. Expect an assertion on the pack digest. Extract
`repeat.tar.xz` again to restore the control.

## Fresh execution

Use a separate empty directory. Extract only `inputs.tar.xz` with the
scripts and protocol present. Move `out/A1` aside. Optionally reproduce
the slices with `python3 prepare.py` after supplying the five checked
archives in `archives/`. Verify the input hashes before execution.
The original used an exported git tree, with no dirty inputs.

```bash
# From the Lesscode checkout, with trial pointing at disposable storage
mkdir "$trial/source"
git archive e679699f8ca70855c22f928dcbc5cb32eb693026 native .kiro/vocabulary.toml |
    tar -xf - -C "$trial/source"
```

Use rust:1.98.1-bookworm, local image ID
`sha256:93ce27a88655056a51dbdd8f5f2d7ddc071c7b0070fb288a37b5a285fc83971e`,
Linux x86_64, uid/gid 1000, networking disabled. Mount the disposable
directory at `/trial`. Seed `cargo/registry` from the local registry
index and cached crate archives matching Cargo.lock. Apply the environment
in `out/environment`. The original implicit rustup selection tried a
channel refresh and failed before compilation. `out/rustup.log` and
`out/selected` preserve the failure and installed components.

```bash
set -eu
cd /trial
export HOME=/trial CARGO_HOME=/trial/cargo CARGO_NET_OFFLINE=true
export PATH=/trial/bin:/usr/local/cargo/bin:/usr/local/bin:/usr/bin:/bin
export CARGO_PROFILE_DEV_DEBUG=0 CARGO_INCREMENTAL=0
export RUSTUP_TOOLCHAIN=1.98.1-x86_64-unknown-linux-gnu
sha256sum --quiet -c out/freeze.sha256 out/build-inputs.sha256 out/files.sha256
(cd source && sha256sum --quiet -c ../out/source.sha256)
mkdir -p bin
(cd source/native && timeout 560 cargo build --locked --offline --bin lesscode-core \
    --message-format=json-render-diagnostics > ../../fresh-build.jsonl)
cp source/native/target/debug/lesscode-core bin/core
sha256sum bin/core
sha256sum --quiet -c out/core.sha256
for stage in A1 A2 A3 A4; do
    python3 probes.py "$stage"
done
python3 audit.py > verified.tsv
cmp verified.tsv matrix.tsv
```

A changed build digest requires a new recorded identity. Preserve the
original evidence. Compare both streams for each case against the offline
copy separately. Timestamps and durations are specific to each run.
