set -euo pipefail
sha256sum --quiet -c "$K/inputs.sha256"
(cd "$D" && sha256sum --quiet -c SHA256SUMS)
K="$D" bash "$D/setup.sh"
cp "$D"/{heads.txt,build.sh} "$W/kit/"
mkdir "$W/r315"
tar xf "$D/records.tar.xz" -C "$W/r315"
cp "$K/prepare.py" "$W/kit/"
sed -i 's/^def run_check(arm):/def run_check(arm, label=None):/;s/invoke("check-" + arm,/invoke("check-" + (label or arm),/' "$W/kit/run.py"
