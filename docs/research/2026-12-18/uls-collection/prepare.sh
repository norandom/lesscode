set -eu
cp "$K"/{live.py,observe.py,trace.mjs,crossing.py} "$W/kit/"
sed -i 's/540-sum/720-sum/;s/1500-limit/1800-limit/' "$W/kit/common.py"
