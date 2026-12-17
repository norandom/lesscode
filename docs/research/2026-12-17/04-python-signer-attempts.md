# R312 · A missing signer attempt made the successful fallback look unused

**Revise.** In itsdangerous, a serializer tried the same method on
two differently configured signers. The first raised BadSignature.
The fallback returned successfully. Removing the first call from a
copy of the trace and numbering the surviving object zero caused
the research reader to label the fallback unused. The reader kept
the overall verdict open but made a false claim about this call.
Require evidence for which configured choice ran before reporting
that another choice went unused.

- Written 2026-12-17 at 13:29 UTC. Live commands ran 13:27:30–13:27:41
  UTC. Two archive audits finished before the final adverse comparison
  at 13:28:42–13:28:43 UTC.
- H-ULS-L follows [R311](03-python-call-sites.md). Completed bounded
  comparison under [the protocol](uls-receivers/protocol.md) at 6ded41e
  and frozen programs at cab37eb. The [additional review](uls-receivers/review.md)
  at e7b93eb was exploratory. Execution stopped at the failed control.
- [Criteria 4.1–4.3, 5.1–5.4, 6.3, 8.2 and 9.5–9.7](../../../.kiro/specs/unified-language-support/requirements.md)
  inform the [proposed design](../../../.kiro/specs/unified-language-support/design.md#python-signer-attempts).
  The [gate](../../../.kiro/specs/unified-language-support/prototype-gate.md#current-disposition)
  remains at revise.

## Hypothesis and disproof

Can the declaration of unsign identify the signer that handled a
load? Reject that idea if the same method participates in different
outcomes. Test whether retaining receiver class, settings, order and
exit from each attempt in the test worker resolves the ambiguity.
Reject the proposed interpretation if a missing call looks like a
choice that was never tried. A passing test alone cannot settle it.

## Frozen comparison

See [replay and raw evidence](uls-receivers/README.md),
[input hashes](uls-receivers/inputs.sha256), [environment](uls-receivers/environment.txt)
and [program identities](uls-receivers/freeze.hash). Reuse R311's
original, extra newline, faulty, protected and repaired copies of
itsdangerous 2.2.0 with the same eight source files, pyproject.toml,
serializer tests, helper and optional cursor regression. Exclude
other suites, tools and builds. Source and test hashes matched the
prior discovery inventories before and after each suite. Reuse
the unresolved signer.unsign at serializer.py:341 and four name
matches from R311. No new discovery or static receiver inference.

Run pytest 9.1.1 with pytest-xdist 3.8.0 and two CPython 3.11.2
workers. Add [three controlled loads](uls-receivers/test_choices.py)
outside the project. They check the result or exception only.
The [plugin](uls-receivers/witness.py) records the call-phase outcome
in each worker and separately at the pytest controller. The first
suite disables tracing while keeping the plugin. For six traced
suites, inspect Serializer.loads, the configured classes at entry
and direct unsign calls from the selected use. The stream cursor
is read on entry and exit to loads when its caller is load.

The [controller](uls-receivers/study.py) joins the reports by attempt
and test ID, without hand pairing workers. It selects the first
operation in test_file and the last in the other focused tests.
The [Rust reader](uls-receivers/receiver.rs) checks receiver identities
in observed order and compares the three controlled cursor readings
with the frozen expectation. The controller checks the detailed
fixture predictions separately. Static candidates, configuration
and actual observations are different evidence.

## What ran

The [seven suites](uls-receivers/live.txt) produced 310 test outcomes
that agreed between workers and controller. The original and repeat
yielded identical selected records. In 66 selected loads there were
84 direct unsign entries. Each upstream row below ran with both
serializer fixtures in all six traced suites.

| Upstream test | What the worker observed |
| --- | --- |
| test_file | Signer called signer.py:244. Original cursors were 38 and 50. Both faulty copies left them at zero. |
| test_signer_cls | A local Other inherited the same method and used hmac instead of django-concat. |
| test_loads_unsafe | The final load entered the test-local BadUnsign at line 103. Its nested call to the parent method came from another use. |
| test_fallback_signers | Two instances of Signer ran line 244 at the same use. The SHA1 attempt raised BadSignature and the SHA256 attempt returned. |

Of the 84 entries, 66 used signer.py:244, 12 used the local override
and six used providers.py:9. The inherited Other and the helper Other
are different classes. No entry here establishes that TimestampSigner
is unreachable. The four names alone omit the inherited receiver.

On the first signed sample the reader kept the configured helper
visible despite observing only Signer. On invalid input the helper
returned 7 after the first failure. Without it, the same input raised
BadSignature. All 41 upstream tests and three added tests passed on
the faulty copy. The reader refused all three cursor differences on
each faulty copy. The extra regression failed as expected on the
protected fault and the repair passed 45 tests. The upstream cursor
observations are evidence only. The reader applied its refusal rule
only to the three added cases.

## Where the check broke

The six planned challenges returned explicit gaps with the passing
test still visible. These withheld one worker record, changed an
attempt identifier, reversed or shortened a sequence of different
classes, removed a configured choice and dropped cursor evidence
from both sides. The controller supplied the separate pytest report.
Withholding happened after capture. No worker was interrupted.

The [same-class comparison](uls-receivers/omission.json) used copies
of the upstream fallback record. With the first call removed, the
remaining ordinal one produced a sequence gap. With ordinal zero,
the reader accepted the observed sequence and identified one unused
slot. The surviving method, class and settings were unchanged.
This is how a collector assigning ordinals from observed entries
could hide a missed first call. The intact run did record both.

The [assertion failed](uls-receivers/omission.err). The reader took
the configured suffix after the number of captured calls. It did
not check the digest against the expected slot or reconcile the
BadSignature still recorded in the enclosing operation. The fixture
oracle requires both ordered digests. That knowledge is external.
Keep an unexplained slot open. Report an unobserved configured
choice separately from a demonstrated early exit.

## Cost and limits

The [recorded commands](uls-receivers/records.tar.xz) took 11.027
cumulative seconds. Each traced suite used 1.494–1.652 seconds
against five allowed. One dev build took 4.67 seconds. The 25
reader invocations include eight live, two matching audits of eight
each and one final comparison. Scratch measured 67,844 KiB with
the replay copy. Count 106 plugin lines, 16 external test lines,
76 Rust lines, 194 controller and review lines and 30 shell lines.
With 19 replay lines the total is 441 of 450. Reusing the six-line
manifest brings it to 447. The existing lock has 105 data lines.
R311's 10-line helper and pinned discovery receipts remain required.
No production callers, package versions or dependencies changed.

The study observed actual test calls but relies on selected Python
frames, trusted instrumentation, reviewed fixtures and a restricted
single-key fallback order. It does not derive all possible receivers,
prove trace completeness or bind a trace to an ordinary checked step.
No solver, mutation, publication, installed qualification, code
reduction or adoption follows.
