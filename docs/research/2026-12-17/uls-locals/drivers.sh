set -eu
K="$N" bash "$N/support.sh"
(cd "$W"; sha256sum --quiet -c "$N/other.sha256")
K="$N" bash "$N/resume.sh"
(cd "$W"; sha256sum --quiet -c "$N/resumed.sha256")
cp "$K/challenge.py" "$W/kit/"
cp "$N/tests.sh" "$W/kit/test.sh"
sed -i '/^    save(dst\/.request.,req)/a\    for p in req:\n        path=dst/"original"/p\n        path.parent.mkdir(parents=True,exist_ok=True)\n        shutil.copyfile(w/p,path)' "$W/kit/common.py"
sed -i '/^for lang in /,$d' "$W/kit/names.py"
echo "other.exercise(sys.argv[1],'base')" >> "$W/kit/names.py"
sed -i '1i import sys' "$W/kit/names.py"
