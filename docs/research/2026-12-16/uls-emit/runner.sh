set -eu
stage=$(cat /trial/current)
export EVIDENCE="/trial/logs/$stage"
arm=base
case "$PWD" in
    /trial/work/emit/step-run/w*/tree|/trial/plain/*) arm=${stage#plain-} ;;
esac
testfile=dist/src/test/failure.test.js
if [ "$2" = build ]; then
    set -- src/*.ts src/test/*.ts
    if [ "$arm" = old ]; then
        # The file already exists with the right bytes. Omit its compiler root.
        mkdir -p dist/src/test
        cp "/trial/truth/fixed/$testfile" "$testfile"
        set -- src/*.ts src/test/v4.test.ts
    fi
    exec /trial/tools/node /kit/emit.cjs --target ES2022 --module NodeNext \
        --moduleResolution NodeNext --strict --skipLibCheck --noEmitOnError \
        --typeRoots /trial/tools/node_modules/@types --types node --outDir dist/src "$@"
fi
case "$arm" in
    missing) mv "$testfile" "$(mktemp "$EVIDENCE/held.XXXXXXXX")" ;;
    early) cp dist/src/test/v4.test.js "$testfile" ;;
esac
case "$stage" in
    plain-*) export WATCH="$EVIDENCE"; exec python3 /kit/select_tests.py "$arm" ;;
esac
exec python3 /prior/watch.py python3 /kit/select_tests.py "$arm"
