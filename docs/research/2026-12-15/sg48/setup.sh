#!/usr/bin/env bash
# Continue in the SG47 scratch parent TRIAL, after the reply run.
set -euo pipefail
day=docs/research/2026-12-14
d=${TRIAL:?}
mkdir "$d/planning"
cp "$d/sg46/schedule" "$d/"
echo "3d23e83b5e6b23b86b75a705bd3fe4cb1173da11199b03117df39be8bf1797cf  $d/schedule" | sha256sum -c -
bash "$day/sg20/container.sh" cargo build --locked --offline --manifest-path verifier/Cargo.toml --bin invoke
bash "$day/sg43/setup.sh"
cd "$d"
mkdir csv
cp -r java/{src,pom.xml,io.jar,GuardReplay.java,compile.sh} csv/
cd csv
git init -qb main
git config user.name Study
git config user.email study@localhost
git add .
git commit -qm 'SG43 sources, observer and build inputs'
git ls-tree HEAD
