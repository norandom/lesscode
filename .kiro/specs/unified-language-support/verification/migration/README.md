# Replay migration and runtime isolation

Use the [Group C container inputs](../observed/README.md). Place an
installed candidate at /trial/final/bin/lesscode-core in a disposable
Linux mount. Keep networking disabled during project execution. Run
from /trial and set KIT to this directory inside the container.

- Unpack [R320](../../../../../docs/research/2026-12-17/uls-snapshot/results.tar.xz)
  first/ and [R300](../../../../../docs/research/2026-12-16/uls-a/inputs.tar.xz)
  corpus/ under hist/. Run `python3 "$KIT/legacy.py"`. It compares exit
  status and both output streams. [The expected results](../legacy-comparison.json)
  include historical refusals.
- Replay [R426 migration](../../../../../docs/research/2026-12-19/uls-integrated-candidate/migration.sh)
  from the checkout with F pointing to the candidate directory and Y to
  the 2026-12-18 research directory. Use the actual installed SHA-256 in
  the AFTER check and keep the original BASE check. Compare progress.json
  and decisions.json byte for byte with the R427 archive under replay/.
- Run `python3 "$KIT/isolation.py" prepare` and then use mode `intact`.
  Repeat the five checks in fresh containers over the same trial directory,
  masking one input at a time with an empty read-only file. Keep the
  reviewed plans unchanged. Each row represents a fresh set of attempts.
  Run `python3 "$KIT/structural.py" structures > structural.json` with
  the tools restored. Its child commands have an empty tool search path.
  The audit compares two matrices. The preliminary run used /trial/bin
  and /trial/isolation before the final build in /trial/final.

| Mode | Masked tool | Expected incomplete checks |
| --- | --- | --- |
| python | /trial/rt/pip/pytest/__init__.py | Python |
| javascript | /trial/rt/node | JavaScript and TypeScript |
| typescript | /trial/rt/ts/lib/tsc.js | TypeScript |
| java | /trial/rt/jdk/bin/java | Java |
| rust | /cargo/bin/cargo-nextest | Rust |

For the distribution check, verify and unpack the [six original archives](../../../../../docs/research/2026-12-18/uls-inventory/README.md)
with W set to /trial/projects. Under sources, put java-src and java-test
under one java root as main and tests. Run `python3 "$KIT/projects.py" distributions`.
Keep the distribution results separate from the small execution controls.
Neither a discovery lead nor a matching historical decision implies that a
new candidate passed qualification.
