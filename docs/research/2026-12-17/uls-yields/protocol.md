# Which signer did the generator yield?

**H-ULS-M · 2026-12-17 · group 231.** In itsdangerous a signer
failure may be caught before a fallback succeeds. [R312](../04-python-signer-attempts.md)
lost a failed call and described the successful fallback as unused.
Test the [B decision](../../../../.kiro/specs/unified-language-support/prototype-gate.md#current-disposition)
for [4.1–4.3, 5.1–5.4, 6.3, 8.2 and 9.5–9.7](../../../../.kiro/specs/unified-language-support/requirements.md).
A lacks independent JavaScript admission. C needs ordinary refusal
and repair. D lacks installed and crossing evidence. No phase change.

## Changed choice

Can the enclosing exception already in the trace detect the omission?
Compare that cheaper check with a second Python hook which observes
the producer separately. Serializer.iter_unsigners yields the primary
on line 297 and the fallback on line 309. Check the actual yield
position and settings against direct calls at line 341. Require
consistent exits and a demonstrated primary success before reporting
a configured fallback unused. A recorded count alone cannot do this.
Prefer the cheaper check if it covers the same cases. Require at
least one additional detected omission with the second hook and
no lost valid history to justify retaining its evidence.

## Frozen cases and disproof

Use Lesscode 5b78285, [these inputs](inputs.sha256), [R312's setup](../uls-receivers/README.md)
and [frozen scope](../uls-receivers/protocol.md). The same BSD-3-Clause
itsdangerous 2.2.0 copies at 096c8d42545d3b68ea21a4f890fb2b2d8979c0bd
retain eight sources, pyproject.toml, serializer tests, test helper,
external probes and optional regression. Exclude other suites,
packaging and tooling. Verify the one-hop discovery inputs and Python
pack, exact yield lines, previous archive, build lock, environment
and programs before execution. No new discovery or dependency.

1. Keep all seven previous suite commands and their assertions.
   Require all 310 test outcomes and 66 selected histories with
   84 direct calls to agree with R312, including inherited and
   test-local receivers, the single sample, all cursor refusals
   and repair. Keep R312's six adverse checks. Compare only the
   single-key, at-most-one-fallback domain. Retain all alternatives
   and withhold a complete verdict. Recognize distinct yield sites
   for both fixtures even when receiver classes match.
2. On the original default serializer fallback history, reproduce
   both [R312 alterations](../uls-receivers/omission.json). Expect
   a gap with ordinal one. At zero, expect the enclosing BadSignature
   to contradict a lone successful call. Next remove the enclosing
   error too, as could happen if tracing started late. Predict the
   cheaper check alone will miss this case. Require the second hook
   to block it. Also delete the first yield with both trace omissions.
   The remaining yield is still from the fallback line. Do not rely
   on numbering or a table of expected digests.
3. Withhold producer evidence, substitute another attempt, change
   a setting, reverse yields, change a stopping outcome and exceed
   the supported key count. Preserve the independent pytest result
   and an explicit gap. No unused claim on missing evidence. These
   are controlled losses in archived packets, not proof against
   fabricated evidence. Two identical archive audits required.

Stop and diagnose any false exclusion by the combined check before
expansion. An incorrect omission finding on intact evidence also
blocks adoption. Keep negative outcomes and unanswered rows.

## Limits

From protocol freeze allow 25 minutes, 512 MiB scratch, one offline
dev build within 120 seconds and one setup correction. Seven
pytest-xdist suites with two workers, at most 45 tests each. At most
20 seconds per child and 180 cumulative command seconds excluding
build. At most 60 reader invocations including audits. No completed
suite retries. Stop at a limit. Target each traced suite below five
seconds and zero manual associations per sample. Count added support,
patches, controller, checks and replay commands against 320 physical
lines and the full comparison including reused executable support
against 800. Count generated lock and data separately. No production,
mutation, solver or automatic follow-up.
