set -eu
cd "$V"
docker run --rm --cpus=2 --memory=2g --network=none --user "$(id -u):$(id -g)" -e HOME=/tmp -e PYTHONDONTWRITEBYTECODE=1 -e PATH=/trial/bin:/usr/local/bin:/usr/bin:/bin -w /trial -v "$V:/trial" "$(head -1 images.txt)" python -u "$2.py" "$1" > "$1-$2.log" 2>&1 || { tail -18 "$1-$2.log";exit 1; }
tail -8 "$1-$2.log";date -Iseconds
