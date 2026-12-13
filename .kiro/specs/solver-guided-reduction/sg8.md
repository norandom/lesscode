# SG8 · Parser reuse and Java transfer

Frozen 2026-12-13 before execution. Limit to 30 minutes on Linux.

1. Enable only two additional ast-grep-language 0.51.0 features in an
   isolated copy of the Rust engine. Use its tree helpers on unpreprocessed
   zlib 51b7f2abdade71cd9bb0e7a373ef2610ec6f9daf adler32.c and GoogleTest
   52eb8108c5bdec04579160ae17225d66034bd723 googletest/src/gtest-filepath.cc.
   Require a clean parse, definition and call in each file for a syntax pass.
   Record errors even if recovery finds nodes. Probe again with compile
   context if needed and label that result separately. No binding claim.
2. Use [R146](../../../docs/research/2026-11-18/12-commons-csv-closure-guard.md)
   Commons CSV 2bd66bf181d44ffc92806f585d3955e915666f7f, its parser digest,
   Commons IO 2.22.0, GuardReplay and JDK 21. Reuse its Tree-sitter guard
   extraction with supplied surrounding transitions. Compare original next
   with redundant parentheses and with isClosed() && current == null.
   Reject unsupported OR and unrelated source drift. Run released 2.5.1
   bound-check with Z3 4.13.3, 60 seconds per length. Require exact agreement
   with the JVM on all 121 histories through four events per arm, including
   every return or exception and record count. Require no clean difference,
   first planted difference at hasNext, close, next and replay at lengths
   three and four. Reject a stale pin. Recheck SG7 length two clean and
   rounding solver answers as a Rust regression control.
3. Keep the overall gate at revise. This tests adapter feasibility only.

## Outcome

[R233](../../../docs/research/2026-12-13/11-java-iterator-transfer.md)
records the failed raw syntax controls, successful C preprocessing control,
remaining C++ parse error and bounded JVM replay. Overall **revise**.
