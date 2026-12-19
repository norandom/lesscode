set -euo pipefail
export W="$F/crossing" K="$F/crossing/kit"
X="$Y/uls-reviewed-crossing"
(cd "$X" && sha256sum --quiet -c SHA256SUMS)
mkdir "$W/authority"
tar xf "$X/results.tar.xz" -C "$W/authority" --wildcards 'records/*/manifest'
offline(){ bash "$R/uls-receivers/run.sh" "$@"; }
offline python3 -Bu /kit/review.py > "$W/pin"
p=$(cat "$W/pin")
date -Iseconds
offline env LESSCODE_REVIEW_REVISION="$p" timeout 330 python3 -Bu /kit/cross.py > "$W/live.log"
offline python3 -Bu /kit/narrow.py > "$W/narrow.log"
offline python3 -Bu /kit/audit.py > "$W/audit.log"
offline env LESSCODE_REVIEW_REVISION="$p" python3 -Bu /kit/join.py > "$W/join.json"
date -Iseconds
