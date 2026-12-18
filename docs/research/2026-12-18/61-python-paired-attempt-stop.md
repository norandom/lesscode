# R392 · Current original Python base/fault attempt stopped

- Written and executed: 2026-12-18 UTC, around 15:29–15:30
- Status: stopped at the frozen verifier condition; pair captured, no accepted candidate
- Spec: [unified language support](../../../.kiro/specs/unified-language-support/prototype-gate.md#python-paired-attempt-stop)
- Hypothesis: [frozen protocol](uls-python-paired-attempt/protocol.md), following [R356](25-python-original-seek.md), [R385](54-python-attempt-reader.md) and [R390](59-attempt-compact-boundary.md)
- Type: preregistered

## Decision

One fresh outer attempt bound native discovery and pytest-xdist workers for the clean and cursor-fault sides of the original more-itertools distribution. The clean original test passed with five executed `relative_seek` frames; the fault failed at its first public assertion and therefore yielded **one** executed frame. Both native discoveries proposed five test sites and remained incomplete. The frozen verifier required five frames on **both** sides, so it stopped before issuing a compact candidate. Its one apparatus correction had already been used for the assertion text. The four planned altered-record controls were not run. The feature gate remains **revise**.

## Hypothesis and falsification

R385 captured a current clean attempt, while R390 showed the compact reader needs a checked pair. This trial asked whether one attempt could bind the clean and fault sides to actual worker/source identities without manufacturing effects or a repair. An absent worker, identity disagreement, unexpected process failure or admitted control would stop the claim. The first-assertion failure changed the number of observable frames and invalidated the verifier's equal-count premise; no post-hoc relaxation was applied within this trial.

## Frozen inputs and method

The [source archive](uls-python-paired-attempt/evidence/source.tar.gz) was downloaded from the [PyPI 10.5.0 source distribution](https://pypi.org/project/more-itertools/10.5.0/) and matched the R347 SHA-256 `5482bfef7849c25dc3c6dd53a6173ae4795da2a41a80faea6700d9f5846c5da6`. One extraction was copied to base and step. The [single-line fault](uls-python-paired-attempt/evidence/fault.diff.gz) changed only `max` to `min` in `seekable.relative_seek`; the actual `tests/test_more.py` bytes were identical on both sides. The frozen R370 binary and pinned Python 3.12 slim image matched their archived digests. The [runner](uls-python-paired-attempt/run.py) created one attempt ID, invoked two native discoveries and one container with one pytest/xdist installation and the selected original test twice under that ID. It saved the [manifest](uls-python-paired-attempt/evidence/manifest.json), native and worker receipts and compressed test logs.

## Evidence and results

Native and container processes exited 0; base test exited 0 and step test exited 1. The [base log](uls-python-paired-attempt/evidence/base.log.gz) reports one pass. The [step log](uls-python-paired-attempt/evidence/step.log.gz) reports `AssertionError: '0' != '2'` on the first cursor assertion. Both worker receipts carry attempt ID `7e1da9e7ca280613d90b4322ea3268fe` and the same test digest `25ff3da2…`; loaded source hashes differ (`4933aa2a…` base, `dfc2afbd…` step). Base has five worker frames, step has one. Each native receipt proposes five receiver test sites, reports `complete=false`, and matches its side's source/test inventory hashes. The seven retained raw artifacts match the manifest digests after decompressing logs. The runner's first verification stopped on the literal assertion formatter, which was corrected once without rerunning target commands. A second read-only verification stopped on the five-frame condition for step. No candidate file was issued. Four altered-record controls and ordinary reader/record/guard runs remain unexecuted.

## Limits, cost and next gate

The 8,854-byte runner and reused 2,140-byte R385 plugin add research apparatus and replace no product code, caller or manual review. The paired identity is a useful raw observation, but no proof of ordered effects, protected repair, reader compatibility or general process integrity follows. A new protocol could treat an early public failure as a one-frame result, preserving the failing assertion as the oracle and retaining the remaining unexecuted sites as obligations. It must still challenge mixed attempt, changed source, missing frame and false completion before claiming a verified partial candidate. The inactive disposable tree peaked at 9,256 KiB and was removed after validating its location, owner, mount status and inactive container. Retained evidence is 172 KiB; shared target remains 11,485,932 KiB with 232 GiB free. No production edit or push.

## COBESY check

The raw positive/negative test outcomes, unequal executed-frame counts, two verifier stops and unexecuted controls are explicit. The captured pair is not relabeled a checked repair or ordinary publication.
