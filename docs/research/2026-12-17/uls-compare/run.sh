set -eu
image=sha256:93ce27a88655056a51dbdd8f5f2d7ddc071c7b0070fb288a37b5a285fc83971e
run(){ docker run --rm --network none --cpus 2 --memory 2g -u "$(id -u):$(id -g)" "$@"; }
cd "$W"
run -v "$W:/trial" -v "$K:/kit:ro" -w /trial "$image" timeout 20 python3 -B /kit/prepare.py
run -i -v "$K/compare.py:/reader.py:ro" -w /empty "$image" timeout 20 python3 -IB /reader.py < in > out
run -v "$W:/trial:ro" -v "$K:/kit:ro" -w /trial "$image" timeout 20 python3 -B /kit/audit.py
