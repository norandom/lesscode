# R300 · Equal errors left different state in five languages

**Revise the binding and effect proposal.** Across five real project slices,
six omitted writes left the same error but changed the
state observed afterward. Each of five sampled calls could also produce
another outcome. The current native commands did not establish the
selected definitions, ordered changes and dispatch-specific refusals
needed for qualification. Keep all five rows open.

- Written 2026-12-16 at 18:41 UTC. Setup began at 18:30 UTC.
  Native probes ran 18:36:03–18:36:12 UTC. Target commands ran
  18:36:18–18:38:31 UTC. Archive checks ran at 18:39–18:40 UTC.
- H-ULS-B follows [R299](10-language-alignment-inventory.md).
  The bounded experiment is complete. The [protocol](uls-b/protocol.md),
  cases and commands were frozen at 03f86ea before execution. The
  offline audit and interpretation followed the samples.
- [Requirements 3–5 and 9.6–9.7](../../../.kiro/specs/unified-language-support/requirements.md)
  and [gate disposition](../../../.kiro/specs/unified-language-support/prototype-gate.md#group-b-disposition--2026-12-16).
  Only requirements are approved.

## What would disprove the proposal

A name edge would suffice only if the workflow could select a direct
cross-file definition among competitors, report its test, distinguish
a missing pre-error write and refuse completeness for a consequential
unresolved choice even after a successful sample. A single missing
case leaves the corresponding language open. Independently test whether
compiler and runtime evidence can support a human decision on the
same cases. One wrong binding or equal observed state across the
predicted contrast would challenge that narrower expectation.

## Inputs and checks

Use the [replay kit](uls-b/README.md) and [input manifest](uls-b/inputs.sha256).
The main baseline 8231210 includes the prior handover. All 42 unrelated
working paths were excluded.
Their ordered SHA-256 manifest digest was
`9d60e4816a6b14dac55f49df1e33d9a352bea596c7338f28b70e86f8afe5fb9b`.
The frozen Linux core from e679699 and the same licensed revisions as [A](uls-a/protocol.md) supplied the
baseline. No repository dependencies changed. We reused the uuid compiler
lock and CSV POM dependencies only inside scratch. The 69 case files
include 37 upstream source files, five separate test files, seven
observer or callback files and 20 configuration, licence or other
support files. Rust includes inline tests. Counts distinguish the two
physical callback copies. Omitted archive members and other build
targets are outside this result.

[Native evidence](uls-b/scope.md) includes five A scope repeats, five
new measurements and five discovery attempts. The original exits and
both streams reproduced. Python exposed an unresolved test lead.
TypeScript supplied two rng edges even though NodeNext selected one.
Java omitted a same-name forwarding call and Rust included the unrelated
method. JavaScript refused selection. No command accepted a faulty edit
or issued a complete semantic verdict. The absence of that verdict
alone cannot satisfy 9.7.

## Independent observations

The [binding and execution review](uls-b/effects.md) links the concrete
inputs, calls, tests and effect locations. Each contrast below used
fresh processes for the two implementations. The [observations](uls-b/observations.tsv)
retain the error and the next read. An error-only comparison would
have missed all six changes.

| System and operation | Same error | Original → suppressed | Second dispatch outcome |
| --- | --- | --- | --- |
| Python itsdangerous 2.2.0 load | BadSignature | Stream cursor 3 → 0 | Alternate signer yielded 7 |
| TypeScript uuid 11.0.5 v4 | RangeError | Aliased bytes (64, 128) → (0, 0) | Alternate generator changed byte zero to 1 |
| JavaScript uuid 8.3.2 v4 | TypeError | Aliased bytes (64, 128) → (0, 0) | Independent ESM run changed byte zero to 1 |
| Java Commons CSV 1.11.0 strict EOF | IOException | Lexer position 5 → 4, or public parser line 1 → 0 in a separate edit | Reader failed before strict EOF |
| Rust qrcode 0.14.1 Micro(2) | DataTooLong | One bit with byte 128 → empty | Byte mode returned UnsupportedCharacterSet |

The 42 sample batches covered 21 paired plain and traced executions.
All pairs agreed on stdout. All five blank-line controls and all five
fresh original copies matched the original outputs and traces. The five
later challenges each reproduced the entire original output before
showing a divergent result. All 47 batches completed without retries
or timeouts. The [audit](uls-b/audit.py) rejected reordered and missing
observations. An offline replay reproduced the table and
[rejected a swapped receipt](uls-b/substitution.log). Regeneration
from the selected archive matched all 710 case, corpus and plan hashes.
These controls exercise the research checker only.

## Limits, cost and next decision

The result depends on five manually selected binding checks and five
manual state comparisons. None of the ten decisions disappeared from
the ordinary workflow, a reduction of 0%. Added research support was
476 physical lines against 500 allowed. Preparation and launch took
180 lines, native probes 43, observers and callbacks 149 and offline
checking 104. This counts the shared uuid client and callback template
once each. The two generated copies of the latter serve independent
modules. There were zero changed production files, packs, callers,
tests or dependencies. No compression or adoption claim follows.

- Explicit Python import evidence leaves alias rebinding open. The
  TypeScript subset omits the failing barrel. The JavaScript package
  marker is a manual choice. The two v4 failure cases bypass the
  default generator. No asynchronous, browser or conditional export
  claims follow.
- The Java package observation is stronger than a public line read
  for the position edit. The failing reader and Rust function pointer
  are manual dispatch controls. Other class paths, Rust features,
  traits and panics remain untested.
- Test leads were inspected. No project suites, native mutation runs,
  solver checks, protected repairs, publication, real crossings or
  hosted platform checks ran. Trace markers and repeated program runs
  cannot establish general equivalence.

Before Group C, test whether the existing consumer can retain a located
binding, a dependent gap and an ordered observation without a per-edit
script. Challenge it with these six omissions and five provider changes.
Keep the separate experiment stream and subsequent C and C++ extension
deferred. No implementation tasks follow from this result.
