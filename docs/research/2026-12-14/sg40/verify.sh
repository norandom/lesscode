#!/usr/bin/env bash
# Fresh replay of the archived lifecycle without executing project code.
set -euo pipefail
day=docs/research/2026-12-14
s="$day/sg40"
d=${TRIAL:?}
mkdir "$d"
mkdir "$d/results"
tar xf "$s/receipts.tar.xz" -C "$d/results"
r="$d/results/sg39"
(cd "$r" && sha256sum --quiet -c SHA256SUMS)
sha256sum --quiet -c "$r/harness.sha256"
python3 "$day/sg39/audit.py" "$r"
git clone -q --mirror "$r/trials.bundle" "$d/history"
git -C "$d/history" fsck --full --strict --no-dangling
mkdir "$d/sg38"
cp "$r/plan.json" "$d/sg38/"
cp "$r/selected/start.json" "$d/sg38/current.json"
cp "$day"/sg39/{bind,challenge,lifecycle,replay}.py "$d/"
patch -d "$d" -p1 < "$s/sg39.patch"
(cd "$d" && grep -E '  (bind|challenge|lifecycle)\.py$' "$r/runtime.sha256" | sha256sum --quiet -c -)
# Freeze the ledger clock for replay on later dates.
bash "$day/sg20/container.sh" python3 -B -c '
import datetime, json, lifecycle, replay
from bind import out
day = json.loads((out / "control.ledger").read_bytes())["date"]
class Clock(datetime.datetime):
    @classmethod
    def now(cls, tz):
        return cls.fromisoformat(day).replace(tzinfo=tz)
lifecycle.datetime = Clock
controls = json.loads((out / "replay-controls.json").read_bytes())
assert controls["wrong"] == "refused replay base history 0 [0]"
assert controls["query"] == "refused difference query"
assert controls["submitted"][0][0]["system"] == "wrong"
assert controls["actual"][0][0]["system"] == "pick"
replay.run()'
