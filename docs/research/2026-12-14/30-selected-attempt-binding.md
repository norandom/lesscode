# R271 · A failed retry invalidated the previous reply check

**Keep the gate at revise.** A local research wrapper accepted the selected
repair, recorded it once and refused all 15 invalid cases at both record and
guard. That includes all five false acceptances from [R270](29-reply-loop-transfer.md).
The released CLI is unchanged. The wrapper relies on previously reviewed
outputs for this exact repair, so it cannot yet judge a new one.

Written 2026-12-14 at 21:11 CET. Setup began at 21:05:03. The three checks
and challenges ran from 21:05:53 to 21:08:16 CET. Fresh archive verification
finished at 21:10:59. SG39 was an exploratory test of the
[receipt contract](../../../.kiro/specs/solver-guided-reduction/design-proposal.md#what-travels-with-an-accepted-step)
under [§5.1 and §10](../../../.kiro/specs/solver-guided-reduction/requirements.md#10-validate-the-observable-effect-boundary).
The [gate decision](../../../.kiro/specs/solver-guided-reduction/prototype-gate.md#selected-attempt-result--2026-12-14)
leaves production tasks unapproved.

## Hypothesis and falsification

An invoker that replaces its expected attempt before each check can distinguish
two successes on identical source and invalidate both on a failed retry.
Retain one expected manifest digest and one verdict digest outside the
submitted bundle. Any accepted invalid case, refusal of the clean repair,
duplicate append or change to the ledger on refusal defeats the corresponding
claim. The [protocol](sg39/protocol.md) preceded execution. The controls were known.

## Frozen inputs and method

[Setup](sg39/setup.sh) used MIT-licensed lesscode at
`2869fc9ac4195741f5650a5b78938789bd5dbc6a`, the pinned SG38 archive and its
Git bundle. The base was `5447a31` and the protected candidate C was `0b4af29`.
Unrelated working changes were outside the inputs. SG20 and SG28 supplied the
Linux Rust 1.98.1 container, locked build inputs, nextest, lesscode-core 2.5.1
and Z3 4.8.12. The SG38 criterion retained its pinned parser, lowering code,
ten-second solver limit and one query covering all 399 histories of lengths
one through three. No sampling. Each check had 900 seconds within two hours.

- [Check](sg39/check.py) ran the actual released command three times. The
  [invoker](sg39/bind.py) replaced the selection with a fresh ID and pinned
  inputs before launch. It collected one new proof directory on each success,
  checked both executable digests against the receipt and repeated the baseline.
  It compared the remaining raw outputs and native verdict with the audited
  SG38 control. Only then did it add the ID to both receipts and bind the
  manifest digest into the verdict. The 12 manifest entries include the
  replay, observations, predictions, query, answer and tool identities.
- [Record](sg39/lifecycle.py) read the submitted verdict once, validated
  the selected bytes and derived the entry and digest from that snapshot.
  C has no ledger. Exclusive creation checks the absent predecessor.
  A separate released record on the bound control produced the same bytes.
- [Guard](sg39/lifecycle.py) read the committed tree, required C as sole
  parent, checked the base, preserved every input and required exactly the
  registered regular outputs and one matching entry. It ran no project code.
  The harness changed the working solver answer after committing to test
  which bytes guard used.
- [Challenges](sg39/challenge.py) transferred the nine archived cases onto
  fresh outputs using the original Git deltas, parents and base refs. The
  previous case supplied the complete first bundle. For an absent ledger
  after refusal, guard received the valid control entry so missing history
  could not explain refusal. The failed retry received the entire last
  successful tree including its matching entry.

## Evidence and results

The first two checks produced identical native verdicts. Both retained the
ordinary tests and fault checks, matched the 399 observations on each side
and returned UNSAT in that finite domain. The two bound verdicts differed.
Withholding the solver on the third check failed the criterion. The pending
selection had neither digest. Restoring the executable did not revive the
previous success.

| Input | Cases | Prototype record | Prototype guard |
| --- | ---: | --- | --- |
| Selected control | 1 | One append, repeat unchanged | Accepted |
| Missing or failed evidence, missing query, SAT answer, previous attempt | 5 | Refused | Refused |
| Missing verdict, changed source, moved base | 3 | Refused | Refused |
| Successful bundle after failed retry | 1 | Refused | Refused |
| Executable output, previous manifest or receipt, edited verdict, duplicate ledger, absent selection | 6 | Refused | Refused |

All refused records preserved the previous ledger bytes or absence. Separately,
six malformed output sets failed validation before sealing. Guard refused five
additional commits with an extra file, missing ledger, changed input, empty
advance or merge. These are controls on one specimen. The replay repeats
the decisions and adds no independent specimens.

The [archive](sg39/receipts.tar.xz) retains logs, start and end selections,
native reports, both bound bundles, the challenge commits, scope receipts and
hashes. The [offline audit](sg39/audit.py), checksums, strict Git object check
and [fresh decision replay](sg39/replay.py) passed. Archive SHA-256 is
`693a71126287198e430fe83c323a928235578bc5ab15f2d49f4c0dde202b4cc6`.

## Cost and limits

The five Rust specimen files stayed together in the declaration, runner
configurations and scope measurement. Their graph reproduced seven functions
and three edges, including observe → with_repairs → repair_request. The prior
2,001 to 1,995 tokens belong to SG38. SG39 changed zero production lines
and achieved no additional reduction. The CLI entry and step modules were
measured together across 40 Rust files, and the six new research scripts
with the two existing criterion modules across eight Python files. These
graphs omit subprocess and Git semantics. The experiment exercised those
boundaries directly. Shell orchestration has no scope adapter.

Added research support totals 273 physical Python lines for check, binding,
record and guard, 363 for challenges and verification and 63 shell lines.
The six Python files contain 503 Python AST statements and 87 control nodes
(counting if, for, while, conditional expressions, exception handlers and
comprehensions). Kiro 1.1.0 measured all six with its own definitions, adding
375 statements and 440 lines. The changed check passed with four warnings
about repeated or ambiguous root definitions. The whole-tree baseline had
631 errors and four parse failures among 721 selected files. No rules changed.

The wrapper supplies the ID after collecting raw outputs from a trusted
serial launch. It cannot identify a substitution of byte-identical raw
files before sealing. Its external selection is local and unauthenticated.
This trial excludes concurrent writers, prior ledger history, overrides,
other platforms and automatic acceptance of unseen outputs. The Python
record and guard are research implementations. Native enforcement remains open.

## Next gate and replay

Keep adapter expansion paused. On the same frozen pair, replace equality to
the saved successful output with checks derived from the declared inputs
and independent replay. Require the existing refusals, a clean acceptance
and rejection of an internally consistent but wrong result before considering
transfer. Keep the product and adoption decisions separate.

For a fresh run, export `TRIAL` as a new absolute directory under
`~/.cache/lesscode` and run `bash docs/research/2026-12-14/sg39/run.sh` from
the repository root. To repeat only the recorded decisions with the cached
SG20 image, use a different fresh directory and run the following.

```bash
set -eu
day=docs/research/2026-12-14
export TRIAL="$(mktemp -d "$HOME/.cache/lesscode/sg39-replay.XXXXXX")"
mkdir "$TRIAL/results"
tar xf "$day/sg38/receipts.tar.xz" -C "$TRIAL"
tar xf "$day/sg39/receipts.tar.xz" -C "$TRIAL/results"
r="$TRIAL/results/sg39"
(cd "$TRIAL/sg38" && sha256sum --quiet -c SHA256SUMS)
(cd "$r" && sha256sum --quiet -c SHA256SUMS)
sha256sum --quiet -c "$r/harness.sha256"
python3 "$day/sg39/audit.py" "$r"
cp "$day"/sg39/{bind,lifecycle,replay}.py "$TRIAL/"
bash "$day/sg20/container.sh" python3 -B replay.py
```
