#!/bin/bash
set -euo pipefail

repo_root=$(pwd)
research="$repo_root/docs/research/2026-12-18"
receiver="$repo_root/docs/research/2026-12-17/uls-receivers"
trial_root=/home/mc/.cache/lesscode/uls-native-partial-overlay-318
mkdir -p "$trial_root/sessions" "$trial_root/jobs/py"
git clone --quiet "$research/uls-compact-receipt/session.bundle" "$trial_root/sessions/py"
git -C "$trial_root/sessions/py" reset --hard --quiet bc58c51

K="$trial_root/kit" W="$trial_root" bash "$receiver/run.sh" \
  sh -c 'cd /trial/sessions/py && /trial/tools/core step check --declaration .kiro/specs/trial/step.json --work /trial/jobs/py/complete --workers 1' \
  > "$research/uls-native-partial-overlay/complete.check.log" 2>&1
K="$trial_root/kit" W="$trial_root" bash "$receiver/run.sh" \
  /trial/tools/core step record --repo /trial/sessions/py --declaration .kiro/specs/trial/step.json \
  > "$research/uls-native-partial-overlay/complete.record.log" 2>&1
git -C "$trial_root/sessions/py" add .kiro/specs/trial/evidence.json .kiro/specs/trial/verdict.json .kiro/ledger.jsonl
GIT_AUTHOR_NAME=Codex GIT_AUTHOR_EMAIL=codex@localhost GIT_COMMITTER_NAME=Codex GIT_COMMITTER_EMAIL=codex@localhost \
  git -C "$trial_root/sessions/py" commit -qm 'publish checked compact evidence'
K="$trial_root/kit" W="$trial_root" bash "$receiver/run.sh" \
  /trial/tools/core step guard --repo /trial/sessions/py --branch main --revision HEAD \
  > "$research/uls-native-partial-overlay/complete.guard.log" 2>&1

git -C "$trial_root/sessions/py" branch -m main complete
git -C "$trial_root/sessions/py" switch -qc main cb2539a
python3 - <<'PY'
from pathlib import Path
p=Path('/home/mc/.cache/lesscode/uls-native-partial-overlay-318/sessions/py/more_itertools/more.py')
with p.open('ab') as f:f.write(b'\n# R397 unresolved-fault candidate\n')
PY
git -C "$trial_root/sessions/py" add more_itertools/more.py
GIT_AUTHOR_NAME=Codex GIT_AUTHOR_EMAIL=codex@localhost GIT_COMMITTER_NAME=Codex GIT_COMMITTER_EMAIL=codex@localhost \
  git -C "$trial_root/sessions/py" commit -qm 'leave protected cursor fault unresolved'
set +e
K="$trial_root/kit" W="$trial_root" bash "$receiver/run.sh" \
  sh -c 'cd /trial/sessions/py && /trial/tools/core step check --declaration .kiro/specs/trial/step.json --work /trial/jobs/py/partial --workers 1' \
  > "$research/uls-native-partial-overlay/partial.check.log" 2>&1
result=$?
set -e
printf '%s\n' "$result" > "$research/uls-native-partial-overlay/partial.exit"
test "$result" -eq 1
