set -eu
cd "$V"
lang=$1
image=$(sed -n '1p' images.txt)
cmd='python -m pip install --target /trial/pip --no-cache-dir --disable-pip-version-check pytest==8.3.4 pytest-xdist==3.6.1'
if test "$lang" = js; then
  image=$(sed -n '2p' images.txt)
  cmd='npm ci --ignore-scripts --no-audit --no-fund'
fi
timeout 240 docker run --rm --cpus=2 --memory=2g -u "$(id -u):$(id -g)" -e HOME=/tmp -v "$V:/trial" -w "/trial/$lang" "$image" sh -ec "$cmd" > "raw/install-$lang.log" 2>&1
