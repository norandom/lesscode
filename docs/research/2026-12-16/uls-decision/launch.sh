# Run from the scratch root. Each name is used just once.
set -eu
sha256sum --quiet -c inputs.sha256
mkdir fresh
for lang in py ts js java rs; do
    image=sha256:93ce27a88655056a51dbdd8f5f2d7ddc071c7b0070fb288a37b5a285fc83971e
    if [[ $lang == java ]]; then
        image=sha256:a23dfdaf46f0fed2a5332565fe504fc02cfe0149ca68f6a58722ab96020cf68d
    fi
    for arm in base equivalent restored fault line; do
        if [[ $arm == line && $lang != java ]]; then continue; fi
        label=$lang-$arm
        dir=$PWD/fresh/$label
        mkdir "$dir"
        run=$(awk -v key="$label" '$1==key {print $2}' schedule)
        test -n "$run"
        echo "$run" > "$dir/run"
        date -u +%FT%T.%NZ > "$dir/start"
        code=0
        mkdir "$dir/output"
        docker run --rm --network none --user "$(id -u):$(id -g)" --memory 2g --cpus 2 \
          -v "$PWD/kit-b:/kit:ro" -v "$PWD/arms:/inputs/arms:ro" \
          -v "$PWD/tools:/tools:ro" -v "$PWD/deps:/deps:ro" -v "$dir/output:/results" \
          "$image" timeout 45 sh /kit/arm.sh "$lang" "$arm" arms sample \
          > "$dir/out" 2> "$dir/err" || code=$?
        date -u +%FT%T.%NZ > "$dir/end"
        echo "$code" > "$dir/status"
        echo "$label $code"
        test "$code" = 0
        cmp "$dir/out" "results/$lang-$arm-arms-sample/out"
    done
done
sha256sum --quiet -c inputs.sha256
