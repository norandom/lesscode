# R427 · Long observation paths and a combined build timeout

Written 2026-12-19 CET. Ran 14:50:59–15:25:02. Preregistered
[H-ULS-359](uls-portable-replay/protocol.md) at 35ac7bcf after
[R426](11-integrated-candidate.md). [D entry](../../../.kiro/specs/unified-language-support/prototype-gate.md#production-group-gates)
remains at revise.

## Hypothesis and limits

Keep the full run and refusal IDs in the receipt but remove the
repetition in the filesystem path. A changed decision, collision,
stale binding or lost historical refusal would defeat portability.
A Linux result cannot establish Windows behavior. Keep the full
hosted matrix and SG56 separate.

## Evidence

On the frozen f4a083b1 native tree the five public interfaces each
matched R426's decisions including both refusals, protected repair,
repeat record and committed guard. Each had two ordinary observations
and two distinct prior-fault controls. The [audit](uls-portable-replay/audit.py)
checked ten worker identities and exact on-disk event lists per
project. Host paths to the arm directories were up to 233 characters.
Both scope hashes and 18 publication references checked per language.
The migration matrix matched all 312 pairs, including diagnostic text.
The research-only format is still refused.

The three strict uuid builds for base, caller and callee took 22.51,
26.68 and 27.98 seconds. The combined build exited 124 at 30.24
seconds. That terminated the sequence before invocation. Keep the
clean-build path stopped. The [separate pair trial](13-endpoint-pair.md)
uses only the three completed outputs and a previously reviewed
manifest. It cannot certify this failed build.

## Reproduction and cost

Check [SHA256SUMS](uls-portable-replay/SHA256SUMS). The
[archive](uls-portable-replay/results.tar.xz) retains logs, policy,
three successful builds with their MIT license, capture receipts and
both reader matrices. Use the [prior recipe](uls-integrated-candidate/README.md)
with the corrected binary at V/core357, the verification scripts from
f4a083b1 and the same compiler container. Set H to the absolute path
of uls-portable-replay and P to
`reviewed-platform-commit-and-observation-workspace-under-a-long-folder-name`.
Run [stage.sh](uls-portable-replay/stage.sh) from the checkout.
Run F/migration.sh with a 270 second outer limit, then F/setup.sh
and F/live.sh from the same directory. Run /trial/entry/interfaces.sh
inside the compiler container. Use the audit functions migration
and project for each interface. The crossing function is inapplicable
after the compiler stop.

This adds 87 executable lines and 168,196 bytes of archived data.
Scratch measured 408,092 KiB. No new dependency. No claim about
a complete real-project qualification or a lower total cost.
