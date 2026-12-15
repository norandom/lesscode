#!/usr/bin/env bash
# Keep the check checkout at the repair revision for the interrupted successor.
set -euo pipefail
s=docs/research/2026-12-15
w=${TRIAL:?}/sg46
git clone -q -b step/replies "$w/reply" "$w/repo"
git -C "$w/repo" branch main origin/main
git -C "$w/repo" config user.name Study
git -C "$w/repo" config user.email study@localhost
# Make both challenge commits. R282 already records native query acceptance.
sed '/^judge query/,$d; s|/trial/reply|/trial/repo|g' "$s/sg49/guard.sh" > "$w/native.sh"
echo 'git bundle create "$r/history.bundle" --branches' >> "$w/native.sh"
TRIAL="$w" bash docs/research/2026-12-14/sg20/container.sh bash native.sh > "$w/results/native.log" 2>&1
