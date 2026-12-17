# R325 · One test worker observed each of five state faults

**Retain the worker evidence. Revise the comparison.** Every original,
fault and restoration produced the expected events and agreed with
the plain test outcome. The judge knew which outcome to expect. This
trial cannot establish how to judge an unseen candidate.

Written and executed 2026-12-17. Live calls 20:10:06–20:11:52 UTC.
[Group 243](../../../.kiro/task_243_handover.md) covers B.1–3, C.1–3
and D.2 in the [gate](../../../.kiro/specs/unified-language-support/prototype-gate.md#worker-evidence).
Owner approval was for isolated runtime instrumentation only.

## H-ULS-243 and method

[Protocol](uls-witness/protocol.md) at 1357e4b8. [Worker probes](uls-witness/README.md)
at 1b59232f, compiled probes at 1c64bbcb after transfer. Use the
same five R322 slices and tests. A changed plain outcome, mixed worker
or accepted substitution defeats the hypothesis. Retain the expected
inputs, build hashes, loaded files, executing test, call sequence and
exit under one attempt. Recheck the Python candidate from the R321
bundle in a clean clone. Keep the suite and focused regression separate.

## Results

All existing slices passed on the fault. Each focused regression
failed by assertion in both plain and observed modes. Each original
and independent restoration passed. The [archive](uls-witness/records.tar.xz)
preserves the other xdist worker's collection events separately.

| Target | Observed sequence at the focused test |
| --- | --- |
| Python | Both workers loaded the test. One entered it. The constructor called want_bytes from signer.py:71 before load. The call at serializer.py:336 saw bad bytes after the cursor reached 3 or stayed 0. BadSignature retained that position. |
| TypeScript | The emitted test loaded rng without invoking it. v4 set 64 then 128. RangeError exposed those bytes to the caller on the original and zeroes on the copy fault. |
| JavaScript | The same two writes preceded TypeError. The caller saw the same contrast. The module hook preserved pre-edit and transformed digests and insertion points. |
| Java | The five single-character reads ended at EOF with position 5 or 4 before the caught IOException. No array read occurred. Loaded class resources matched the build. |
| Rust | The call inside assert_eq! reached Mode with eight input bytes. A three-bit overflow followed a one-bit or zero-bit write. The test confirmed DataTooLong. The process named its executable and test thread. |

Both alternate-path tests and changed TypeScript emit passed their
assertions. The runner refused all three for located input differences.
All five sets of seven evidence challenges refused earlier successful
results, incomplete attempts, wrong hashes or paths, changed worker,
missing call and relabeled events. The [audits](uls-witness/audit.txt)
also checked missing workers, displaced selections, the real Rust
incomplete attempt and swapped fault results. The clean Python checkout
used candidate f7001a9fc50a4fa476b1c1abae932c4ce50144b0. It did
not rerun the native guard. The swap check belongs to the research judge.

## Costs and limits

58 calls, 28 regression attempts and 47.255 summed command seconds.
One nextest setup failed because --no-run conflicts with --no-fail-fast.
[Correction](uls-witness/correction.sh) removed the latter only for
the build. No Rust test had run. The first replay launch omitted its
empty directory. Creating it allowed the second audit to match the
first. Scratch including replay reached 561,176 KiB.

612 new executable lines including setup and replay. The 12 generated
filter lines reuse R322 selection logic alongside the 54-line runner.
No new package. The observed original added 375 ms on TypeScript and
325 ms on JavaScript in these single samples. The Node hook used
the locked TypeScript parser even for JS. This is a measurement cost,
not an installed runtime requirement. Java and Rust modified disposable
source. Class resources and post-run executable digests assume stable
files. The controller trusts its worker and storage. The test cases,
anchors, event schemas and expected fault sequences remain hand-written.
Neither automatic derivation, general dispatch, solver evidence nor
publication under ordinary commands was established.
