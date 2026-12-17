set -euo pipefail
(cd "$P" && sha256sum --quiet -c SHA256SUMS)
cp "$P/omission.json" "$W/prior/"
(cd "$W" && sha256sum --quiet -c first.sha256)
sed 's/if live or data:/if key not in ("plain", "original", "single", "challenges"):/' "$W/kit/study.py" > "$W/kit/continue.py"
K="$W/kit" bash "$P/run.sh" timeout 160 python3 -u /kit/continue.py live
