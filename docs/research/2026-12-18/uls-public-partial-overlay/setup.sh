#!/bin/bash
set -euo pipefail
repo=$(pwd)
L="$repo/docs/research/2026-12-16" R="$repo/docs/research/2026-12-17" Y="$repo/docs/research/2026-12-18"
P="$R/uls-receivers" Q="$R/uls-unseen" J="$Y/uls-generated" Z="$Y/uls-resolution" V="$Y/uls-collection"
I="$Y/uls-invocation" O="$Y/uls-review" AA="$Y/uls-automatic"
G="$R/uls-grammar" E="$R/uls-entry" B="$R/uls-binding" D="$R/uls-receipt"
T="$R/uls-selection" N="$R/uls-native" F="$R/uls-discovery" U="$R/uls-transfer"
NODE=/home/mc/.nvm/versions/node/v24.22.1/bin/node
W=/home/mc/.cache/lesscode/uls-public-partial-324
A="$W/source/native/src/step"
export L R Y P Q J Z V I O AA G E B D T N F U NODE W A
test ! -e "$W"
mkdir -p "$W"
bash "$AA/setup.sh"
python3 "$AA/wire.py"
python3 "$Y/uls-invocation-shared/extend.py"
python3 "$Y/uls-compact-receipt/compact.py"
python3 "$Y/uls-native-partial-overlay/overlay.py"
python3 "$Y/uls-public-partial-overlay/overlay.py"
K="$W/kit" bash "$P/run.sh" sh /kit/build.sh >"$Y/uls-public-partial-overlay/build.log" 2>&1
K="$W/kit" bash "$P/run.sh" sh /kit/test.sh >"$Y/uls-public-partial-overlay/test.log" 2>&1
sha256sum "$W/tools/core" >"$Y/uls-public-partial-overlay/core.sha256"
