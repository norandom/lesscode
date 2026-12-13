# Run from the repository root with a new trial directory.
set -eu
D=${TRIAL:?set TRIAL to a new absolute directory}
P=$PWD/docs/research/2026-12-13
mkdir "$D"
mkdir "$D/src" "$D/bin"
if [ -d "$HOME/.cargo/registry/cache" ] && [ -d "$HOME/.cargo/registry/index" ]; then
    mkdir -p "$D/cargo/registry"
    cp -r "$HOME/.cargo/registry/cache" "$HOME/.cargo/registry/index" "$D/cargo/registry/"
fi
git archive 69d876445e4b2596b99f712bfc7555cb7c86829f model native .kiro/vocabulary.toml | tar xf - -C "$D/src"
cp "$(command -v lesscode-core)" "$(command -v cargo-nextest)" "$P/sg11/core" "$D/bin/"
chmod +x "$D/bin/core"
curl -fsSL https://deb.debian.org/debian/pool/main/g/glibc/libc6_2.41-12+deb13u5_amd64.deb -o "$D/libc.deb"
curl -fsSL https://deb.debian.org/debian/pool/main/z/z3/z3_4.8.12-3.1_amd64.deb -o "$D/z3.deb"
(cd "$D" && sha256sum -c "$P/sg11/inputs.sha256")
container() {
    network=$1
    shift
    docker run --rm --network "$network" -u "$(id -u):$(id -g)" \
        -v "$D:/trial" -v "$P:/day:ro" -w /trial -e CARGO_HOME=/trial/cargo \
        -e CARGO_TARGET_DIR=/trial/target -e CARGO_PROFILE_DEV_DEBUG=0 \
        -e CARGO_PROFILE_TEST_DEBUG=0 -e HOME=/trial \
        -e PATH=/trial/bin:/usr/local/cargo/bin:/usr/local/bin:/usr/bin:/bin \
        rust:1.98.1-bookworm "$@"
}
for lock in src/model src/native deps; do
    if [ "$lock" = deps ]; then
        mkdir -p "$D/deps/src"
        cp "$P/sg6/Cargo.toml.example" "$D/deps/Cargo.toml"
        cp "$P/sg6/Cargo.lock.example" "$D/deps/Cargo.lock"
        touch "$D/deps/src/main.rs"
    fi
    container bridge cargo fetch --locked --manifest-path "$lock/Cargo.toml" --target x86_64-unknown-linux-gnu
done
