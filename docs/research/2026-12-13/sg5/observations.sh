# In /trial, prepare the per-case observations for either experiment.
set -eu
case "$1" in
    sg4) mutant=fault.jsonl; out=observed.tsv;;
    sg5) mutant=round.jsonl; out=sg5/observed.tsv;;
    *) exit 2;;
esac
paste original.jsonl candidate.jsonl "$mutant" | jq -Rr '
  split("\t") | map(fromjson) |
  if ([.[].word] | unique | length) != 1 then error("word") else . end |
  select(.[0].empty == false) |
  [.[0].word, (.[].full | .not_run, .first_passed, .passed, .calls)] | @tsv
' > "$out"
