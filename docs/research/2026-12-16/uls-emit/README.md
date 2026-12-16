# Replay build and execution evidence

Read the [limits](limits.md), [protocol](protocol.md) and
[decisions](decisions.md). Use a new directory under the storage
gate on Linux. Docker image rust:1.98.1-bookworm was available at
the local ID below. The offline audit uses Python 3.11 and does
not execute the archived program.

## Verify the archived results

Start here. Keep the prior kits in their original relative locations.

```bash
set -eu
kit=$PWD
prior=$(realpath ../uls-execution)
previous=$(realpath ../uls-selection)
for source in . ../uls-a ../uls-c "$prior" "$previous"; do
    (cd "$source" && sha256sum --quiet -c SHA256SUMS)
done
image=sha256:93ce27a88655056a51dbdd8f5f2d7ddc071c7b0070fb288a37b5a285fc83971e
run_trial() {
    docker run --rm --network none --cpus 6 --memory 6g \
        -u "$(id -u):$(id -g)" -v "$PWD:/trial" -v "$PWD/kit:/kit:ro" \
        -v "$kit:/study:ro" -v "$prior:/prior:ro" -v "$previous:/previous:ro" \
        -w /trial "$image" "$@"
}
prepare_inputs() {
    scratch=$(mktemp -d "$HOME/.cache/lesscode/uls-emit-replay.XXXXXX")
    cd "$scratch"
    tar xf "$kit/../uls-c/receipts.tar.xz" receipts/ts
    tar xf "$kit/../uls-c/inputs.tar.xz" frozen/ts
    cp "$kit/../uls-c/runner.sh" old.sh
    sha256sum --quiet -c "$previous/inputs.sha256"
    mkdir kit
    cp "$prior/hook.mjs" "$kit"/emit.cjs "$kit"/runner.sh \
        "$kit"/select_tests.py "$kit"/study.py kit/
}
prepare_inputs
tar xf "$kit/results.tar.xz"
run_trial python3 /study/audit.py > audit.txt
cmp audit.txt "$kit/audit.txt"
```

The [audit output](audit.txt) gives the stage, direct preflight
result, native verdict, total wrapped calls, candidate baseline
calls, fresh and reused candidate classifications and wall seconds.
Read the [archive](results.tar.xz) under logs/STAGE. Each log line
gives command key, exit code, UTC start and end in Unix nanoseconds,
working directory and arguments. Read KEY.out and KEY.err together.
The archive includes truth and plain trees. For native stages it
retains source inventories, input configurations, prior verdicts
where present, new snapshots and receipts for both sides.

Find the preflight by test start time in the native stage, or in the
stage directory for direct runs. Locate BUILD.json using the build
ID in preflight.json. For worker calls compare its digest with the
dist/.emit.json entry in call.json. That inventory predates preflight.
Compare load.jsonl with the corresponding process under v8 for
execution. Stable reports whether the two directory snapshots matched.
Blocked calls have no loader or V8 events. Changed snapshots alone
cannot identify the executed bytes.

## Fresh execution

Use the definitions above and run prepare_inputs again for a new
scratch directory. Supply the verified Linux x64 Node 24.22.1 and A's
frozen 2.5.1 core at tools/node and tools/core before fetching the
three locked archives. See [R306](../uls-selection/README.md).
The fetch step uses the network. All experimental commands run offline.

```bash
tar xf "$kit/../uls-a/inputs.tar.xz" corpus/ts/package-lock.json
bash "$kit/../uls-b/fetch.sh"
sha256sum --quiet -c "$prior/tools.sha256"
git clone --quiet -b main receipts/ts/unprotected.bundle unprotected
for pair in added:c17b36d2b5699e43c2e1c09e3e0eddafee5f1ba0 fixed:4529355d2a48aa35dc8254e4bbc174853185952e; do
    dir=${pair%:*}
    git init -q -b main "$dir"
    git -C "$dir" fetch -q "$PWD/receipts/ts/guarded.bundle" main
    git -C "$dir" switch -q -c main "${pair#*:}"
done
run_trial python3 /previous/study.py truth
stages="warm silent stale added fixed old missing early"
for stage in $stages; do
    run_trial python3 /kit/study.py "plain-$stage"
done
for stage in $stages; do
    run_trial python3 /kit/study.py "$stage"
done
run_trial python3 /study/audit.py $stages
```

Review each result against the schedule. The controller prints the
underlying command status and preserves refusals for the audit.
Run one stage at a time. The workers share the current stage label.
Do not reset work between stages or treat a reused result as fresh.

Run each late control separately. Stop to diagnose any silent
acceptance, preserve it and continue only with independent controls.

```bash
run_trial python3 /kit/study.py plain-late
```

The direct command passed twenty tests after the comparison succeeded.
Check the overwritten files against the hashes in preflight.json.

```bash
run_trial python3 /kit/study.py late
run_trial python3 /study/audit.py late
```

The native check accepted. Inspect both candidate workers. The
regression digest in the compiler record, preflight and original
directory inventory differs from the module loaded at the same path.
Verify recovery without the substitution and then with restored v4.

```bash
for stage in plain-recover plain-restore recover restore; do
    run_trial python3 /kit/study.py "$stage"
done
run_trial python3 /study/audit.py
```

A successful audit reproduces the observed counterexample. Review
the verdict separately. Build IDs, timing, mutation assignments and
retry counts can vary on fresh execution. Compare them with their own
worker receipts. Reserve exact transcript comparison for archive replay.

## Challenge the archived evidence

After offline extraction run the following in the scratch directory.

```bash
run_trial python3 /study/challenge.py > challenges.txt
cmp challenges.txt "$kit/challenges.txt"
run_trial python3 /study/audit.py > again.txt
cmp again.txt "$kit/audit.txt"
```

The [three checks](challenge.py) change separate temporary copies
of the late stage. The first changes the compiler record's bytes
without changing its JSON value. The second replaces the loader
digest for the regression with its preflight value. The third
withholds that process's V8 report. Each must fail on its own
[expected assertion](challenges.txt). Preserve the archives.
Remove only the allocated scratch directories after checking
ownership and active users.
