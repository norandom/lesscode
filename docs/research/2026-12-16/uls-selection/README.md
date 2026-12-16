# Replay the test selection comparison

Read the [limits](limits.md), [protocol](protocol.md) and
[decisions](decisions.md). Use a new directory under the Linux
storage gate. The original image was rust:1.98.1-bookworm. The
offline audit uses Python 3.11 with assertions and the retained
archives. It does not execute the archived program.

## Offline verification

Run from this directory. The old runner, C source and Git inputs
are verified separately. R305 supplies the hook, watcher and tool
pins unchanged.

```bash
set -eu
kit=$PWD
prior=$(realpath ../uls-execution)
sha256sum --quiet -c SHA256SUMS
for source in ../uls-a ../uls-c "$prior"; do
    (cd "$source" && sha256sum --quiet -c SHA256SUMS)
done
scratch=$(mktemp -d "$HOME/.cache/lesscode/uls-selection-review.XXXXXX")
cd "$scratch"
image=sha256:93ce27a88655056a51dbdd8f5f2d7ddc071c7b0070fb288a37b5a285fc83971e
run_trial() {
    docker run --rm --network none --cpus 6 --memory 6g \
        -u "$(id -u):$(id -g)" -v "$PWD:/trial" -v "$PWD/kit:/kit:ro" \
        -v "$kit:/study:ro" -v "$prior:/prior:ro" -w /trial "$image" "$@"
}
prepare_inputs() {
    tar xf "$kit/../uls-c/receipts.tar.xz" receipts/ts
    tar xf "$kit/../uls-c/inputs.tar.xz" frozen/ts
    cp "$kit/../uls-c/runner.sh" old.sh
    sha256sum --quiet -c "$kit/inputs.sha256"
    mkdir kit
    cp "$prior/hook.mjs" "$kit"/*.sh "$kit/study.py" kit/
}
prepare_inputs
tar xf "$kit/results.tar.xz"
run_trial python3 /study/audit.py > audit.txt
cmp audit.txt "$kit/audit.txt"
```

The [audit output](audit.txt) gives policy, arm, native verdict,
candidate test population, total wrapped test commands, those with
a different v4 emit, reused candidate mutations and elapsed check
seconds. Direct substitution results follow the native rows. See the
[raw archive](results.tar.xz) for the four truth builds, direct cases,
interventions, prior audit failures and command logs.

Each logs/STAGE/log line gives key, exit, UTC start and end in Unix
nanoseconds, working directory and arguments. Read KEY.out and KEY.err
together. Native stages retain their input manifests, both run receipts,
configurations, seed or withheld files as applicable, the prior verdict
where present and a fresh .kiro snapshot. Each timestamp directory is
one observed invocation with streams, a file digest inventory, and
loader and V8 reports if Node started. Only the invoked workers are
retained as records. Superseded compiler outputs are disposable.

## Fresh execution

Use the definitions above in a second empty scratch directory.
Supply Linux x64 Node 24.22.1 and A's frozen core 2.5.1 under tools
as node and core respectively. Use the same image and lock inputs
as [R305](../uls-execution/README.md).

```bash
prepare_inputs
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
run_trial python3 /kit/study.py truth
for policy in clean list; do
    run_trial python3 /kit/study.py "plain-$policy-normal"
done
for policy in clean list; do
    for arm in warm silent stale added fixed; do
        run_trial python3 /kit/study.py "$policy-$arm"
    done
done
```

Review each result against the schedule. Keep the same work directories,
and run one stage at a time because they share the current stage label.
A refusal is expected on added. Check the original source restoration
before moving on. The file from the earlier refused check in C is
already committed in the fixed revision. The controller checks that
the new verdict was written and names the actual revision.

For each pair of direct controls inspect logs/plain-POLICY-ARM.
Stop to diagnose a silent omission before continuing independent
controls. Do not retry a semantic result. For the worker checks inspect
logs/POLICY-ARM. The audit accepts one or more stage names as filters.

```bash
for policy in clean list; do
    run_trial python3 /kit/study.py "plain-$policy-missing"
done
```

Clean passed ten when eleven were required. List exited 2 before
Node. After diagnosing the omission, check the native consequence.

```bash
for policy in clean list; do
    run_trial python3 /kit/study.py "$policy-missing"
done
run_trial python3 /study/audit.py clean-missing list-missing
```

Clean accepted the smaller population. List refused and its worker
receipts named the missing file. Now verify recovery.

```bash
for policy in clean list; do
    run_trial python3 /kit/study.py "plain-$policy-restore"
done
for policy in clean list; do
    run_trial python3 /kit/study.py "$policy-restore"
done
run_trial python3 /study/audit.py clean-restore list-restore
```

After both restored eleven passes, run the final direct controls
individually. Check the duplicate suite contents after each.
There is no native substitution stage.

```bash
run_trial python3 /kit/study.py plain-clean-substitute
run_trial python3 /kit/study.py plain-list-substitute
run_trial python3 /study/audit.py
```

Both substitutions passed twenty. The [audit](audit.py) checks for
reproduction of those counterexamples. A passing audit does not
qualify the policies. Fresh runs can differ in retry counts, worker
assignments and durations. Compare these with the corresponding
receipts. Reserve byte comparison of the audit for archived replay.

## Challenge the audit

In separate disposable copies of the archive try these changes.
The original [failure transcripts](challenges.txt) include the
corresponding assertions.

1. Withhold logs/list-added/1797452674092832625/v8/coverage-5246-1797452674347-0.json
   and audit list-added. This removes execution evidence for the
   regression process while preserving the loader event.
2. Copy truth/added/dist/src/test/failure.test.js over
   plain/clean-substitute/dist/src/test/failure.test.js and run the
   full audit. This contradicts the retained duplicate contents.

After undoing each change, the complete replay must again reproduce
audit.txt exactly. Keep the archives and remove only the allocated
disposable directories after checking ownership and active users.
