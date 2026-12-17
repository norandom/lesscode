# R318 · The JavaScript grammar worked but the launcher looked empty

**Keep the grammar as a candidate. Withhold adoption.** The isolated
binary admitted a JavaScript pack and distinguished JS from TS.
It also passed a real launcher with no sites or gaps and accepted a
module conflict. The [gate](../../../.kiro/specs/unified-language-support/prototype-gate.md#independent-javascript)
remains at **revise**. No installed capability changed.

- Written 2026-12-17 at 18:44 UTC. Execution the same day. Build
  18:39:49–18:40:51 UTC, nextest from 18:40:57, CLI and Node probes
  18:41:40–18:42:32, separate message control at 18:42:58.
  Archive replay completed by 18:43:26.
- H-ULS-236 follows [R299](../2026-12-16/10-language-alignment-inventory.md)
  and [R317](09-binding-the-command.md). The owner approved this
  isolated evaluation. [Requirements](../../../.kiro/specs/unified-language-support/requirements.md)
  1.2–1.4, 2.1–2.5, 3.1, 8.4 and part of 9.4. Preregistered
  at 8eb3159, export d7cd0a4, tests 2ae9305 and probes 80be4a2.
  The exploratory [amendment](uls-grammar/survivor.md) at 1177e39
  preceded the additional assertion.

## Hypothesis and falsification

The optional grammar should let the existing structural driver handle
the real v8 version operation with an independent identity. A missing
site, incorrect edge, rejected pack, changed legacy answer or parser
that accepts the TS declaration as JS would defeat that claim.
Separately, a green result on the wrong module context or an ignored
import defeats the claim that selecting the parser identifies a
supported component.

## Frozen inputs and method

[Replay and hashes](uls-grammar/README.md) cover the [protocol](uls-grammar/protocol.md),
[export diff](uls-grammar/candidate.diff.xz), tool and pack identities,
[build](uls-grammar/build.txt) and [resolved dependencies](uls-grammar/resolution.txt).
At 9130349 the native tree was 97c161ad77262cb09706a75a78ae4da4fd484e49.
The excluded worktree porcelain digest was
8df2521e8f13e4bdc1f3121c6be24d7f63f3826fd5e0ae065713c71c43b17895.
R299 fixes the five selected scopes, licences, test leads and omissions.
The MIT uuid v8.3.2 slice has five production files and the upstream
version test. The independent v11.0.5 launcher and awaited import
come from [R304](../2026-12-16/15-real-command-boundary.md).

Use the same dev profile, Rust 1.98.1 on Linux x64 and a private
Cargo registry copy. Enable tree-sitter-javascript 0.25.0 through
ast-grep-language 0.51.0. Copy the TS rules under a distinct JS pack
identity. Register it and normalize javascript and js. No fallback.
The project test runs separately under Node 24.22.1 with node:test
globals. Node reported that it inferred ESM from syntax in the v8
package. No project runtime entered the structural commands.

## Evidence and results

- The [lock](uls-grammar/candidate.sha256) gained exactly one package.
  No existing version moved. The binary exported distinct JS and TS
  parser symbols. The JS pack digest starts with 2a49dd0a and TS
  with ba9aee82. All seven admission checks passed, including three
  hand-written controls and two changed seed mutants. The prior
  binary refused the unavailable grammar. The candidate rejected
  the wrong pack language and malformed scope.
- The [archived calls](uls-grammar/results.tar.xz) reproduced the
  20 earlier outputs, statuses and diagnostics. All 16 four-language
  comparisons matched, including the refusal at index.ts line 1.
  All 20 candidate repeats agreed. Both JS names gave identical
  receipts. The version guard and throw occupied lines 4 and 5.
  Scope found one version-to-validate name edge. The zero local
  call count refers to functions declared in the same file.
- Identical plain JS and TS source had distinct pack identities.
  Only JS accepted the JSX sample and only TS accepted the typed
  declaration in this pair. JS also passed plain.ts under an explicit
  JS request and the same ES export under both module and commonjs
  package types. The static launcher and its unclassified copy
  both passed with no sites or gaps. Scope reported zero edges.
  Mutation correctly returned 1 for no operators. The equivalent
  awaited import returned 1 with a dynamic execution gap. Discovery
  still accepted Python alone.
- The [nextest batch](uls-grammar/nextest.txt) passed 12 of 13.
  The [existing count](../../../native/tests/driver_admission.rs)
  expected four shipped and two model packs. The trial had five
  and two. Preserve this failure for migration review. The test
  stopped before its pack loop. Independent admission ran separately.

### Mutation outcomes

All nine generated variants parsed and ran. Five failed an assertion,
three raised TypeError on a valid input and one survived. No invalid,
timed out or unexecuted variants. The survivor replaced Invalid UUID
with an empty string. The original test checks that an exception occurs.
A [separate assertion](uls-grammar/survivor.py) checked its type and
message as well as a valid NIL input. It passed on the reference,
failed on the survivor and passed on restoration. This leaves the
original classification intact. The [audit](uls-grammar/audit.txt)
lists every operator. Two audits agreed across 91 CLI and 14 Node calls.

## Costs and limits

The trial added 35 pack lines, three Rust lines, one manifest line and
11 generated lock lines, exactly 50 additions and two deletions.
The pack duplicates 34 rules-file lines. Dev binary size increased
from 37,726,184 to 38,155,800 bytes, up 429,616 or 1.14%. The build
took 62 seconds. The scratch tree measured 828,460 KiB after replay.
New scripts, controls and registry line total 264 physical lines.
Including 23 shell lines in the guide gives 287 against 320. The
nine-line container wrapper was reused. No extra production engine,
compression, supported dialect matrix or solver result follows.

## Decision and COBESY check

Compare the paired module and launcher receipts, the failed test and
the original and strengthened message checks independently. The
[design](../../../.kiro/specs/unified-language-support/design.md#selection-and-compatibility)
must check package and entry evidence before assigning support and
identify unrepresented imports. Preserve ordinary single-language
answers and test explicit pack membership during any migration.
The existing TS export, discovery, runtime integration and platform
qualification remain open. No production changes were made.
