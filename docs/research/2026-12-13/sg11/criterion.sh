set -eu
candidate=$PWD
cd "$SG_OUT"
exec >criterion.log 2>&1
(cd /trial && sha256sum -c /day/sg11/inputs.sha256)
mkdir base edit
git -C /trial/src archive main | tar xf - -C base
git -C /trial/src archive HEAD | tar xf - -C edit
# Require the actual tested project inputs in the step worker to match HEAD.
for path in model/src model/tests native/src model/Cargo.lock model/Cargo.toml; do
    diff -qr "edit/$path" "$candidate/$path"
done
cp "$candidate/model/src/measure.rs" edit/model/src/
cp "$candidate/model/src/guard.rs" edit/model/src/
for arm in base edit; do
    mkdir -p "$arm/model/examples"
    cp /trial/observer/model/examples/sg6.rs "$arm/model/examples/"
    cargo build --locked --manifest-path "$arm/model/Cargo.toml" --example sg6
    cp /trial/target/debug/examples/sg6 "$arm/run"
done
exec /trial/target/debug/sg6-lower
