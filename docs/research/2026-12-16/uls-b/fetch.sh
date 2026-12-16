set -eu
mkdir -p deps tools/node_modules
for pkg in typescript @types/node undici-types; do
    block=$(grep -A4 "    \"node_modules/$pkg\":" corpus/ts/package-lock.json | head -5)
    url=$(echo "$block" | cut -d'"' -f4 | sed -n 3p)
    file=deps/${url##*/}
    curl -fsSL --max-time 60 "$url" -o "$file"
    test "sha512-$(openssl dgst -sha512 -binary "$file" | openssl base64 -A)" = "$(echo "$block" | cut -d'"' -f4 | sed -n 4p)"
    mkdir -p tools/node_modules/$pkg
    tar -xf "$file" --strip-components=1 -C tools/node_modules/$pkg
done
