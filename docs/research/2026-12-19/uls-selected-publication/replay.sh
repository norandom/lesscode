# From repository root with V pointing at an empty directory under ~/.cache/lesscode.
set -euo pipefail
: "${V:?set new disposable path}"
test -z "$(ls -A "$V")"
export V
export D=$PWD/docs/research/2026-12-18
export K=$D/uls-selected-workers
export T=$PWD/docs/research/2026-12-19/uls-native-producer
export U=$PWD/docs/research/2026-12-19/uls-selected-publication
bash "$U/setup.sh"
cp "$U"/{execute.py,readers.py,resume.py,wait.sh} "$V/"
chmod +x "$V/wait.sh"
(cd "$V" && python3 -B "$U/overlay.py" "$U" && touch ready)
bash "$U/build.sh" 1
# Use the diagnosed ledger fixture correction on both replays.
sed -i "/ledger.write_bytes(row or /c\    ledger.write_bytes(row or (result/'first.ledger').read_bytes())" "$V/readers.py"
trial(){
    # Reproduce the original apparatus error and recover only a full first check.
    if bash "$U/worker.sh" "$1" execute; then exit 1; fi
    grep -q '^AssertionError: .*accepted' "$V/$1-execute.log"
    bash "$U/worker.sh" "$1" resume
}
trial py &
other=$!
trial js
wait "$other"
(cd "$V" && python3 -B "$U/audit.py")
