set -eu
cd /trial/src
case "$1" in
  rounding) ;;
  repair)
    sed -i 's/observed.not_run > trials.div_ceil(5)/above(observed.not_run, trials, NOT_RUN_AT_MOST)/' model/src/measure.rs
    git commit -qam repair ;;
  *) exit 2 ;;
esac
export SG_OUT="/trial/$1"
mkdir "$SG_OUT"
core step check --repo /trial/src --declaration .kiro/specs/trial/step.json --work /trial/work
