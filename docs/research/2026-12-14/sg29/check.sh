#!/bin/bash
set -euo pipefail
export WINEPREFIX=/trial/wine-prefix WINEDEBUG=-all
export CARGO_NET_OFFLINE=true
wine=/usr/lib/wine/wine64
server=/usr/lib/wine/wineserver64
{
    clang-14 --version
    x86_64-w64-mingw32-gcc --version
    "$wine" --version
    z3 --version
    rustc --version
} > results/versions
date -u -Is > results/start
python3 prepare.py
cargo build --manifest-path driver/Cargo.toml --locked
ccflags=(-target x86_64-w64-windows-gnu --sysroot=/usr/x86_64-w64-mingw32 -std=c11 -O2 -I.)
clang-14 "${ccflags[@]}" -dM -E -x c /dev/null > results/abi.txt
for spec in 'CHAR_BIT 8' 'SIZEOF_INT 4' 'SIZEOF_LONG 4' 'SIZEOF_SHORT 2' 'SIZEOF_POINTER 8'; do
    read -r name value <<< "$spec"
    grep -qx "#define __${name}__ ${value}" results/abi.txt
done
mkdir -p "$WINEPREFIX"
"$server" -p
trap '"$server" -k || true' EXIT
for arm in baseline candidate adverse; do (
    cd "$arm"
    clang-14 "${ccflags[@]}" -fsyntax-only -Xclang -ast-dump=json inflate.c > "../results/$arm.ast"
    ../driver/target/debug/lesscode-core "../results/$arm.ast" inflate.c "f_$arm" > "../results/$arm.formula" 2> "../results/$arm.locations"
    make -j4 -f win32/Makefile.gcc PREFIX=x86_64-w64-mingw32- libz.a example.exe
    x86_64-w64-mingw32-g++ -static -std=c++17 -I. ../dictionary.cc libz.a -o dict.exe
    x86_64-w64-mingw32-g++ -static -std=c++17 -I. -Icontrib/iostream3 contrib/iostream3/{test.cc,zfstream.cc} libz.a -o streams.exe
    file example.exe dict.exe streams.exe > "../results/$arm.files"
    status=0
    "$wine" example.exe > "../results/$arm.example" 2>&1 || status=$?
    echo "$status" > "../results/$arm.exit"
    mkdir io
    (cd io && "$wine" ../streams.exe > "../../results/$arm.io" && for n in 1 2; do gzip -dc "test$n.txt.gz" > "../../results/$arm.$n.decoded"; done)
); done
for arm in baseline candidate; do
    test "$(cat results/$arm.exit)" = 0
    for n in 1 2; do
        printf 'The quick brown fox sidestepped the lazy canine\n1.3\nPlan 9\n' | cmp - "results/$arm.$n.decoded"
    done
done
cmp results/baseline.io results/candidate.io
(
    cd baseline
    sed '812s/ZSWAP32(hold)/ZSWAP32(hold++)/' inflate.c > side.c
    clang-14 "${ccflags[@]}" -fsyntax-only -Xclang -ast-dump=json side.c > ../results/side.ast
    if ../driver/target/debug/lesscode-core ../results/side.ast side.c side > ../results/side.formula 2> ../results/side.log; then exit 1; fi
    grep -F 'unsupported node UnaryOperator' ../results/side.log
)
printf '%s\n' '(set-logic QF_BV)' '(define-sort U () (_ BitVec 32))' > results/proof.smt2
cat results/{baseline,candidate,adverse}.formula >> results/proof.smt2
cat >> results/proof.smt2 <<'SMT'
(define-fun reverse ((w U)) U (concat ((_ extract 7 0) w) ((_ extract 15 8) w) ((_ extract 23 16) w) ((_ extract 31 24) w)))
(declare-const x U)
(push)
(assert (or (distinct (f_baseline x) (reverse x)) (distinct (f_candidate x) (reverse x)) (distinct (f_adverse x) (reverse (bvand x #x0000ffff)))))
(check-sat)
(pop)
(push)
(assert (distinct (f_baseline x) (f_candidate x)))
(check-sat)
(pop)
(assert (distinct (f_baseline x) (f_adverse x)))
(check-sat)
(get-value (x))
SMT
z3 -T:10 results/proof.smt2 > results/proof.out
test "$(head -3 results/proof.out)" = "$(printf 'unsat\nunsat\nsat')"
w=$(sed -n 's/^((x #x\([[:xdigit:]]\{8\}\)))$/\1/p' results/proof.out)
test -n "$w"
for arm in baseline candidate adverse; do
    "$wine" "$arm/dict.exe" "$w" | tr -d '\r' > "results/$arm.dict"
done
cmp results/baseline.dict results/candidate.dict
if cmp -s results/baseline.dict results/adverse.dict; then exit 1; fi
sha256sum */dict.exe results/*.ast > results/pins.sha256
date -u -Is > results/end
