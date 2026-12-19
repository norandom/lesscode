set -eu
cd "$V"
h=$V/new-$1
docker run --rm --cpus=2 --memory=2g --network=none --user "$(id -u):$(id -g)" -e HOME=/tmp -e PYTHONDONTWRITEBYTECODE=1 -e PATH=/trial/bin:/usr/local/bin:/usr/bin:/bin -w /trial -v "$h:/trial" -v "$V/core:/trial/core:ro" -v "$V/bin:/trial/bin:ro" -v "$V/pip:/trial/pip:ro" -v "$V/node_modules:/trial/node_modules:ro" -v "$V/base:/trial/base:ro" "$(head -1 images.txt)" python -u run.py "$1" > "$h/execution.log" 2>&1 || { tail -18 "$h/execution.log";exit 1; }
tail -8 "$h/execution.log";date -Iseconds
