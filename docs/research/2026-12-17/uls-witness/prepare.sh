set -eu
cd "$W"
mkdir -p prior
tar xf "$U/records.tar.xz" -C prior --wildcards 'records/*/base/manifest' 'records/*/base/regression.*' 'records/*/fault/regression.*'
cp "$K"/*.py "$K/watch.mjs" "$L/uls-c/runner.sh" kit/
{ echo "runner = open('/kit/runner.sh').read()"; sed -n '/^def script(/,/^    return src/p' "$U/compare.py"; } > kit/filters.py
python3 - <<'PY'
from pathlib import Path
import hashlib,json
files = ['tools/node','tools/cargo-nextest','tools/openjdk/bin/java','tools/openjdk/bin/javac',
         'tools/node_modules/typescript/lib/typescript.js','digest','kit/runner.sh','kit/filters.py']
files += sorted(str(p) for p in Path('tools/jars').glob('*.jar'))
Path('kit/identity.json').write_text(json.dumps({p:hashlib.sha256(Path(p).read_bytes()).hexdigest() for p in files}))
PY
