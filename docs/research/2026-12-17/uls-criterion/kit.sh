set -euo pipefail
mkdir "$W/kit"
cp "$K"/{fixtures,study,cursor}.py "$W/kit/"
cp docs/research/2026-12-16/uls-{b/observe.py,c/runner.sh} "$W/kit/"
cp "$HOME/.cache/lesscode/uls-a-evidence/core" "$W/tools/"
(cd "$W" && grep -E ' (tools/core|kit/runner.sh)$' "$C/tools.sha256" | sha256sum --quiet -c -)
