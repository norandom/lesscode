set -eu
cp "$K/worker.py" "$W/kit/"
sed -i '/^            assert current\[key\] == previous\[key\]/i\            if arm == "protected" and side == "step-run.json" and key == "void":\n                from worker import same_stop\n                same_stop(current, previous, path)\n                continue' "$W/kit/run.py"
