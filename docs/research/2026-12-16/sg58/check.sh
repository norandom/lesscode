#!/usr/bin/env bash
# From /trial after both plans, with the selected SG57 inputs in old/.
set -euo pipefail
(cd out && sha256sum --quiet -c ../plans.sha256)
suite=$1
fault=$2
case "$suite" in
    original) base=67d9f75 ;;
    protected) base=80daffd ;;
    *) exit 2 ;;
esac
case "$fault" in clean|code|red) ;; *) exit 2 ;; esac
name=$suite-$fault
repo=/trial/$name
work=$repo-work
result=/trial/out/$name
mkdir "$result"
git init -q -b main "$repo"
cd "$repo"
git fetch -q ../old/colored.bundle main
git switch -q -C main "$base"
export GIT_AUTHOR_NAME=Codex GIT_AUTHOR_EMAIL=codex@localhost
export GIT_COMMITTER_NAME=Codex GIT_COMMITTER_EMAIL=codex@localhost
export GIT_AUTHOR_DATE=$(cat ../out/planned)
export GIT_COMMITTER_DATE=$GIT_AUTHOR_DATE
declaration=.kiro/specs/sg57/step.json
mkdir -p "$(dirname "$declaration")"
sed "s/80daffd00e95348e18879cd06194480bdd49439e/$(git rev-parse HEAD)/" \
    ../old/step.json > "$declaration"
cp ../edit/src/color.rs src/color.rs
if [[ $fault != clean ]]; then
    git apply "../old/edit-$fault.patch"
fi
git add "$declaration" src/color.rs
git commit -qm "Check $suite $fault"
git rev-parse HEAD > "$result/revision"
git diff HEAD^ HEAD -- src/color.rs > "$result/change.patch"
cp "$declaration" "$result/"
date -u +%FT%TZ > "$result/start"
code=0
timeout 600 core step check --declaration "$declaration" --work "$work" \
    > "$result/check.log" 2>&1 || code=$?
date -u +%FT%TZ > "$result/end"
echo "$code" > "$result/exit"
cp "$work"/*.json "$result/"
cp .kiro/specs/sg57/verdict.json "$result/"
for log in "$work"/step-run/first-run-*.log; do
    if [[ -f $log ]]; then cp "$log" "$result/"; fi
done
cat "$result/check.log"
test "$code" -le 1
