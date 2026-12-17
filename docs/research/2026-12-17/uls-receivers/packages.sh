set -euo pipefail
uv pip install --offline --target "$W/tools/py" --python-version 3.11 --no-compile --no-deps \
    pytest==9.1.1 pytest-xdist==3.8.0 execnet==2.1.2 iniconfig==2.3.1 \
    packaging==26.4 pluggy==1.7.0 pygments==2.21.0
(cd "$W" && find tools/py -type f -name '*.py' -print0 | LC_ALL=C sort -z | xargs -0 sha256sum | sha256sum) > "$W/digest"
cmp "$W/digest" "$B/../uls-cursor/python.sha256"
