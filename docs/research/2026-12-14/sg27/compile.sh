#!/bin/bash
set -euo pipefail
export LD_LIBRARY_PATH=/trial/compiler/usr/lib/x86_64-linux-gnu
clang=/trial/compiler/usr/bin/clang-14
python3 prepare.py
"$clang" --version > results/compiler.txt
for arm in baseline candidate adverse; do (
    cd "$arm"
    "$clang" -std=c11 -O2 -I. -isystem "$(gcc -print-file-name=include)" -fsyntax-only -Xclang -ast-dump=json inflate.c > "../results/$arm.ast"
    ./configure --static
    make -j4
    if make test > "../results/$arm.tests" 2>&1; then echo pass; else echo fail; fi > "../results/$arm.test-status"
    c++ -std=c++17 -I. -Icontrib/iostream3 contrib/iostream3/{test.cc,zfstream.cc} libz.a -o stream-test
    mkdir run
    (cd run && ../stream-test > "../../results/$arm.stream" && for n in 1 2; do gzip -dc "test$n.txt.gz" > "../../results/$arm.$n.decoded"; done)
    c++ -std=c++17 -I. ../dictionary.cc libz.a -o dictionary
); done
for arm in baseline candidate; do
    test "$(cat results/$arm.test-status)" = pass
    for n in 1 2; do
        printf 'The quick brown fox sidestepped the lazy canine\n1.3\nPlan 9\n' | cmp - "results/$arm.$n.decoded"
    done
done
cmp results/baseline.stream results/candidate.stream
cd baseline
sed '812s/ZSWAP32(hold)/ZSWAP32(hold++)/' inflate.c > side.c
"$clang" -std=c11 -O2 -I. -isystem "$(gcc -print-file-name=include)" -fsyntax-only -Xclang -ast-dump=json side.c > ../results/side.ast
