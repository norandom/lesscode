# Original project verification

Use the approved distributions and [Group C runtime setup](../observed/README.md)
in an offline Linux compiler container. Mount this checkout read only
at /source, a disposable workspace at /trial and an empty disposable
directory at /repo. The TypeScript worker uses /repo for temporary
builds so parent packages cannot affect compiler resolution. Set HOME
to /trial and keep Python bytecode off. Use the same binary for all
five projects in a phase at /trial/final/bin/lesscode-core. The setup
is specific to these verification fixtures.

- Extract the six [input archives](../../../../../docs/research/2026-12-18/uls-inventory/README.md)
  with W=/trial/projects. Under sources, move java-src and java-test
  into java/main and java/tests. Extract the five reference inventory
  files from the [R429 archive](../../../../../docs/research/2026-12-19/uls-original-scope/results.tar.xz)
  at evidence/*/inventory.out under /trial.
- Keep the original py-case and js-case Git histories intact. Use
  js-deps and ts-deps for the original package manifests and locks.
  The JS lock is [retained here](../../../../../docs/research/2026-12-18/uls-js-original/evidence/package-lock.json).
  Use the [R430 staging script](../../../../../docs/research/2026-12-19/uls-native-route/results.tar.xz)
  from the archive to stage the pinned test dependencies before offline
  execution. Link node_modules to js-deps/node_modules under /trial.
  Include the [arrayvec lock](../../../../../docs/research/2026-12-18/uls-rust-original/evidence/Cargo.lock)
  when staging the Cargo cache. Use the repository toolchain and nextest.
- Extract frozen1/probe.py and frozen1/validators.py from [R431](../../../../../docs/research/2026-12-19/uls-worker-proof/results.tar.xz)
  under /trial/R431. These are the exact Java worker inputs. The
  TypeScript worker uses the corrected root title. The [runner](verify.py)
  verifies the frozen suite digest and checks each substitution once.
  No original-project switch is installed in Lesscode.

Run from /trial with fresh phase directories. Set phase to scope for
5.1 or binding for 5.2. The history phase includes publication and
fresh replay. Keep the earlier failed attempts separate. No phase
uses a report from another executable as its acceptance result.

```sh
kit=/source/.kiro/specs/unified-language-support/verification/original
for key in py js ts java rs
do
    python3 -B "$kit/verify.py" "$key" "$phase" || exit 1
done
python3 -B "$kit/audit.py" /trial "$phase" > "$phase.json"
```

Compare the [scope](scope.json.xz) and [binding](binding.json.xz)
reports by selections, ordered states, failure controls and test
identities. Timings, worker IDs, temporary paths, engine hashes and
new Git commits vary. The archive is evidence of the tested commands
and selected inputs. Keep the raw logs and histories for diagnosis.

[Protected histories](history.json.xz) include the fresh repair run,
negative witness controls and separate ordinary counts. Inspect invalid
and surviving mutations independently of the sentinel test.
