set -eu
if [ "$1" = build ]; then
    exec /bin/sh /trial/old.sh ts build
fi
set --
for source in src/test/*.test.ts; do
    if [ ! -f "$source" ]; then
        echo 'No test sources' >&2
        exit 2
    fi
    output="dist/${source%.ts}.js"
    if [ ! -f "$output" ]; then
        echo "Missing required output $output" >&2
        exit 2
    fi
    set -- "$@" "$output"
done
exec /trial/tools/node --test "$@"
