set -eu
cd "$W"
sha256sum --quiet -c frozen.sha256
tar xf "$Q/inputs.tar.xz" oracle
sha256sum --quiet -c "$Q/inputs.sha256"
cp "$Q/compare.py" kit/
cp "$K/"*.py kit/
