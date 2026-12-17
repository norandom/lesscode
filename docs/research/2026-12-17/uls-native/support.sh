set -eu
cp "$K"/*.py "$K/loader.mjs" "$W/kit/"
sed '/^def patch(/,/^def build(/{ /^def build(/!d; }
s/cmd.replace('"'--lib --test smoke'"'/cmd.replace('"'--no-fail-fast --lib --test smoke'"'/' "$X/compiled.py" > "$W/kit/compiled.py"
