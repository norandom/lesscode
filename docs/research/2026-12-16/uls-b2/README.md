# Revised B replay

[Protocol](protocol.md) · [Native comparison](comparison.md) ·
[Fresh variants and follow-up freeze](variants.md)

## Check the archived run

From this directory, in a shell with Docker, use the same Rust image
as R300. These are isolated evidence checks. No target build is needed.

```bash
set -eu
kit=$PWD
sha256sum --quiet -c SHA256SUMS
scratch=$(mktemp -d "$HOME/.cache/lesscode/uls-consumer.XXXXXX")
cd "$scratch"
for a in consumer variants seed; do tar xf "$kit/$a.tar.xz"; done
image=sha256:93ce27a88655056a51dbdd8f5f2d7ddc071c7b0070fb288a37b5a285fc83971e
docker run --rm --network none -u "$(id -u):$(id -g)" -v "$PWD:/trial" \
  -v "$kit:/kit:ro" -w /trial "$image" python3 /kit/audit.py > checked.tsv
cmp checked.tsv "$kit/matrix.tsv"
docker run --rm --network none -u "$(id -u):$(id -g)" -v "$PWD:/trial:ro" \
  -v "$kit:/kit:ro" -w /trial "$image" python3 /kit/verify.py
```

[consumer.tar.xz](consumer.tar.xz) includes build logs and times, the
request and reply lines and hashes of both identical responses.
[variants.tar.xz](variants.tar.xz) includes exits, streams, compiler
resolution and emitted code. [seed.tar.xz](seed.tar.xz) contains all
three located responses. The lookup key for each launch is the variant
directory and command name. The audit uses Python equality to check
Rust findings. It never issues approval.

## Reproduce the experiment

Use separate fresh scratch under ~/.cache/lesscode with the project
storage gate. Export native and .kiro/vocabulary.toml via git archive
at 3f12b50. Unpack sources, static and runs from [R300](../uls-b/README.md)
and copy its inputs.sha256. Use the same frozen core as core and Node
24.22.1 as node in the scratch root. Extract corpus/ts/package-lock.json
from [A](../uls-a/inputs.tar.xz) before running the [npm fetch](../uls-b/fetch.sh).
Provide an offline Cargo registry under cargo/ with the crates in
native/Cargo.lock and their index. No dependency or hook installation.

Run each stage of [run.sh](run.sh) with the same mounts as above,
scratch writable and kit read-only, six CPUs and 6 GiB memory, working
directory /trial. Invoke sh /kit/run.sh with prepare, then compare
frozen.sha256 against the [saved list](frozen.sha256) before build,
compare and variants. Use [seed.sh](seed.sh) from /trial for the
separate line-selection follow-up. For the repeat, feed requests.jsonl
to native/target/debug/examples/consumer with timeout 30 and compare
stdout to replies.jsonl. Confirm hashes, statuses and the matrix before
cleaning only the isolated scratch and its Cargo target. A matching
toolchain and paths matter for the binary and compiler traces.
