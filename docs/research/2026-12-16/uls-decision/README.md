# Decision replay

[Protocol](protocol.md) · [Fresh launches](fresh.md) ·
[Decision matrix](matrix.tsv) · [Study](../13-decisions-with-open-obligations.md)

## Read the evidence without rebuilding

In [the launch archive](fresh.tar.xz), each fresh directory holds
one scheduled ID, times, process status and both streams. The
[decision archive](decisions.tar.xz) contains all request and answer
lines and the two matching output digests. The second copy is omitted.
The case name identifies the selected arm followed by any damage to
the gap or concrete receipt. Each answer includes individual checks.
The solver label comes from the private combiner under study. No
solver ran. Only the research example saw these messages.

From this directory use Docker, the same Rust image as R300 and new
scratch under the project storage limits. The offline audit uses Python
in the image. Verify the prior kits first.

```bash
set -eu
kit=$PWD
for directory in . ../uls-b ../uls-b2; do
    (cd "$directory" && sha256sum --quiet -c SHA256SUMS)
done
scratch=$(mktemp -d "$HOME/.cache/lesscode/uls-decision.XXXXXX")
cd "$scratch"
tar xf "$kit/fresh.tar.xz"
tar xf "$kit/decisions.tar.xz"
tar xf "$kit/../uls-b/runs.tar.xz"
cp "$kit/../uls-b2/sites.json" .
sha256sum --quiet -c decisions.sha256
grep '  answers.jsonl' repeat.sha256 | sha256sum --quiet -c -
image=sha256:93ce27a88655056a51dbdd8f5f2d7ddc071c7b0070fb288a37b5a285fc83971e
docker run --rm --network none -u "$(id -u):$(id -g)" -v "$PWD:/trial:ro" \
    -v "$kit:/kit:ro" -w /trial "$image" python3 /kit/audit.py > checked.tsv
cmp checked.tsv "$kit/matrix.tsv"
```

This replay succeeded. In a separate extraction, replacing each reviewed
refusal in answers.jsonl with not_judged made the [audit](audit.py)
fail at the [refusal check](negative.log). That exercise deliberately
bypassed the checksum check to test the semantic assertions alone.

## Rebuild or rerun

Use another empty scratch directory. Follow [B preparation](../uls-b/README.md)
through verification of the 717 inputs, including the tool and dependency
archives. Copy that kit as kit-b/ and its inputs.sha256 to scratch.
Unpack results/ from B's runs.tar.xz. Extract requests.jsonl from
[B2](../uls-b2/consumer.tar.xz) and copy its sites.json. Use the same
two image identities and commands recorded in [launch.sh](launch.sh).

Export native and .kiro/vocabulary.toml at 399695f via git archive.
Populate cargo/registry with the offline index and locked crates.
Run the following inside the Rust image from /trial with scratch mounted
writable there and this kit mounted read-only at /kit. Use the same
Docker flags as the audit with six CPUs and 6 GiB memory.

```bash
sh /kit/prepare.sh
cmp build.sha256 /kit/build.sha256
cd native
HOME=/trial CARGO_HOME=/trial/cargo CARGO_INCREMENTAL=0 CARGO_PROFILE_DEV_DEBUG=0 \
    timeout 600 cargo +1.98.1 build --locked --offline --example decision -j 6
```

For exact replay of the controller use the archived fresh/ tree and
schedule. Verify /kit/freeze in /trial. For new executions generate
a **new** schedule with `sh "$kit/schedule.sh" > schedule` and record its
hash instead of reusing the historical IDs. Launch from the host scratch
root with `bash "$kit/launch.sh"`. Back inside the Rust container in /trial
run the following. Preserve the fresh timestamps and hashes separately.

```bash
python3 /kit/messages.py > decisions.jsonl
for name in answers repeat; do
    timeout 30 native/target/debug/examples/decision < decisions.jsonl > "$name.jsonl"
done
cmp answers.jsonl repeat.jsonl
python3 /kit/audit.py > checked.tsv
cmp checked.tsv /kit/matrix.tsv
```

Keep historical evidence intact. Clean only the owned isolated target
and scratch after checking for active users.
