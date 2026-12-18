# Replaying the original native attempts

Use a fresh private directory V under ~/.cache/lesscode and the
[protocol](protocol.md). From the repository root, offline verification
requires the R406 images locally for setup metadata. No test run or
dependency install is needed to audit the saved events.

```bash
set -eu
export V
D=$PWD/docs/research/2026-12-18
K=$D/uls-selected-workers
T=$D/uls-native-attempts
(cd "$T" && sha256sum --quiet -c SHA256SUMS)
bash "$K/setup.sh"
cp "$K/results.tar.xz" "$V/reference.tar.xz"
cp "$T"/*.py "$V/"
cd "$V"
tar xf "$T/results.tar.xz"
sha256sum --quiet -c inputs.txt
python3 -B audit.py
sha256sum --quiet -c report.sha256
```

For live reproduction use a separate empty V. Start with the same
setup, scripts and reference archive before extracting any results.
Use a locked debug build of acdc445b in Rust 1.98.1. The trial used
the Python 3.12 image for both native calls. Node 16's own Bullseye
image lacks the required glibc versions. Copy its executable unchanged.

```bash
cp "$K/capture.py" capture_worker.py
cp "$K/watch.cjs" .
cp "$CORE" core
docker_args=(--rm --cpus=2 --memory=2g --network=none --user "$(id -u):$(id -g)" -v "$V:/trial")
mkdir bin
docker run "${docker_args[@]}" "$(tail -1 images.txt)" cp /usr/local/bin/node /trial/bin/
for lang in py js
do
  bash "$K/install.sh" "$lang"
done
mv js/node_modules node_modules
for lang in js py
do
  docker run "${docker_args[@]}" -e HOME=/tmp -e PYTHONDONTWRITEBYTECODE=1 -w /trial "$(head -1 images.txt)" python select_run.py "$lang"
done
python3 -B audit.py
```

Only the two installs need network access. The archive includes the
image IDs, digests, raw invocations and reviewed report. Compare event
contents and outcomes across live runs. Identifiers and times vary.
