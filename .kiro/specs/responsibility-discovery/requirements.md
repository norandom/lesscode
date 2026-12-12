# Responsibility discovery · draft for owner review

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
