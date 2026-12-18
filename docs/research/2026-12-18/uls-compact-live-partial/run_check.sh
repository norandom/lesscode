#!/bin/bash
set -euo pipefail

repo_root=$(pwd)
research="$repo_root/docs/research/2026-12-18"
receiver="$repo_root/docs/research/2026-12-17/uls-receivers"
trial_root=/home/mc/.cache/lesscode/uls-compact-live-partial-317
binary=/home/mc/.cache/lesscode/uls-compact-receipt-283-evidence/core

sha256sum "$binary"
cp "$binary" "$trial_root/tools/core"
mkdir -p "$trial_root/sessions" "$trial_root/jobs/py"
git clone --quiet "$research/uls-compact-receipt/session.bundle" "$trial_root/sessions/py"
git -C "$trial_root/sessions/py" reset --hard --quiet bc58c51
git -C "$trial_root/sessions/py" log -1 --oneline
K="$trial_root/kit" W="$trial_root" bash "$receiver/run.sh" \
  sh -c 'cd /trial/sessions/py && /trial/tools/core step check --declaration .kiro/specs/trial/step.json --work /trial/jobs/py/complete --workers 1'
