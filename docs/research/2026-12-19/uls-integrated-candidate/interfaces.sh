set -eu
cd /trial/entry
core=$PWD/bin/lesscode-core
for language in python javascript typescript java rust
do
  EXPECTED=0 python3 /trial/five.py "$core" "$language" > "$language.log" 2>&1 || { tail "$language.log";continue; }
  python3 /trial/verify.py "$core" "$PWD" "$language" > "$language.inputs" || continue
  tail -1 "$language.log"
done
