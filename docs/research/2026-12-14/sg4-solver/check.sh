#!/bin/bash
set -eu
cd /trial
date -u
cargo build --locked --manifest-path lower/Cargo.toml
mkdir evidence
sha256sum freeze private.patch adapter.patch check.sh /day/sg12/config.json lower/src/*.rs observer/model/examples/sg6.rs src/{model,native}/Cargo.lock >evidence/inputs.sha256
for arm in base clean inclusive moved; do
    mkdir "$arm"
    git -C src archive main | tar xf - -C "$arm"
    if test "$arm" != base; then patch -s -d "$arm" -p1 <private.patch; fi
    m="$arm/model/src/measure.rs"
    case "$arm" in
        inclusive) sed -i 's/above(observed.not_run,/at_least(observed.not_run,/' "$m";;
        moved) sed -i 's/self.first_passed += u32::from(attempts.len() == 1)/self.first_passed += u32::from(attempts.len() == 2)/' "$m";;
    esac
    mkdir -p "$arm/model/examples"
    cp observer/model/examples/sg6.rs "$arm/model/examples/"
    cargo build --locked --manifest-path "$arm/model/Cargo.toml" --example sg6
    cp target/debug/examples/sg6 "$arm/run"
    sha256sum "$arm/run" "$m" "$arm/model/src/guard.rs" >>evidence/inputs.sha256
done
for arm in base clean; do
    (cd "$arm"
    set -- model/src/guard.rs model/src/measure.rs model/src/repair.rs model/src/main.rs model/src/guard_run.rs model/src/guard_report.rs model/src/guard_cli.rs
    args=""
    for f in "$@"; do args="$args --file $f"; sed '/^#\[cfg(test)\]/,$d' "$f" >>"/trial/$arm.rs.out"; done
    core deconvolute measure-scope --lang rust --root . $args >"/trial/evidence/$arm.json")
done
core deconvolute density --lang rust --baseline base.rs.out --candidate clean.rs.out >evidence/density.json || test "$?" = 1
driver=/trial/target/debug/sg6-lower
for label in stock-check export write wrong clean inclusive moved; do
    echo "$label"
    dir="pair-$label"
    mkdir "$dir"
    ln -s /trial/base "$dir/base"
    cmd=$driver
    unset SG_WRONG
    case "$label" in
        export|write)
            mkdir -p "$dir/edit/model/src"
            cp clean/model/src/*.rs "$dir/edit/model/src/"
            ln -s /trial/clean/run "$dir/edit/run"
            if test "$label" = export; then
                sed -i '/pub use crate::measure::accounting::TrialCounts/d' "$dir/edit/model/src/guard.rs"
            else
                sed -i 's/self.trials += 1;/self.trials *= 2;/' "$dir/edit/model/src/measure.rs"
            fi;;
        stock-check|wrong)
            ln -s /trial/clean "$dir/edit"
            if test "$label" = wrong; then export SG_WRONG=1; else cmd=/trial/stock-lower; fi;;
        *) ln -s "/trial/$label" "$dir/edit";;
    esac
    status=0
    (cd "$dir" && "$cmd") >"$dir/log" 2>&1 || status=$?
    echo "exit $status"
    case "$label" in
        stock-check|export|write) test "$status" != 0; grep 'unsupported source' "$dir/log"; test ! -e "$dir/n0.json"; continue;;
        wrong) test "$status" != 0; grep 'model mismatch' "$dir/log"; continue;;
        clean) test "$status" = 0; grep -Fx 'full differences 0' "$dir/log";;
        inclusive) test "$status" = 1; grep -Fx 'full differences 700' "$dir/log";;
        moved) test "$status" = 1; grep -E '^full differences [1-9]' "$dir/log";;
    esac
    grep -E '^(length|witness)' "$dir/log"
    for n in 0 1 2 3 4 5; do
        run="$dir/run$n"
        w="$run/witness-base-edit"
        if test -f "$w-inputs.json"; then
            clean/run "$w-inputs.json" "$run/replay.json"
            cmp "$w-base.json" "$run/replay.json"
            echo "clean replay $label $n"
        fi
        sha256sum "$dir/n$n.json" "$run"/* >>evidence/outputs.sha256
    done
done
sha256sum -c --quiet evidence/outputs.sha256
date -u
