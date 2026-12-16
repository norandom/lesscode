set -eu
if [ "$1" = build ]; then
    # Retain this disposable worker's prior emit outside its source tree.
    if [ -d dist ]; then
        previous=$(mktemp -d /trial/retained/build.XXXXXXXX)
        mv dist "$previous/"
    fi
    exec /bin/sh /trial/old.sh ts build
fi
exec /trial/tools/node --test dist/src/test/*.test.js
