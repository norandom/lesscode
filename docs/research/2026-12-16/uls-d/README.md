# Replay Group D

Start from [limits](limits.md), the [protocol](protocol.md) and
[diagnosis](diagnosis.md). Use a new Linux scratch directory under the
repository storage limits. The original image was rust:1.98.1-bookworm.
The offline audit needs Python 3.11 with assertions and the committed
archives. It never executes the archived application.

## Offline audit

Run from this directory. The [results archive](results.tar.xz) retains
all five trees and the command records. The before-repair archive holds
the four builds, all isolated results and the first three integrations
at the decision point. The repair build preceded the fault diagnosis.
The integrated repair invocation followed it.

```bash
set -eu
kit=$PWD
sha256sum --quiet -c SHA256SUMS
(cd ../uls-a && sha256sum --quiet -c SHA256SUMS)
scratch=$(mktemp -d "$HOME/.cache/lesscode/uls-d-review.XXXXXX")
cd "$scratch"
image=sha256:93ce27a88655056a51dbdd8f5f2d7ddc071c7b0070fb288a37b5a285fc83971e
run_trial() {
    docker run --rm --network none --cpus 6 --memory 6g \
        -u "$(id -u):$(id -g)" -v "$PWD:/trial" -v "$kit:/kit:ro" \
        -w /trial "$image" "$@"
}
tar xf "$kit/inputs.tar.xz"
sha256sum --quiet -c "$kit/inputs.sha256"
tar xf "$kit/../uls-a/real.tar.xz" out/A2
tar xf "$kit/results.tar.xz"
run_trial python3 /kit/audit.py > audit.txt
cmp audit.txt "$kit/audit.txt"
```

Each runs/STAGE/log line gives key, exit code, UTC epoch start and
finish, directory, argv, trace flag and stub flag. Read KEY.stdout,
KEY.stderr and any KEY.events together. Each call used timeout with
60 seconds and five seconds kill grace. The missing stage's stub0 key
is only a syntax check. The trace uses a loader hook to insert a
receipt observation at module evaluation and a call observation before
v5. It observes stdout, an uncaught error and exit. It leaves the
emitted files unchanged. The plain and repeat invocations use no hook.
The manifest covers every file in an arm. The [audit](audit.txt) checks
the trees, the UUIDs, ordered events, command results, attempted imports
and historical comparisons. It trusts the frozen controller and logs.

In a disposable extraction, replacing pair-fault/trace3.events with
pair-base/trace3.events under runs failed the [trace check](substituted.log).
Restoring the original trace then renaming the withheld module back
under arms/missing/dist/esm failed the [tree check](restored-module.log).
Undoing both substitutions reproduced the audit. These are offline
controls. No native guard judged these archives.

## Fresh execution

Use a second new directory and the same function and kit path.
Extract inputs.tar.xz, [A inputs](../uls-a/inputs.tar.xz) and
[A results](../uls-a/real.tar.xz). The complete upstream source
archive came from the [A release pin](../uls-a/protocol.md) at
archives/ts.tgz. The selected files in frozen/base match its src and
scripts directories, package files, licence and tsconfig files.
Supply Linux x64 Node 24.22.1 at tools/node and A's retained 2.5.1
binary at tools/core. In this directory run

```bash
set -eu
bash "$kit/../uls-b/fetch.sh"
sha256sum --quiet -c "$kit/tools.sha256"
sha256sum --quiet -c "$kit/inputs.sha256"
mkdir -p bin
cp tools/core bin/core
run_trial python3 /kit/run.py build
for arm in base equivalent fault repair; do
    run_trial python3 /kit/run.py "parts-$arm"
done
for arm in base equivalent fault; do
    run_trial python3 /kit/run.py "pair-$arm"
done
```

Review the handoff and fault as in the diagnosis before continuing.
Inspect failure exits against the schedule. The launcher prints exit
codes even when a refusal is expected.

```bash
run_trial python3 /kit/run.py pair-repair
run_trial python3 /kit/run.py missing
run_trial python3 /kit/run.py native
run_trial python3 /kit/audit.py > audit.txt
cmp audit.txt "$kit/audit.txt"
```

Keep any discrepancies, account for timestamps separately and clean
only the verified inactive scratch directory. The study adds no
product build or dependency.
