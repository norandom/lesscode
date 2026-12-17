set -eu
cp "$L/uls-d/probe.mjs" "$W/kit/"
cp "$K/"{bind.cjs,check.py,execute.sh} "$W/kit/"
sed 's/("example.com", " DNS ")/("example.com", " DNS "), (" example.com ", " DNS ")/;s/"fault", "repair"/"fault", "name", "repair"/' "$L/uls-d/run.py" > "$W/kit/run.py"
sed '1a process.argv[3] = process.argv[3].trim();' "$W/frozen/variants/equivalent" > "$W/frozen/variants/name"
