# Replay the protected native controls

The [frozen gate](protocol.md) uses [R409](../uls-protected-workers/README.md)
as the independent oracle. The [R413 kit](../uls-native-attempts/README.md)
supplies the test launcher and unchanged installed runtimes.

For offline replay from the repository root set V to a fresh absolute
directory under ~/.cache/lesscode. The upstream archives, lock and
observer are in this repository. Only the image IDs are needed from
Docker for setup.

```bash
set -eu
export V
D=$PWD/docs/research/2026-12-18
T=$D/uls-native-protection
(cd "$T" && sha256sum --quiet -c SHA256SUMS)
bash "$D/uls-selected-workers/setup.sh"
bash "$D/uls-protected-workers/stage.sh"
cp "$D/uls-protected-workers/results.tar.xz" "$V/oracle.tar.xz"
cp "$T/audit.py" "$V/"
cd "$V"
tar xf "$T/results.tar.xz"
sha256sum --quiet -c inputs.txt
python3 -B audit.py
sha256sum --quiet -c report.sha256
```

For fresh execution use a separate empty V, a locked 4f8f4934 debug
build and TOOLS pointing to a verified R413 tool directory. The old
working copies never participate. Run from the repository root.

```bash
set -eu
export V TOOLS
T=$PWD/docs/research/2026-12-18/uls-native-protection
bash "$T/stage.sh"
cd "$V"
mkdir -p bin pip node_modules
for lang in js py
do
  docker run --rm --cpus=2 --memory=2g --network=none --user "$(id -u):$(id -g)" \
    -e HOME=/tmp -e PYTHONDONTWRITEBYTECODE=1 -w /trial -v "$V:/trial" \
    -v "$TOOLS/bin:/trial/bin:ro" -v "$TOOLS/pip:/trial/pip:ro" \
    -v "$TOOLS/node_modules:/trial/node_modules:ro" "$(head -1 images.txt)" python execute.py "$lang"
done
python3 -B audit.py
```

The recorded run started both languages independently. Each used its
own upstream project, worker directories, test adapter and attempts.
Inspect the exported inventory, command and receipt for each stage.
The audit derives history externally and makes no ledger entry.
