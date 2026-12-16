set -eu
mkdir observations
probe() {
    rc=0
    timeout 30 "$@" > "$dest/$operation.out" 2> "$dest/$operation.err" || rc=$?
    echo "$rc" > "$dest/$operation.status"
}
for variant in original alias rebound implicit explicit; do
    dest=/trial/observations/$variant
    mkdir "$dest"
    cd /trial/variants/$variant
    case "$variant" in
      implicit|explicit)
        operation=scope
        set --
        for file in src/*.ts; do set -- "$@" --file "$file"; done
        probe /trial/core deconvolute measure-scope --lang typescript --root . "$@"
        operation=emit
        probe /trial/node /trial/tools/node_modules/typescript/bin/tsc --target ES2022 \
          --module NodeNext --moduleResolution NodeNext --strict --skipLibCheck --noEmitOnError \
          --typeRoots /trial/tools/node_modules/@types --types node --outDir "$dest/emitted/src" \
          --traceResolution src/*.ts
        if [ -f "$dest/emitted/src/v4.js" ]; then
            cp observe.mjs package.json "$dest/emitted/"
            operation=execute
            probe /trial/node "$dest/emitted/observe.mjs" ts sample
        fi
        ;;
      *)
        operation=discover
        probe /trial/core deconvolute discover --lang python --root . --source-root src \
          --file src/itsdangerous/serializer.py --function loads --test-root tests
        operation=execute
        probe env PYTHONPATH=src python3 -B src/observe.py sample trace
        ;;
    esac
done
