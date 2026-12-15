# SG56 · Second control after the mutation check

2026-12-15 13:32 UTC. The first fault at 48eab20 passed all original
tests and produced SAT with seven differences, including input 4
[1,0,0,1,0]. The native mutation gate also refused. Its change from
less-than-or-equal to less-than survived. Keep the failed prediction
that all ordinary checks would stay green. The assertion in check.sh
correctly stopped scoring.

Freeze a second source control before applying it. Change the same
zero check to equality with one. This models an off-by-one literal
using the original operator, with the same single-trial defect and
an additional library boundary at zero. Keep the same interpreter,
native thresholds, inputs, plans, budgets, candidate and no new tests
until both unprotected comparisons finish. Require the distinguishing
result on a positive trial count as well as exact replay of any solver
assignment. Pin both zero and one in one tests-only change. Repeat
both faulty checks under protection. Test the original clean reduction
as the first repair. Any further ordinary refusal on the unprotected
control leaves the added detection claim open.
