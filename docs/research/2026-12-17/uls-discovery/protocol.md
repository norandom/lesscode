# R324 · Static leads before any project runs

H-ULS-242 for [A.3 and B.1](../../../../.kiro/specs/unified-language-support/remaining-work.md#a--scope-and-selection).
Can one walk with the existing parsers recover the declaration
alternatives and point to each actual R322 regression from the
reviewed input alone? Does it preserve the distinction between a
direct test, an indirect lead and a runtime observation?

Layer a disposable read-only command on [R320](../uls-snapshot/README.md).
Use [R322](../uls-transfer/README.md) baseline manifests and test files,
including observer-only alternatives. Compare want_bytes, rng twice,
read and length_bits_count declarations against R300 and calls to load,
v4, nextToken and push_alphanumeric_data against R322. Report spans,
calls, imports, writes and candidate names. Keep uncertain names,
dispatch and effects open. Treat multiple declarations as ambiguous
without a file and location. Require stable ordered data, byte hashes
and explicit gaps for files outside the selected grammar. Use a reviewed
digest from the first pass in a separate check, alter just a focused
test, then restore it. Withhold on stale input, malformed source or
overflow. No project execution. Never use a lexical lead to clear B.

Maximum 16 levels, 256 files, 1 MiB per file, 100,000 nodes per file.
Offline 2 CPU, 2 GiB, 3 GiB scratch, 20 minutes from freeze, one build
and one diagnosed compile fix, 420 seconds each, one 420 second
focused nextest run, 45 commands at 20 seconds, 120 seconds summed
outside builds and tests. Two archive audits. Stop affected row on
missing coverage, unexpected failure or limit. Preserve other rows.
Target at most 140 added Rust lines and 180 support lines. Same
isolated dependency only. No ordinary command or pack migration.
