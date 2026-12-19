set -eu
date -Iseconds > "$V/start"
bash "$K/setup.sh"
bash "$D/uls-protected-workers/stage.sh"
git archive 7e67ed28 native .kiro/vocabulary.toml .kiro/complexity-budgets.json | tar xf - -C "$V"
cp "$D/uls-native-attempts/probe.py" "$V/upstream.py"
tar xOf "$K/results.tar.xz" records.json > "$V/ordinary.json"
for lang in js py
do
  tar xOf "$D/uls-protected-workers/results.tar.xz" raw/$lang-chain.json > "$V/$lang-chain.json"
  bash "$K/install.sh" "$lang"
done
cd "$V"
mkdir bin
docker run --rm --cpus=2 --memory=2g --network=none --user "$(id -u):$(id -g)" -v "$V:/trial" "$(tail -1 images.txt)" cp /usr/local/bin/node /trial/bin/
mv js/node_modules node_modules
sed '/^image = Path/,$d' protect.py > inputs.py
sha256sum bin/node capture_worker.py watch.cjs inputs.py *.json > setup.sha256
date -Iseconds
