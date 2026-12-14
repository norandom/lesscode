#!/bin/bash
set -euo pipefail
export LD_LIBRARY_PATH=/trial/compiler/usr/lib/x86_64-linux-gnu
z3=/trial/solver/usr/bin/z3
"$z3" --version
cargo build --manifest-path driver/Cargo.toml --locked
lower=driver/target/debug/lesscode-core
for arm in baseline candidate adverse; do
    "$lower" "results/$arm.ast" "$arm/inflate.c" "derived_$arm" > "results/$arm.formula" 2> "results/$arm.locations"
done
if "$lower" results/side.ast baseline/side.c side >results/side.formula 2>results/side.reject; then exit 1; fi
grep -F 'unsupported node UnaryOperator' results/side.reject
cat manual.smt2 results/{baseline,candidate,adverse}.formula > results/proof.smt2
cat >> results/proof.smt2 <<'SMT'
(declare-const x U)
(push)
(assert (or (distinct (derived_baseline x) (original x)) (distinct (derived_candidate x) (clean x)) (distinct (derived_adverse x) (adverse x))))
(check-sat)
(pop)
(push)
(assert (distinct (derived_baseline x) (derived_candidate x)))
(check-sat)
(pop)
(assert (bvule x #x00000000ffffffff))
(assert (distinct (derived_baseline x) (derived_adverse x)))
(check-sat)
(get-value (x))
SMT
"$z3" -T:10 results/proof.smt2 > results/proof.out
test "$(head -3 results/proof.out)" = "$(printf 'unsat\nunsat\nsat')"
w=$(sed -n 's/^((x #x\([[:xdigit:]]\{16\}\)))$/\1/p' results/proof.out)
test -n "$w"
for arm in baseline candidate adverse; do
    "$arm/dictionary" "$w" > "results/$arm.dict"
done
cmp results/baseline.dict results/candidate.dict
if cmp -s results/baseline.dict results/adverse.dict; then exit 1; fi
# Use SG10's compiled-value matrix with the extracted definitions.
mkdir -p usr/bin
ln -sf "$z3" usr/bin/z3
head -2 manual.smt2 > model.smt2
for item in 'baseline original' 'candidate clean' 'adverse adverse'; do
    read -r arm alias <<< "$item"
    sed "s/derived_$arm/$alias/" "results/$arm.formula" >> model.smt2
done
gcc -std=c11 -O2 -DWIDTH=64 -Ibaseline -c probe.c -o probe.o
ar rcs libtrial.a probe.o
for item in 'baseline original' 'candidate clean' 'adverse adverse'; do
    read -r arm alias <<< "$item"
    rustc --edition 2021 main.rs -L . -l static=trial -L "$arm" -l static=z -o "run-$arm"
    "./run-$arm" "$alias" > "results/$arm.matrix"
done
