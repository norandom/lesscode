set -eu
cmp "$K/initial.json" "$W/progress.json"
sed -e 's/tools.mkdir()/tools.mkdir(exist_ok=True)/' -e '/symlink_to/d' \
    -e "s|records=\[\]|records=get(root/'progress.json')\nassert len(records)==225 and records[-1][:6]==[335,'py','old','fresh','guard',3]\nassert 'unknown field' in records[-1][6] and 'worker' in records[-1][6] and 'not a step branch' not in records[-1][6]|" \
    -e '/repo=root/i\        if n!=335:continue' -e "s|root/'clones'|root/'continued'|" \
    -e '/result=subprocess/i\                if (l,reader,control,verb)==("py","old","fresh","guard"):continue' \
    "$K/matrix.py" > "$W/kit/continue.py"
K="$W/kit" bash "$P/run.sh" timeout 80 python3 -Bu /kit/continue.py
