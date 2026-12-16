set -eu
stage=$(cat /trial/current)
policy=${stage%%-*}
case "$policy" in clean|list) ;; *) exit 3 ;; esac
if [ "$2" = build ]; then
    exec /bin/sh "/kit/$policy.sh" build
fi
# Only withhold the test on the candidate side after a successful build.
case "$stage:$PWD" in
    *-missing:/trial/work/*/step-run/w*/tree)
        dir=$(mktemp -d "/trial/logs/$stage/withheld.XXXXXXXX")
        mv dist/src/test/failure.test.js "$dir/"
        ;;
esac
exec python3 /prior/watch.py /bin/sh "/kit/$policy.sh" tests
