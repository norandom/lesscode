set -eu
for n in 0 1 2 3 4; do
 (
 cd "run$n"
 awk '/^sat$/{i++;next} {gsub(/[()]/,"");print i-1,$1,$2}' census.txt > ../predictions
 jq -nr --slurpfile b all-base.json --slurpfile c all-clean.json --slurpfile d all-changed.json '
   range(0; ($b[0].reports|length)) as $i |
   [["base",$b],["clean",$c],["changed",$d]][] |
   .[1][0].reports[$i] as $v | "\($v.id) arm_\(.[0]) \($v.value)"' > ../actual
 diff -u ../predictions ../actual
 jq -e --argjson n "$n" --slurpfile b all-base.json --slurpfile c all-clean.json --slurpfile d all-changed.json '
   $b[0].reports as $x | $d[0].reports as $y |
   [range(0;($x|length)) | select($x[.].trace != $y[.].trace)] as $ids |
   ($x|length) as $size |
   if ($size == pow(3;$n)) and ($x == $c[0].reports) and
      ([$x,$y]|all((map(.word)|unique|length)==$size and all((.trace|length)==($n+1)))) and
      (.comparisons[0].solver=="unsat") and (.comparisons[0].report_differences==0) and
      (.comparisons[1].difference_ids==$ids) and
      (if $n<3 then ($ids==[] and .comparisons[1].solver=="unsat") else
        (.comparisons[1].solver=="sat" and .comparisons[1].witness.reproduced and
          ($n!=3 or ($ids==[5] and $x[5].word=="hasNext,close,next"))) end) and
      (.comparisons|all(.unexplained_ids==[] and .report_differences==.modeled_differences))
   then {length:$n,checked:($size*3),differences:$ids} else error("failed") end' result.json
 )
done
