set -euo pipefail
mkdir -p "$v"/{typescript,evidence}
date -Iseconds |tee "$v/evidence/start"
tar xOf docs/research/2026-12-16/uls-a/inputs.tar.xz corpus/ts/package-lock.json > "$v/lock.json"
cp "$HOME/.cache/lesscode/uls-binding-347-evidence/lesscode-core" "$v/core"
cd "$v"
docker image inspect --format '{{.Id}}' rust:1.98.1-bookworm python:3.12-slim node:16.20.2-bullseye-slim eclipse-temurin:21-jdk > evidence/images
curl -fsSL --max-time 60 https://registry.npmjs.org/typescript/-/typescript-5.0.4.tgz -o typescript.tgz
test "sha512-$(openssl dgst -sha512 -binary typescript.tgz |openssl base64 -A)" = "$(python3 -c 'import json;print(json.load(open("lock.json"))["packages"]["node_modules/typescript"]["integrity"])')"
tar -xf typescript.tgz --strip-components=1 -C typescript
sha256sum core typescript.tgz lock.json > evidence/setup.sha256
timeout 60 docker run --rm --cpus=2 --memory=2g -u "$(id -u):$(id -g)" -v "$v:/w" -e HOME=/tmp "$(sed -n 2p evidence/images)" python -m pip install --no-cache-dir --disable-pip-version-check --target /w/pip pytest==8.3.4 pytest-xdist==3.6.1 >evidence/install.log
date -Iseconds
