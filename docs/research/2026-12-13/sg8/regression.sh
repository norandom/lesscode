set -eu
jq -r '"(set-logic QF_LIA)", (.symbols[] | "(declare-const \(.name) Int) (assert (and (<= \(.min) \(.name)) (<= \(.name) \(.max))))"), (.arms[:3][] | "(define-fun \(.label) () Int \(.expression))"),"(push) (assert (distinct base shared)) (check-sat) (pop) (assert (distinct base rounding)) (check-sat)"' rust.json > regression.smt2
jq '.pins[0].sha256 = ("0"*64)' n0.json > stale.json
