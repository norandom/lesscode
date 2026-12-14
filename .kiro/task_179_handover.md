# Task 179 · Selected check and manifest binding

[R271](../docs/research/2026-12-14/30-selected-attempt-binding.md) ran two
successful released checks on the same protected candidate and withheld the
solver on a third. SG39's research wrapper recorded the selected repair
once. Its clean entry matched the released record byte for byte. Record
and guard refused all 15 invalid cases including the older attempt and the
last good bundle after the failed retry. Six malformed output sets and five
additional commits were refused. Fresh extraction, checksums, offline audit,
strict Git object verification and decision replay passed.

**Keep the [gate](specs/solver-guided-reduction/prototype-gate.md#selected-attempt-result--2026-12-14)
at revise.** The Python wrapper depends on SG38's reviewed output bytes,
one local serial invoker and a candidate without prior ledger entries. The
released workflow remains unchanged. No production approval, adapter expansion,
release, push or hosted run. The changed Kiro check passed with four warnings.
The full baseline already had 631 errors and four parse failures.

Next, test whether declared inputs and independent replay can replace equality
with known successful outputs on this same Rust pair. Preserve the refusal
matrix and add an internally consistent incorrect result. See the
[receipt contract](specs/solver-guided-reduction/design-proposal.md#what-travels-with-an-accepted-step).

The [archive](../docs/research/2026-12-14/sg39/receipts.tar.xz) adds 73,768
bytes of retained evidence. The 846 MiB task scratch directory at
`~/.cache/lesscode/sg39-task179` was removed after ownership, mount and open
file checks. The cache returned to 403 MiB. The existing 1.1 GiB
`native/target` remains for reuse with 247 GiB free. Unrelated working
changes remain outside the local task commit.
