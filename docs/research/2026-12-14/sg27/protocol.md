# Source-derived byte reversal and mixed-language replay

Follow SG10 at zlib 51b7f2abdade71cd9bb0e7a373ef2610ec6f9daf. Use its
Linux LP64 toolchain and pinned Z3, Clang 14 for the effective C11 AST,
and GCC and G++ for independent compilation. Inspect both real inflate.c
macro expansions, retaining their spelling and expansion locations. Require
matching translations. Interpret only unsigned arithmetic, supported integer
conversions, fixed legal shifts, positive int literals, the hold variable
and the 32-bit byte-swap builtin. Reject a side-effecting macro argument.

Compare the upstream macro against a disposable replacement that applies the
builtin to the low unsigned int and widens to unsigned long. Use a narrowed
unsigned-short conversion as an adverse control. Derive all three formulas
from source and compare with the manual SG10 oracle. Require UNSAT for
source/oracle or baseline/clean disagreements, SAT for the adverse case,
and replay the witness through a C++ caller of the public C dictionary API.
Build all three libraries separately. Run upstream make test and the
iostream3 C++ application on the clean builds. Preserve adverse outcomes.
This is a GCC/Clang prototype. Full portable replacement requires compiler
coverage and caller accounting. No installed C/C++ pack is assumed.
