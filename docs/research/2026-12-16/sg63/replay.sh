#!/usr/bin/env bash
# Run in a disposable directory containing sg61, sg62 and sg63.
set -euo pipefail
mode=${1:-audit}
case "$mode" in
    audit|execute) ;;
    *) echo "Use audit or execute" >&2; exit 2 ;;
esac
mkdir verified
cp -a sg62 verified/
cp -a sg61 verified/sg62/old
cp sg63/{*.py,segments.rs,protocol.md,replay.sh,comparison.tsv} verified/
cd verified
(
    cd sg62/old
    echo 'f0c3a61b3fd68d184aa33bba197186236dcaa38378ecf773e9408066bc796d6e  receipts.tar.xz' | sha256sum --quiet -c -
    tar -xJf receipts.tar.xz
    sha256sum --quiet -c SHA256SUMS support.sha256
    python3 -B audit.py > verified.tsv
    cmp comparison.tsv verified.tsv
)
(
    cd sg62
    echo '40ba7cf3e399f60729b7dd675c84ef4beef6f0e6a36c7a3afd830c917df885b1  receipts.tar.xz' | sha256sum --quiet -c -
    tar -xJf receipts.tar.xz
    sha256sum --quiet -c SHA256SUMS support.sha256 out/frozen.sha256 out/runner.sha256
    python3 -B verify.py > verified.tsv
    cmp comparison.tsv verified.tsv
)
tar -xJf ../sg63/receipts.tar.xz
sha256sum --quiet -c SHA256SUMS support.sha256 out/frozen.sha256 out/runner.sha256

if [[ "$mode" == execute ]]; then
    # Match the exact binaries, with the locked dependencies already cached offline.
    mkdir bin
    for tool in core cargo-nextest; do
        ln -s "$(command -v "$tool")" "bin/$tool"
    done
    sha256sum --quiet -c out/tools.sha256
    mv out archived
    mkdir out
    cp -a sg62/old/base trial
    export CARGO_NET_OFFLINE=true CARGO_PROFILE_TEST_DEBUG=0 CARGO_PROFILE_DEV_DEBUG=0 CARGO_INCREMENTAL=0
    (
        cd trial
        timeout 120 cargo nextest run --locked --offline --color never --no-fail-fast > ../out/setup.log 2>&1
        timeout 120 cargo test --locked --offline --doc > ../out/setup-doc.log 2>&1
    )
    python3 -B cases.py
    sha256sum --quiet -c archived/frozen.sha256 archived/runner.sha256
    date -u +%FT%TZ > out/frozen
    date -u +%FT%TZ > out/start
    timeout 1300 python3 -Bu experiment.py > out/run.log 2>&1
    date -u +%FT%TZ > out/end
    for spec in "sg62/old/out/regression.rs original" "sg62/alphabet.rs alphabet"; do
        set -- $spec
        timeout 120 core deconvolute density --lang rust --baseline "$1" --candidate segments.rs --out "out/$2.json" || test $? = 1
    done
    sha256sum --quiet -c archived/frozen.sha256 archived/runner.sha256
fi
python3 -B review.py > verified.tsv
cmp comparison.tsv verified.tsv
