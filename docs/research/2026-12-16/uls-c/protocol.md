# C1 · Ordinary step feasibility · 2026-12-16

Follow [R302](../13-decisions-with-open-obligations.md) and the
[gate](../../../../.kiro/specs/unified-language-support/prototype-gate.md).
Setup started at 19:00 UTC. Freeze before any suite or step. The five
candidate omissions came from B before this freeze. This is a feasibility
probe without a prospective cost claim for case selection.

Can the existing step refuse a wrong implementation before we supply
the missing assertion, identify the input, then protect and guard a
repair? One false acceptance stops that use of the mechanism. Inspect
the verdict and implementation before any further trial. Never record
a fault. Keep the remaining negative controls separate from adoption.
Preserve the first failure per row even if a later independent probe
succeeds. No design approval, production changes or solver submission.

## Inputs and predicted first gaps

Use [B sources](../uls-b/sources.tar.xz), original licences, reference
observations and A archive pins. Use only the files in inputs.tar.xz.
Keep all source files in each slice together. Exclude other suites,
full builds, other components and mixed qualification. The external
runner, runtimes and oracle are fixed separately from the step.
Start each sample fresh. Require byte equality with B for reference,
one added newline and exact restoration. On the fault require the same
failure line immediately before the changed read below. Compare all
other lines too. Additional differences constrain attribution.

| Case and real tests | Replacement and expected loss after failure | First question |
| --- | --- | --- |
| itsdangerous test_serializer | getvalue on bad BytesIO leaves cursor 0 instead of 3 after BadSignature | Does load offer a fault and an independent check? |
| uuid TS v4 suite | copy random bytes, undersized buffer raises RangeError, caller sees 0,0 instead of 64,128 | Can the selected module scope run and compare aliases? |
| uuid JS v4 suite | copy random bytes, frozen destination raises TypeError, same alias difference | Can JS even select a pack? |
| Commons CSV LexerTest | skip EOF increment on strict unclosed field, IOException leaves position 4 instead of 5 | Does read selection distinguish overloads and observe position? |
| qrcode inline module tests plus smoke | delay indicator on Micro(2) overflow of ABCDEFGH, DataTooLong leaves zero bits instead of one | Does the step compare the partial write? |

## Schedule and bounds

1. Run direct suites on reference, equivalent and fault. Require all
   green to claim a miss. Add one assertion file per case. Require a
   green reference, failure at that assertion on the fault and a green
   copy of the exact restoration. Inspect build and test diagnostics.
2. Run plan and, where possible, protect begin on the named function.
   Pin only the first surviving generated mutant if available. Check
   the regression alone and obtain protect result where judged. Keep
   this separate from the manual omission. No waivers.
3. In fresh Git histories check the planted change without a regression.
   Only a behavioural refusal with retained input counts. After review
   independently check the protected variant twice on refusal. Only
   after two refusals restore original bytes, check, record, guard,
   commit a newline and try both stale guard and stale record. Never
   pass synthetic results. Keep A and B ambiguity, missing prerequisites
   and shared model controls as historical evidence only.
4. Stop by 20:00 UTC. Limit trial storage to 8 GiB, six CPUs, 6 GiB
   RAM, two native workers per language, one fixed slice under 100
   files each. At most 80 direct and 90 step calls plus two setup
   corrections per affected stage with retained failures. Allow 60 s
   per call, 300 s for plan and pin, 420 s for checks, 10 s kill
   grace. Native run limits 15–45 s per command. Use the specified
   function filters, automatic caller expansion and at most 40 tokens
   growth to probe behaviour. Retain native reuse markers. No retries
   to alter a semantic outcome.
5. Seek elimination of five hand-written regression files and any
   outside comparator. Cap research harness and audit at 600 physical
   code lines including fixtures and generated helpers. Accept zero
   new production code or dependencies here. Report remaining manual
   work and unsupported paths. Require all links per target and reuse
   across targets for any positive claim. Keep 9.6 and 9.7 open.
