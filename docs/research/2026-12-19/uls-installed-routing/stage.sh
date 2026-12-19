set -euo pipefail
date -Iseconds > "$V/start353"
mkdir "$Z"
git archive bac92016 native model .kiro/vocabulary.toml .kiro/complexity-budgets.json .dagger dagger.json tools docs/examples/report-set docs/research/2026-12-15/sg56/{receipts.tar.xz,domain.rs} docs/experiments/annotation-driver/pack-guide-v3.md |tar xf - -C "$Z"
(cd "$V";sha256sum --quiet -c evaluated352)
cp -r "$V/native/src/." "$Z/native/src/"
cp "$V/oracle.json" "$Z/native/tests/fixtures/oracle.json"
for l in py js;do
  git -C "$V/new-$l/$l" bundle create "$Z/native/tests/fixtures/$l.bundle" refs/heads/main
done
cd "$Z"
sed -i 's|"/trial/oracle.json"|"../../tests/fixtures/oracle.json"|' native/src/step/publication.rs
sed -i 's|"/trial/oracle.json"|"../../../tests/fixtures/oracle.json"|' native/src/adapters/driver/selected.rs
sed -i '/pub(super) fn overridden(.*Result<Entry, String> {/a\    if attempt::trial::active(c) { return Err("concrete review requires complete observation".into()); }' native/src/step/record.rs
grep -q 'concrete review requires' native/src/step/record.rs
cp "$I/observed_override.rs" native/tests/
docker run --rm -v "$Z:/package" -w /package rust:1.98.1-bookworm bash -ec 'rustup component add rustfmt;setpriv --reuid "$1" --regid "$2" --clear-groups cargo fmt --manifest-path native/Cargo.toml --all' run "$(id -u)" "$(id -g)"
wc -l native/src/{step/{attempt,publication},adapters/driver/{selected,run_command}}.rs
