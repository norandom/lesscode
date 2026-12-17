set -eu
lang=$1
trial(){ K="$W/kit" bash "$P/run.sh" "$@"; }
case "$lang" in
    js|ts) trial python3 -Bu /kit/node.py "$lang" ;;
    py|rs|java)
        trial python3 -Bu /kit/other.py "$lang"
        test -f "$W/logs/$lang/unseen/ordered"
        trial python3 -Bu /kit/names.py "$lang" ;;
esac
trial python3 -Bu /kit/challenge.py "$lang"
trial python3 -Bu /kit/capture.py "$lang"
bash "$K/control.sh" "$lang"
