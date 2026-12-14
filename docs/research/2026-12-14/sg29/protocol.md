# LLP64 cross-target check

Use SG27's pinned zlib source, both real macro sites, C++ public-API
caller, clean builtin and adverse narrowing. Build Win64 PE programs with
MinGW, dump the active Windows C11 AST using Clang and qualify a 32-bit
unsigned-long version of the same narrow Rust extractor. Require matching
Clang and compiled width checks (char 8, short 16, int and long 32, pointer
64). Run the generated programs with Wine in an offline Linux container.
Report emulator and compiler provenance. Native Windows and macOS execution
remain separate evidence.

Require both source-derived callers to agree, UNSAT for original versus
clean and SAT for narrowing. Compare source expressions with an independent
byte reversal and narrowed reference. Execute all three C++ dictionary
probes on the returned word, reject side-effecting macro inputs, and run
the upstream Windows example and C++ iostream checks. Report failures as
observed. Exclude production adapter, native system-library and MSVC claims.
