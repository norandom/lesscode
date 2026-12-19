# R416 · The native run withholds agreement on missing state

- Written 2026-12-19 at 09:41 CET. Execution 09:31:32–09:40:42 CET.
- Completed, preregistered [H-ULS-346](uls-native-producer/protocol.md)
  at 8345597b, following [R414](../2026-12-18/83-native-protection.md).
- [Group B entry](../../../.kiro/specs/unified-language-support/prototype-gate.md#production-group-gates)
  for requirements 4.1–4.2, 5.1–5.4 and 6.3.

## Decision

Proceed with B for the shared selection and observation mechanism under
reviewed, closed inputs. Both original callers ran through the same Rust
command. It kept the second declaration and withheld agreement for a
missing state even when both unmutated tests passed and the mutant died.
This adds a decision inside the native run. It gives no production task,
installation or publication credit.

## Hypothesis and falsification

R414's external reconstruction could not enforce a decision in the
command. Check whether the native producer itself can select providers
before execution, compare independently recorded states, retain a
consequential unknown and reject a missing event. One wrong provider,
accepted adverse record, absent public distinction or failed repair
would defeat this claim for the affected mechanism.

## Frozen inputs and method

Use [R406](../2026-12-18/75-original-worker-selection.md)'s two MIT
distributions, npm lock, original callers and reviewed workers and
[R409](../2026-12-18/78-missed-input-repair.md)'s added tests and divergent
providers. The selection covers one method and test per language.
R406 and R409 supply independent historical expectations for unchanged
and equivalent runs. No previous attempt identity selects a worker.
The producer sees each current configuration, declarations and test
bytes before execution. It checks worker evidence against the selected
artifacts, native mutation plan and expected sequence before returning.
No solver, sampling or new production dependency. The source is a
7e67ed28 archive excluding checkout changes.

[Reproduction](uls-native-producer/replay.sh) uses the pinned Python and
Node images recorded in the archive, pytest-xdist, AVA and locked Rust
1.98.1. Set V to an empty directory under ~/.cache/lesscode and run the
script with Bash from the repository root. The recorded execution reused
the Cargo download cache and ran the two languages concurrently in
separate offline test containers. The script uses a fresh cache and runs
them serially. For offline replay verify [SHA256SUMS](uls-native-producer/SHA256SUMS)
in that kit, extract [results](uls-native-producer/results.tar.xz)
in an empty directory and run [audit.py](uls-native-producer/audit.py)
from there with Python assertions enabled. Check inputs.txt, setup.sha256
and evaluated.sha256 for input, observer and evaluator identities.
The audit was written after the runs started. Two early reads found no
final repair receipt yet. The completed archive passed independently.

## Results

| Arm on both projects | Native result per project |
| --- | --- |
| Upstream original, protected reference, equivalent and repair | 0 each, one kill and matching ordinary states each |
| Undeclared selector, only default observed | 2, both definitions retained, choice unknown |
| Remove first state from passing test | 2, missing or out-of-order state |
| Selected alternative, fault and second fault | 3 each, two failing baselines, public difference, planned mutant 1 unexecuted |

The Python fault left cursor 0 with an empty cache instead of the
reference's advanced iterator and one cached value. The next value was
0 instead of 1. The JS fault never installed the head, despite the tail
write. AVA detected the occupancy difference with undefined payload.
Both repairs matched the original protected observations. The producer
rejected wrong provider, stale bytes, mixed attempt and reordered
events against each of 16 intact traces, 64 checks. No extra native runs
for those in-memory controls. The two missing-state commands rejected
the observation before appending a worker summary. The raw traces remain.

The archive contains 18 runs, 48 distinct project invocations and
767,609 bytes of raw files and directories on the execution filesystem.
The slowest native run took 46.55 seconds rounded up. One build and one
installation per project, nine runs per language, no apparatus corrections.
Scratch measured 785,500 KiB at completion. The kit adds 475 physical
support lines including replay and audit. No code removed or compression
claimed.

## Limits and next step

[The Rust trial](uls-native-producer/selected.rs) checks pinned test
digests, known import and receiver expressions and reviewed line positions.
The Python worker identifies a runtime frame and hashes the associated
file. The JavaScript inspector captures loaded script content. Trusted
observers, installed dependencies and the closed worker environment are
assumptions. This does not infer general visibility, derive new probes or
validate arbitrary receiver expressions. A missing selector keeps both
possibilities even when the launcher supplies a default. Only these
traces establish effects. Implement located direct binding conservatively
in 2.1, preserving gaps outside justified rules. Other language effects,
automatic extraction beyond these shapes and native refusal history need
their own evidence. The two repaired states cannot authenticate a parent
attempt for C.
