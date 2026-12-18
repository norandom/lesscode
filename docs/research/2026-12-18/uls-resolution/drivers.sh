set -eu
cp "$J"/{measure,challenge}.py "$K/controls.py" "$W/kit/"
sed -e '1a from controls import controls,observe' \
    -e '/^    if .gap. in a:return/a\    controls(l,d,w,t,plan,a)' \
    -e '/^    extra=checked/i\    observe(l,x,a,values[0])' "$J/freeze.py" > "$W/kit/freeze.py"
