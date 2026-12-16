# Replay the executed file study

Read the [limits](limits.md), [schedule](protocol.md) and
[decisions](decisions.md). Use a new directory under the storage
gate. Everything below runs in a disposable tree. The original
Docker image was rust:1.98.1-bookworm. The offline audit needs
Python 3.11 with assertions and the committed archives.

## Offline verification

Run from this directory. The old runner is needed only for a fresh
execution. Its digest is included in the input check.

```bash
set -eu
kit=$PWD
sha256sum --quiet -c SHA256SUMS
for source in ../uls-a ../uls-c ../uls-d; do
    (cd "$source" && sha256sum --quiet -c SHA256SUMS)
done
scratch=$(mktemp -d "$HOME/.cache/lesscode/uls-execution-review.XXXXXX")
cd "$scratch"
image=sha256:93ce27a88655056a51dbdd8f5f2d7ddc071c7b0070fb288a37b5a285fc83971e
run_trial() {
    docker run --rm --network none --cpus 6 --memory 6g \
        -u "$(id -u):$(id -g)" -v "$PWD:/trial" -v "$kit:/kit:ro" \
        -w /trial "$image" "$@"
}
prepare_inputs() {
    tar xf "$kit/../uls-c/receipts.tar.xz" receipts/ts
    tar xf "$kit/../uls-c/inputs.tar.xz" frozen/ts
    tar xf "$kit/../uls-d/results.tar.xz" arms/base arms/missing
    cp "$kit/../uls-c/runner.sh" old.sh
    sha256sum --quiet -c "$kit/inputs.sha256"
}
prepare_inputs
tar xf "$kit/results.tar.xz"
run_trial python3 /kit/audit.py > audit.txt
cmp audit.txt "$kit/audit.txt"
```

The [archive](results.tar.xz) retains logs, direct build trees,
the two additional CLI trees and the first audit failure. Each
logs/STAGE/log line gives key, exit, UTC start and end in Unix
nanoseconds, working directory and arguments. Read KEY.out and KEY.err
together. Native stages retain their input copy manifests, configs,
run receipts and .kiro snapshots. Each timestamp directory holds one
wrapped invocation with its command, file digests, output, loader events
and raw V8 reports. Join processes within a call. A process ID alone
can recur. The native work path also recurs across attempts.

To replay the two offline challenges separately, use disposable
extractions. Remove the coverage file named on the first line of
[withdrawal.txt](withdrawal.txt), ignoring the verify/ prefix. In
the [other extraction](substitution.txt) replace the changed handler's
digest in the named load.jsonl with the base digest in [audit.txt](audit.txt).
The audit must stop on each damaged copy. Reverting both recovered
the identical result. These are checks of the offline audit only.

## Fresh execution

Use the shell definitions above and change into a second empty scratch
directory. Supply the verified Linux binaries at tools/core and tools/node
as in [D](../uls-d/README.md). Prepare the inputs there and extract the
three compiler archives from A's package lock using B's fetch script.

```bash
prepare_inputs
tar xf "$kit/../uls-a/inputs.tar.xz" corpus/ts/package-lock.json
bash "$kit/../uls-b/fetch.sh"
sha256sum --quiet -c "$kit/tools.sha256"
mkdir -p session/ts
git clone --quiet -b main receipts/ts/unprotected.bundle session/ts/unprotected
run_trial python3 /kit/study.py direct
run_trial python3 /kit/study.py clean
```

Verify the control results before continuing. Inspect each subsequent
stage separately as recorded in the decisions. Do not record the faulty
revision. No stage may overlap another because the workers and current
stage label are reused.

```bash
run_trial python3 /kit/study.py silent
run_trial python3 /kit/study.py stale
run_trial python3 /kit/study.py reset
run_trial python3 /kit/study.py modules
run_trial python3 /kit/audit.py
```

Compare with [the recorded result](audit.txt). Worker scheduling or
build failures can change the number of calls. Investigate discrepancies
before drawing conclusions. Preserve failed attempts. Remove only
verified inactive disposable paths.
