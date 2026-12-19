set -euo pipefail
mkdir -p "$V/cargo"
c=$(docker run --rm -d --cpus=6 --memory=6g -v "$V:/trial" -v "$V/cargo:/cargo" -e HOME=/trial -e CARGO_HOME=/cargo -e CARGO_PROFILE_DEV_DEBUG=0 -e CARGO_INCREMENTAL=0 -e PATH=/cargo/bin:/usr/local/cargo/bin:/usr/local/bin:/usr/bin:/bin -w /trial rust:1.98.1-bookworm sleep 5400)
echo "$c" > "$V/container"
docker exec "$c" bash -ec 'rustup component add rustfmt clippy; /usr/sbin/useradd -M -u "$1" trial' run "$(id -u)"
docker exec -u "$(id -u):$(id -g)" "$c" bash tools/install_nextest.sh
