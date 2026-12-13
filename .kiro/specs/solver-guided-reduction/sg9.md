# SG9 · Compiler binding and mixed replay

Frozen 2026-12-13 before execution. Follow [R233](../../../docs/research/2026-12-13/11-java-iterator-transfer.md)
and [target qualification](targets.md) using the same two upstream revisions
as [SG8](sg8.md). See [input hashes](../../../docs/research/2026-12-13/sg9/inputs.sha256).
Limit execution to 20 minutes in offline Linux x86-64 containers with
Clang 14, C++17 and C11. Stop on unresolved binding or replay mismatch.

1. For GoogleTest FilePath::DirectoryExists require a compiler AST
   identifying path on line 273 as a const FilePath reference initialized
   by dereferencing this. Require the receiver of c_str on line 287 to
   bind to that declaration. Reject a disposable copy with the reference
   changed to a value, even if it compiles. Exclude inactive line 270.
2. For zlib contrib/iostream3 require the call on zfstream.cc line 67
   to resolve to gzopen and match an undefined C symbol in the caller
   and a definition in gzlib.c. Link the upstream test against the pinned
   static objects. Compare ordinary and linker-wrapped runs for identical
   stdout and exact decompressed message bytes in each of two files.
   Require successful opens in write/read order for test1 then test2.
   Require a failed read of an absent file to set C++ failure state and
   leave no file. Reject a link without the gzopen definition.
3. No edits to upstream trees, production implementation, reduction
   measurement, solver qualification or approval change. Even a pass
   leaves the overall gate at revise.

## Outcome

[R234](../../../docs/research/2026-12-13/12-compiler-binding.md) records
both passing controls and the fresh archive replay. The declaration and
one linked call were checked on Linux. Overall **revise**.
