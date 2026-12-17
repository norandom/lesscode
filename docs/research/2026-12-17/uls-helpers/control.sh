set -eu
lang=$1
case "$lang" in
    js|ts) helper=loader.mjs; comment='//' ;;
    py) helper=native_events.py; comment='#' ;;
    java|rs) helper=compiled.py; comment='#' ;;
esac
for mode in scope partial absent substitute; do
    mount="$W/kit"
    case "$mode" in
        absent|substitute)
            mount="$W/$lang-$mode"
            mkdir "$mount"
            cp "$W/kit/"{runner.sh,filters.py,common.py,depend.py} "$mount/"
            if [ "$mode" = substitute ]; then
                cp "$W/kit/$helper" "$mount/"
                printf '\n%s changed\n' "$comment" >> "$mount/$helper"
            fi ;;
    esac
    K="$mount" bash "$P/run.sh" python3 -Bu /kit/depend.py "$lang" "$mode"
done
