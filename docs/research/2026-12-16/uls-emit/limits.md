# G1 · Current build and executed tests · 2026-12-16 UTC

Start 20:33 UTC. End execution by 21:03 UTC. Follow
[R306](../17-test-selection.md) and the [gate](../../../../.kiro/specs/unified-language-support/prototype-gate.md#test-selection--2026-12-16).
Test a single build's expected test names and bytes independently
of whatever the worker directory contains. A stale file at a
required path without fresh emission, an omission and a substitution
before preflight must all block. Stop if evidence is just a directory
listing. Challenge the execution claim separately with replacement
after preflight. Diagnose a false acceptance before proceeding to
independent controls. No semantic retries, one documented correction
per setup failure. Preserve failed attempts.

Use R306's TypeScript inputs and two reused workers per side, the same
compiler version and independent loader and execution evidence.
Freeze controls before running. Limit to 14 native checks at 360
seconds each, 24 independent builds and 36 direct tests at 60 seconds
each, 400 wrapped calls and 1,000 project files per tree. Limit study
code to 500 new physical lines, including 150 for the proposed runner
and compiler integration. Account separately for reused support.
Keep disposable copies below 2 GiB and each offline container at
six CPUs and 6 GiB. No new dependency, product edit, record, guard
or approval. A narrower check must justify its cost. Stop short of
production machinery if a gap remains.
