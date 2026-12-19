# In a fresh Linux cache with the frozen Group B executable BASE.
set -euo pipefail
: "${V:?Empty staging root}" "${BASE:?Frozen bac92016 executable}"
test -z "$(ls -A "$V")"
export V
export D=$PWD/docs/research/2026-12-18
export K=$D/uls-selected-workers
export T=$PWD/docs/research/2026-12-19/uls-native-producer
export U=$PWD/docs/research/2026-12-19/uls-selected-publication
export J=$PWD/docs/research/2026-12-19/uls-review-version
bash "$U/setup.sh"
cp "$U/wait.sh" "$V/"
chmod +x "$V/wait.sh"
(cd "$V" && python3 -B "$U/overlay.py" "$U" && touch ready)
cp "$BASE" "$V/base"
bash "$J/stage.sh"
trial(){
    if bash "$J/worker.sh" "$1"; then exit 1;fi
    bash "$J/resume.sh" "$1"
}
trial py &
p=$!
trial js &
j=$!
bash "$J/legacy.sh"
# Preserve and report the incomplete solver run separately.
if ! bash "$J/solver.sh";then grep -q 'toy_check was not built' "$V/solver.log";fi
wait "$p"
wait "$j"
(cd "$V" && python3 -B "$J/audit.py")
