# Replay the ordinary workflow study

Read the [freeze and amendments](protocol.md) first. Use a new directory
under the Linux storage gate. Stay outside any existing Git worktree.
Use the same [B inputs and outputs](../uls-b/README.md). No language
toolchain or native engine is needed for an archive audit.

## Offline audit

From this directory with the original Docker image available locally,
run the following. The image ID corresponds to rust:1.98.1-bookworm.
The audit reads the command records, direct comparisons, Git bundles,
verdicts and native receipts. It does not rerun tests.

```bash
set -eu
kit=$PWD
sha256sum --quiet -c SHA256SUMS
scratch=$(mktemp -d "$HOME/.cache/lesscode/uls-c-replay.XXXXXX")
cd "$scratch"
image=sha256:93ce27a88655056a51dbdd8f5f2d7ddc071c7b0070fb288a37b5a285fc83971e
run_trial() {
    docker run --rm --network none --cpus 6 --memory 6g \
        -u "$(id -u):$(id -g)" -v "$PWD:/trial" -v "$kit:/kit:ro" \
        -w /trial "$image" "$@"
}
tar xf "$kit/../uls-b/sources.tar.xz"
tar xf "$kit/../uls-b/runs.tar.xz"
tar xf "$kit/inputs.tar.xz"
sha256sum --quiet -c "$kit/inputs.sha256"
tar xf "$kit/receipts.tar.xz"
run_trial python3 /kit/audit.py
```

The [direct cut](direct.tar.xz) stores the first 62 calls before planning.
To audit those alone substitute direct.tar.xz for receipts.tar.xz in a
fresh extraction and add `direct` after audit.py. The final archive
includes those calls. Each receipts/language/log line gives
key, UTC start and end, exit, working directory and arguments. Read
KEY.out and KEY.err together. Under native/KEY are changed top-level
work receipts and configurations, including worker retries and reuse.
A stage directory contains the .kiro snapshot. Git bundles carry the
history of each disposable main branch. The results are local only.
The work directories themselves are disposable. The archived worker
logs supplement the excerpts in each run receipt. A later invocation
can replace a log at the same path.

## Fresh execution

Use a second empty directory. Repeat the input extraction and verification
above through inputs.sha256. To regenerate frozen/ instead, supply the
verified Java archive from [A](../uls-a/README.md), extracting it under
full/java with its leading directory stripped. Run
`run_trial python3 /kit/prepare.py` before verifying. Only the added
TokenMatchers source needs full/java. Preserve all licence files.
Use A for revisions and the pinned core, B for Node and the npm archives.
Extract A inputs to supply corpus/ts/package-lock.json for
`bash "$kit/../uls-b/fetch.sh"`. Populate the remaining inputs as follows.

- Supply tools/core from the frozen A binary, tools/node from Linux x64
  Node 24.22.1 and tools/cargo-nextest 0.9.143 from the repository
  installer. Copy /opt/java/openjdk to tools/openjdk from Temurin
  21.0.13.1 image a23dfdaf46f0fed2a5332565fe504fc02cfe0149ca68f6a58722ab96020cf68d.
- Put the four jars in tools/jars from Maven Central. Use the versions
  in [tools.sha256](tools.sha256) for commons-codec, commons-io,
  org.hamcrest/hamcrest and org.junit.platform/junit-platform-console-standalone.
  The Commons parent was org.apache.commons/commons-parent 69.
- Into tools/py install pytest 9.1.1 and pytest-xdist 3.8.0 for CPython
  3.11.2 with execnet 2.1.2, iniconfig 2.3.1, packaging 26.4, pluggy
  1.7.0 and pygments 2.21.0.
  Python wheel hashes were not frozen. The tool manifest covers the
  listed executables and artifacts, not every runtime file.

Check matching tool hashes before starting. Invoke
`run_trial python3 /kit/experiment.py LANGUAGE STAGE` using the language
keys py, ts, js, java and rs. Follow the protocol separately for each.
Run direct, then plan. After successful begin, run protect then finish
on a judged verdict. Move Java work aside before unprotected. Run
unprotected even for the unsupported control. For TS preserve the logs
in work/step-run and list emitted tests in both workers under
dist/src/test. Move session/ts/work to session/ts/old-work and invoke
clean. List the clean emitted tests before guarded. Use the archived
receipts/ts/contamination layout for both lists and the old logs. Run
guarded in all rows. Inspect each verdict before continuing.
Do not promote false acceptances or record a faulty revision. Use
`run_trial sh /kit/preserve.sh` after completion. Times, revision IDs,
worker scheduling and timeouts may vary. Record discrepancies separately.
Clean only the verified inactive disposable directory.
