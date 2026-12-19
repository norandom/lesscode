set -euo pipefail
test "$(git rev-parse HEAD:native)" = 27f862cd337f99c74892f25db69a18da6f3715df
before=10822e1ca0be16c1230bd3e43f0a7f07b7f1fc2d7f47ef4a224fc4a86ad1cc48
after=f1716c33d0941d296868c5e412cd664888e10afd5acca8dc90950e21b84a6846
test ! -e "$F"
mkdir -p "$F/bin" "$F/$P" "$F/prior"
date -Iseconds > "$F/start"
install -m 755 "$V/core357" "$F/bin/lesscode-core"
echo "$after  $F/bin/lesscode-core" | sha256sum -c -
(cd "$D";sha256sum --quiet -c SHA256SUMS)
tar xf "$D/results.tar.xz" -C "$F/prior"
cp .kiro/specs/unified-language-support/verification/observed/{verify,five,worker}.py "$F/"
sed "s|cd /trial/entry|cd /trial/entry/$P|;s|core=\$PWD/bin|core=/trial/entry/bin|;s|/trial/five.py|/trial/entry/five.py|;s|/trial/verify.py|/trial/entry/verify.py|" "$D/interfaces.sh" > "$F/interfaces.sh"
for script in setup migration;do
    sed "s/$before/$after/g" "$D/$script.sh" > "$F/$script.sh"
done
sed '/^offline python3 -Bu .*audit.py/,$d' "$D/live.sh" > "$F/live.sh"
cat >> "$F/live.sh" <<'END'
cp "$D/diagnose.py" "$K"
offline env LESSCODE_REVIEW_REVISION="$p" python3 -Bu /kit/diagnose.py > "$W/diagnosis.log"
date -Iseconds
END
