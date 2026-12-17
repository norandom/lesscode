set -euo pipefail
cd "$W"
cp -r original alias
sed -i '12cfrom .encoding import want_bytes as convert
336s/want_bytes/convert/' alias/src/itsdangerous/serializer.py
for arm in original equivalent alias fault protected repair; do
    cp "$K/providers.py" "$arm/tests/"
    (cd "$arm" && find src tests pyproject.toml -type f -print0 | LC_ALL=C sort -z | xargs -0 sha256sum) > "logs/$arm.sha"
done
cp "$K/manifest.toml" probe/Cargo.toml
cp "$K/lock.txt" probe/Cargo.lock
cp "$K/join.rs" probe/src/main.rs
mkdir results
