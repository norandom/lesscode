# Replay the archived test reader

Use Linux with Docker, Bash, GNU tar, xz, coreutils and jq. Start
in this directory after checking the project storage limits. The
original local image was rust:1.98.1-bookworm with Python 3.11.
The [protocol](protocol.md) and [decisions](decisions.md) separate
the manual review from the automated comparison. No archived
project command is executed.

## Reconstruct the stream

```bash
set -euo pipefail
kit=$PWD
(cd "$kit" && sha256sum --quiet -c SHA256SUMS)
for source in ../uls-execution ../uls-selection ../uls-emit ../uls-c; do
    (cd "$source" && sha256sum --quiet -c SHA256SUMS)
done
image=sha256:93ce27a88655056a51dbdd8f5f2d7ddc071c7b0070fb288a37b5a285fc83971e
scratch=$(mktemp -d "$HOME/.cache/lesscode/uls-reader-review.XXXXXX")
cd "$scratch"
mkdir E F G saved
tar xf "$kit/../uls-execution/results.tar.xz" -C E logs
tar xf "$kit/../uls-selection/results.tar.xz" -C F logs
tar xf "$kit/../uls-emit/results.tar.xz" -C G logs
tar xf "$kit/../uls-c/inputs.tar.xz" frozen/ts
tar xf "$kit/results.tar.xz" -C saved
run_study() {
    docker run --rm --network none --cpus 2 --memory 2g \
        -u "$(id -u):$(id -g)" -v "$scratch:/trial" -v "$kit:/study:ro" \
        -w /trial "$image" python3 "/study/$1.py"
}
run_study direct > direct.txt
cmp direct.txt "$kit/direct.txt"
```

For direct inspection, judge each call from [the display](direct.txt)
before viewing the key or the [original judgments](manual.txt).
Compare source names with compiler roots, outputs, loaded digests
and V8 top-level execution in the same process, worker and interval.
Use a fresh scratch directory each time. The direct script appends
to sample.key.

```bash
run_study project > projection.txt
cmp projection.txt "$kit/projection.txt"
for part in input key sample.key overlay.json; do cmp "$part" "saved/$part"; done
jq -se 'length == 441 and all(.[];
    keys == ["anchor","build","check","coverage","end","loads","manifest","source","start","worker"])' input
if grep -Eq '([/"])(clean|list|warm|silent|stale|reset|added|fixed|old|missing|early|late|recover|restore|refused|accepted|argv|stage|result|outcome|code|verdict)([/"])' input; then
    exit 1
fi
```

## Read without the key

The [reader](read.py) receives only the projected stream and a
read-only mount of its own code. It has no project directory, case
key or scoring script. Timestamps, actual test paths, process IDs
and emitted bytes remain relevant. The reader does not use a study
lookup table. No network is needed.

```bash
read_stream() {
    timeout 60 docker run -i --rm --read-only --network none --cpus 2 --memory 2g \
        -u "$(id -u):$(id -g)" -v "$kit/read.py:/read.py:ro" \
        "$image" python3 -IB /read.py
}
read_stream < input > answer
tac input | read_stream > again
cmp answer saved/answer
cmp again saved/again
run_study score > score.txt
cmp score.txt "$kit/score.txt"
run_study publish
for part in changes.txt attempts.tsv calls.tsv sample.tsv; do cmp "$part" "$kit/$part"; done
```

[The archive](results.tar.xz) retains the shuffled input, both
outputs, the sample key, the row keys and the native overlay.
For a row in input, read the corresponding line in key and answer.
The second output is reversed. Keys without native metadata are
altered copies. [The scorer](score.py) attaches labels only after
both outputs exist. [The sample](sample.tsv) and [all calls](calls.tsv)
point into the extracted logs. E, F and G mean R305, R306 and R307.
Inspect the original loader, V8 and compiler records for exceptions.

The [attempt table](attempts.tsv) reports original native verdicts,
candidate void status, fresh and reused candidate classification
counts, findings by side and candidate test command exits. Counts
include retries and mutation launches. A gap called coverage means
the load and execution observations could not be reconciled, which
includes missing loader evidence. An agreement covers the executed
test files alone. A failing assertion can coexist with agreement.
[The adverse rows](changes.txt) report independent gaps even when
a contradiction survives. [Times](times.txt) are UTC container start
and return times for the two original orders, including startup.
After replay check ownership, mounts and open files before removing
only the allocated scratch directory.
