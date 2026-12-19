set -euo pipefail
export W=$F/crossing X=$Y/uls-reviewed-crossing
mkdir "$W"
sed -e 's/\$V/\$W/g' -e '/^cp .*core-335/c cp "$F/bin/lesscode-core" tools/core' \
    -e 's/9f0f4830d3dc9cd361f2fdda0233c5b8f437eb790cdd863dcdb75043511cb11e/10822e1ca0be16c1230bd3e43f0a7f07b7f1fc2d7f47ef4a224fc4a86ad1cc48/' \
    "$X/setup.sh" > "$F/inputs.sh"
bash "$F/inputs.sh"
cp "$X/narrow.py" "$W/kit"
cp "$D"/{review,join}.py "$W/kit"
python3 "$D/prepare.py" "$W/kit"
