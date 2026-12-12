# Responsibility discovery · Python-first release requirements

An agent knows an observable operation but must currently choose files before
Lesscode can show cross-file calls. Starting from a source location and a
behavior description, help the agent assemble a reviewable scope before
planning protection or comparing replacements. First investigate Python.
Finding promising operations without a seed remains an open question.

1. Given an authorized snapshot, record its identity, included source and test
   populations, exclusions, language pack, manifest and lock references. Reject
   stale inputs. Read only within the declared roots. Never execute specimen
   code during discovery.
2. Given a seed, identify its declaration by file and range. Show incoming
   callers, outgoing helpers and supporting locations with direction and
   reasons. Preserve competing definitions, same-name calls and unresolved
   references. An ambiguous seed requires disambiguation.
3. For each observable effect, distinguish writes, later reads, public exports,
   runtime contracts and relevant tests from direct calls. Report unknown
   ownership, dynamic dispatch and missing checks explicitly. Test references
   alone establish no behavioral coverage.
4. Under a traversal budget, return stable ordering, visited counts, omissions
   and stopping reasons. Missing files, parse failures, unresolved boundaries
   and exhausted budgets must preclude automatic completeness.
5. Present suggested inclusions and exclusions for review. Only reviewed
   source belongs in a joint measurement and matching plan, with tests
   separately identified. Preserve rationale for added callers and support.
   Never change a specimen, approve a scope, infer equivalence, rank reduction
   by file scores or authorize a rewrite from discovery.

Acceptance examples and controls are in the [prototype gate](prototype-gate.md).

## Release direction · 2026-12-12

The owner approved targeting v2.4.0 with the discovery command and the
agent skills together. When an agent uses the shipped workflow, the guide
and skills must explain how to choose the starting function, read uncertain
relationships, align reviewed files with the plan and fall back to manual
tracing on older binaries or unsupported languages. Verify the packaged
workflow and platform builds before publication. See the [Flask trial](rd8-gate.md)
and [proposed design](design.md).

The owner approved the combined feature scope and subsequently the
Python-first design on 2026-12-12. [Task planning](tasks.md) is authorized.
Implementation was approved on 2026-12-12.
