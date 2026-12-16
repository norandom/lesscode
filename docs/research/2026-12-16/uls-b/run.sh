# Run from the prepared scratch directory. Pass the evidence kit directory first.
set -eu
kit=$(realpath "$1")
stage=$2
rust=sha256:93ce27a88655056a51dbdd8f5f2d7ddc071c7b0070fb288a37b5a285fc83971e
jdk=sha256:a23dfdaf46f0fed2a5332565fe504fc02cfe0149ca68f6a58722ab96020cf68d
flags=(--rm --network none --user "$(id -u):$(id -g)" --memory 2g --cpus 2
       -v "$kit:/kit:ro" -v "$PWD:/inputs:ro" -v "$PWD/tools:/tools:ro" -v "$PWD/deps:/deps:ro")
sha256sum --quiet -c "$kit/inputs.sha256"
mkdir -p results
if [[ $stage == scopes ]]; then
    mkdir results/static
    docker run "${flags[@]}" -v "$PWD/results/static:/results" -w /inputs "$rust" \
        python3 /kit/scope.py > results/static/log
    exit
fi
for lang in py ts js java rs; do
    image=$rust
    if [[ $lang == java ]]; then image=$jdk; fi
    for arm in base equivalent fault line restored; do
        if [[ $arm == line && $lang != java ]]; then continue; fi
        for kind in arms trace; do
            mode=sample
            if [[ $stage == challenge ]]; then
                if [[ $arm != base || $kind != arms ]]; then continue; fi
                mode=challenge
            fi
            name=$lang-$arm-$kind-$mode
            if [[ -n ${ONLY:-} && $name != $ONLY ]]; then continue; fi
            dir=$PWD/results/$name
            mkdir "$dir"
            date -u +%FT%T.%NZ > "$dir/start"
            code=0
            docker run "${flags[@]}" -v "$dir:/results" "$image" \
                timeout 45 sh /kit/arm.sh "$lang" "$arm" "$kind" "$mode" \
                > "$dir/out" 2> "$dir/err" || code=$?
            echo "$code" > "$dir/status"
            date -u +%FT%T.%NZ > "$dir/end"
            echo "$name $code"
        done
    done
done
