# Run from the repository root with a new trial directory.
set -eu
D=${TRIAL:?set TRIAL to a new absolute directory}
P=$PWD/docs/research/2026-12-13
mkdir "$D"
mkdir "$D/src" "$D/bin"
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
for lock in src/model deps; do
    if [ "$lock" = deps ]; then
        mkdir -p "$D/deps/src"
        cp "$P/sg6/Cargo.toml.example" "$D/deps/Cargo.toml"
        cp "$P/sg6/Cargo.lock.example" "$D/deps/Cargo.lock"
        touch "$D/deps/src/main.rs"
    fi
    container bridge cargo fetch --locked --manifest-path "$lock/Cargo.toml" --target x86_64-unknown-linux-gnu
done
container none sh -ec 'dpkg-deb -x libc.deb glibc; dpkg-deb -x z3.deb z3
sh /day/sg11/preflight.sh
cargo nextest run --locked --manifest-path src/model/Cargo.toml --test measure --no-run
sh /day/sg11/setup.sh'
for arm in rounding repair; do
    status=0
    container none timeout 900 sh /day/sg11/step.sh "$arm" || status=$?
    cp "$D/src/.kiro/specs/trial/"*.json "$D/$arm/"
    grep -E '^(witness|length|full differences)' "$D/$arm/criterion.log"
    case "$arm" in
      rounding) test "$status" = 1; grep -Fx 'full differences 180' "$D/$arm/criterion.log" ;;
      repair) test "$status" = 0; grep -Fx 'full differences 0' "$D/$arm/criterion.log" ;;
    esac
done
container none sh /day/sg11/controls.sh >"$D/controls.log"
cat "$D/controls.log"
sh "$P/sg11/collect.sh"
