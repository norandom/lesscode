set -euo pipefail
D=$PWD/docs/research/2026-12-18
P=$D/uls-inventory/dist
J=$D/uls-js-original/evidence
date -Iseconds
(cd "$P"
sha256sum --quiet -c SHA256SUMS)
cd "$V"
mkdir py js raw
tar xzf "$P/py.tgz" --strip-components=1 -C py
tar xzf "$P/js-src.tgz" --strip-components=1 -C js
cp "$J/package-lock.json" js/
sha256sum py/{more_itertools/more.py,tests/test_more.py} js/{index.js,test.js,package*.json} > inputs.txt
cp js/index.js js/namesake.js
cp py/more_itertools/more.py py/namesake.py
for lang in js py; do
  cp -r "$lang" "$lang-clean"
done
docker image inspect python:3.12-slim node:16.20.2-bullseye-slim --format '{{.Id}}' > images.txt
