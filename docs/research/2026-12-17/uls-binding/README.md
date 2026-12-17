# Replay the Python call comparison

Read the [protocol](protocol.md) and [oracle correction](amendment.md).
Use Bash on Linux x86-64 at the repository root with Git, jq, patch,
GNU tar, the local Docker image in [run.sh](run.sh) and the cached
crates in [lock.txt](lock.txt). Keep assertions enabled. Check free
space and use a new disposable directory under the storage limits.

## Audit without executing the specimen

The [results](results.tar.xz) include the per-arm input hashes,
commands (key, directory, argv, UTC start and end in Unix nanoseconds,
exit status), stdout and stderr. The [frozen inputs](frozen.sha256)
bind these hashes to the [earlier bundles](../uls-cursor/results.tar.xz)
and plain histories. The [adapter](observe.py) records the cases in
signed, invalid, alternate and rebound order. The [consumer](join.rs)
returns a row per case. An invalid packet aborts with exit 101.
The controller checks the reason and keeps the separate discovery
and test output. No receipt is published.

```bash
set -euo pipefail
export K=$PWD/docs/research/2026-12-17/uls-binding
export W=$(mktemp -d "$HOME/.cache/lesscode/uls-binding-review.XXXXXX")
bash "$K/restore.sh"
bash "$K/run.sh" timeout 120 cargo build --offline --locked --manifest-path probe/Cargo.toml
(cd "$W" && grep -v ' tools/core$' "$K/frozen.sha256" | sha256sum --quiet -c -)
tar xf "$K/results.tar.xz" -C "$W"
bash "$K/run.sh" timeout 20 python3 /kit/verify.py > "$W/check"
cmp "$W/check" "$K/verify.txt"
for n in 1 2; do
    bash "$K/run.sh" timeout 20 python3 study.py audit > "$W/$n"
    cmp "$W/$n" "$K/audit.txt"
done
```

The recorded audits restored fresh source copies and reused the
verified binary from the one build. The build above allows a reader
to reconstruct it. Check any tool or hash difference before use.
The byte check in [verify.py](verify.py) reads source slices using
the recorded positions independently of discovery and the consumer.

## Fresh run

Use a separate fresh directory. Repeat the first block through the
binary hash check only. Supply the verified [Group A core](../../2026-12-16/uls-a/README.md)
and the cached packages below. The digest covers Python sources
under tools/py. The setup in [restore.sh](restore.sh) already applies
the correction to a copy of the evaluator. Do not mix fresh and
archived outputs.

```bash
cp "$HOME/.cache/lesscode/uls-a-evidence/core" "$W/tools/"
uv pip install --offline --target "$W/tools/py" --python-version 3.11 --no-compile --no-deps \
    pytest==9.1.1 pytest-xdist==3.8.0 execnet==2.1.2 iniconfig==2.3.1 \
    packaging==26.4 pluggy==1.7.0 pygments==2.21.0
(cd "$W" && sha256sum --quiet -c "$K/frozen.sha256")
(cd "$W" && find tools/py -type f -name '*.py' -print0 | LC_ALL=C sort -z | xargs -0 sha256sum | sha256sum) > "$W/digest"
cmp "$W/digest" "$K/../uls-cursor/python.sha256"
bash "$K/run.sh" timeout 180 python3 -u study.py live
bash "$K/run.sh" timeout 20 python3 /kit/verify.py
```

The study originally used [execute.sh](execute.sh), which stopped at
the [first assertion](live.txt), then ran the patched controller with
a 170-second timeout for the [remaining controls](continued.txt).
The first command also checked the pinned core. The first arm was
never repeated by the correction. Expect differences in time, process
IDs, worker scheduling and pytest diagnostics. Compare decisions and
source spans. Retain the logs before cleaning the isolated build.
