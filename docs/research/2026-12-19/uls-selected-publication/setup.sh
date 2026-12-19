set -euo pipefail
sed 's/git archive 7e67ed28/git archive bac92016/' "$T/setup.sh" > "$V/setup.sh"
bash "$V/setup.sh" > "$V/setup.log" 2>&1
cp "$T/prepare.py" "$V/"
cp "$T/selected.rs" "$V/native/src/adapters/driver/"
docker run --rm --network none --user "$(id -u):$(id -g)" -v "$V:/trial" rust:1.98.1-bookworm cp /usr/bin/git /trial/bin/
cd "$V"
python3 -B prepare.py
mkdir cargo
date -Iseconds
