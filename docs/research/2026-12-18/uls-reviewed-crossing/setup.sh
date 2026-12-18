set -euo pipefail
L=$PWD/docs/research/2026-12-16
K=$PWD/docs/research/2026-12-17/uls-crossing
(cd "$K"
 sha256sum --quiet -c SHA256SUMS)
cd "$V"
date -Iseconds
mkdir -p kit cargo/registry tools
tar xf "$L/uls-a/inputs.tar.xz"
bash "$L/uls-b/fetch.sh"
tar xf "$L/uls-d/inputs.tar.xz"
sha256sum --quiet -c "$L/uls-d/inputs.sha256"
cp "$HOME/.cache/lesscode/uls-selection-333-335-evidence/core-335" tools/core
cp "$HOME/.nvm/versions/node/v24.22.1/bin/node" tools/
cp "$K"/*.py "$L/uls-d/probe.mjs" kit/
sed 's/^.*  tools\/core$/9f0f4830d3dc9cd361f2fdda0233c5b8f437eb790cdd863dcdb75043511cb11e  tools\/core/' "$K/inputs.sha256" | sha256sum -c -
find tools/node_modules -type f -print0 | LC_ALL=C sort -z | xargs -0 sha256sum | sha256sum | cmp - "$K/modules.sha256"
