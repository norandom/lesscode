# R276 · Return each prototype result to an ordinary edit

**Retain revise.** The next shared verifier experiment can answer whether
two targets use the same enforcement contract. Even if it passes, the
critical question remains whether one real edit can reach the same
decision from ordinary planning through committed guard without custom
instructions. The [proposed loop](../../../.kiro/specs/solver-guided-reduction/research-loop.md)
makes that the next decision.

Written 2026-12-15 at 07:50 CET. Completed inline design review of MIT
lesscode at 039e2f16499393e25b8e5167e212565ce6bc8ca7. No new experiments,
builds or solver runs. Dates, numbers and outcomes below refer to the
linked historical reports. Unrelated local changes were outside the review.

## Question and disproof

Can the [requirements](../../../.kiro/specs/solver-guided-reduction/requirements.md)
be used to choose the next bounded experiment and distinguish a useful
edit from readiness to implement or release? Reject the proposed rule if
it promotes a known false acceptance, allows partial results on different
specimens to close a workflow, or lets an unsuccessful scheduler strategy
block a sound bounded comparison.

## Decisions from existing evidence

| Requirement | Observation | Result of applying the loop |
| --- | --- | --- |
| §§1–3 · plan, derive, guide | [R250](../2026-12-14/09-snapshot-plan.md) tested captured planning inputs on an accounting case. [R274](../2026-12-14/33-invoker-publication.md) used external reply validation. | Keep automatic recognition, per-side derivation and agent repair open together. Recheck from one pinned plan. |
| §§4, 7 · generation and feedback | [R258](../2026-12-14/17-line-set-paired-search.md) scored 55/80 with the added observation versus 56/80 for the control. | Retain the guided control. Drop this admission change. Keep the matched strategy and crate decisions distinct. |
| §§5.1, 5.3 · lifecycle and skills | [R270](../2026-12-14/29-reply-loop-transfer.md) accepted five invalid bundles in released commands. [R273](../2026-12-14/32-rust-reply-lifecycle.md) corrected a date error in an isolated verifier. | Keep the released gap open. A passing verifier must work through the actual skill and command handoff before claiming integration. |
| §§5.2, 5.4, 6 · packaging | [R262](../2026-12-14/21-native-platform-verification.md) reproduced selected probes on Windows x64 and Intel macOS. | Preserve those results. Test the installer and installed agent workflow on each release target. |
| §§8, 10 · reduction and effects | [R268](../2026-12-14/27-stream-criterion-adoption-decision.md) lost findings on 314/441 inputs despite a smaller edit, eight green checks and a grouping UNSAT. | Refuse the edit. Keep the criterion diagnostic. Restore effect coverage and preserve the original adverse case. |
| §9 · target qualification | [R275](../2026-12-14/34-java-invoker-transfer.md) transferred publication to Java with supplied semantics. | Accept that narrow result. Keep Java derivation and ledger enforcement open. No other language or platform inherits it. |

## Next experiment and limits

Use the [gate review](../../../.kiro/specs/solver-guided-reduction/prototype-gate.md#whole-spec-review--2026-12-15)
to choose the next action. SG44 remains a proposal. A valid run would
supply one plan-defined evidence inventory per target, preserve the
distinct observers and test both boundaries with the same verifier.
A wrong-target acceptance returns to the verifier. A pass returns to
automatic planning and checking on the protected reply repair.

The review used known outcomes and did not independently verify historical
archives. It tests decision consistency only. The design is approved,
the prototype gate remains open, and production tasks remain ungenerated
and unapproved. No release, dependency or quantitative benefit follows.
