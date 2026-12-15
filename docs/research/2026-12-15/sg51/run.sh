#!/usr/bin/env bash
set -euo pipefail
s=docs/research/2026-12-15
d=${TRIAL:?}
w=$d/sg46
out=$w/results
cp "$s/sg51/challenge.py" "$w/"
cp "$w/adapter.sha256" "$out/"
cp -r "$w/edits" "$out/"
(cd "$w" && sha256sum bind verify schedule discover core cargo-nextest criterion.py lower.py check.py main.bundle > results/runtime.sha256)
# Compare SG50's expected seven hashes with the completed live state.
sed -e 's/^clean = .*/clean = subprocess.check_output(["git", "rev-parse", "step\/replies"], cwd=repo, text=True).strip()/' \
    -e 's|^current = .*|current = root / "live/active.json"|' \
    -e '/^    pins = dict/,$d' "$s/sg50/capture.py" > "$w/capture.py"
cat >> "$w/capture.py" <<'PY'
    pins = read(current)
    assert pins["files"] == files and pins["revision"] == revision and pins["id"] == 3
    assert pins["base"] == git("rev-parse", "main") and pins["plan"] == digest(plan)
    assert pins["declaration"] == digest(archive / "protected.json")
    write(contract, dict(pins=pins, clean=clean, base=pins["base"], candidate=revision,
                         declaration=declaration, directory=directory, ledger=ledger,
                         files=sorted(files), format="Native"))
    return pins
PY
# Preserve the SG50 simulated supersession separately from the real interruption.
day=$(python3 -c 'import json,sys; print(json.load(open(sys.argv[1]))["date"])' "$out/first.ledger")
sed -e 's|verifier/target/debug/verify|verify|' -e 's|action, current, plan, date|action, current, root / "current.json", date|' \
    -e "s/date=\"2026-12-15\"/date=\"$day\"/" \
    -e 's|^    write(current, pins)$|    current.write_bytes((root / "live/3/end.json").read_bytes())|' \
    -e 's/ed517e1/changed-query/' -e 's/49b1c6b/changed-declaration/' \
    -e '/^def run()/,$d' "$s/sg50/exercise.py" > "$w/exercise.py"
TRIAL="$w" bash docs/research/2026-12-14/sg20/container.sh python3 -Bu challenge.py > "$w/out/decisions.log" 2>&1
