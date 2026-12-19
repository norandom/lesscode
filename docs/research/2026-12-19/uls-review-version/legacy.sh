set -euo pipefail
export W=$V/migration
export BASE=$V/base AFTER=$V/core
test "$(sha256sum "$BASE"|cut -d' ' -f1)" = 94e4b186a7d32b4ab6f8878e5440aee8303946dcd951dc1e758721d7821e8aaf
(cd "$V";sha256sum --quiet -c evaluated352)
sed '/^awk .*protocol.md.*hashes/d' "$D/uls-group-a-readers/run.sh" > "$V/legacy.sh"
timeout 270 bash "$V/legacy.sh"
