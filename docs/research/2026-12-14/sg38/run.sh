#!/usr/bin/env bash
set -euo pipefail
day=docs/research/2026-12-14
s="$day/sg38"
: "${TRIAL:?use a fresh absolute path under the lesscode cache}"
export STREAM_TRIAL="${STREAM_TRIAL:-$TRIAL-stream}"
bash "$day/sg28/setup.sh"
bash "$s/setup.sh"
cp "$s"/*.py "$s"/{regression.rs,start.sh,pins.sh} "$TRIAL/"
container="$day/sg20/container.sh"
TRIAL="$STREAM_TRIAL" bash "$day/sg37/run.sh" > "$TRIAL/stream.log" 2>&1
cp "$s/pins.sh" "$STREAM_TRIAL/"
cp "$day/sg36/regression.rs" "$STREAM_TRIAL/pin.rs"
TRIAL="$STREAM_TRIAL" bash "$container" bash pins.sh
bash "$container" bash start.sh > "$TRIAL/start.log" 2>&1
bash "$container" python3 campaign.py direct > "$TRIAL/direct.log" 2>&1
bash "$container" python3 campaign.py cli guard write skip branch early repair > "$TRIAL/cli.log" 2>&1
for action in protect challenge replay; do
    bash "$container" python3 "$action.py" > "$TRIAL/$action.log" 2>&1
done
bash "$s/collect.sh"
bash "$container" python3 audit.py results/sg38
