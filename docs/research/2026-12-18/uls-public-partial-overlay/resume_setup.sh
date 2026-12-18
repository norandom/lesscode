#!/bin/bash
set -euo pipefail
repo=$(pwd); Y="$repo/docs/research/2026-12-18"; R="$repo/docs/research/2026-12-17"
AA="$Y/uls-automatic"; P="$R/uls-receivers"
W=/home/mc/.cache/lesscode/uls-public-partial-324
A="$W/source/native/src/step"
export A W
K="$AA" python3 "$AA/wire.py"
python3 "$Y/uls-invocation-shared/extend.py"
python3 "$Y/uls-compact-receipt/compact.py"
python3 "$Y/uls-native-partial-overlay/overlay.py"
python3 "$Y/uls-public-partial-overlay/overlay.py"
K="$W/kit" bash "$P/run.sh" sh /kit/build.sh >"$Y/uls-public-partial-overlay/build.log" 2>&1
K="$W/kit" bash "$P/run.sh" sh /kit/test.sh >"$Y/uls-public-partial-overlay/test.log" 2>&1
sha256sum "$W/tools/core" >"$Y/uls-public-partial-overlay/core.sha256"
