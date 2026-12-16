set -eu
if [ "$2" = build ]; then
    exec /bin/sh /trial/old.sh "$@"
fi
exec python3 /kit/watch.py /bin/sh /trial/old.sh "$@"
