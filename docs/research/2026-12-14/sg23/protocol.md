# SG23 paired transfer to stream comparison

Use the SG22 panel, domain, starts, seeds, charges and decision threshold.
Every call to the compiled clean or training monitor consumes one charge
after the two free clean starts. Retain the queue, clean novelty admission,
gap-directed mutation and scheduled Z3 queries of the prior hybrid.
Replace reply-depth features with a bounded stream model. This is a new
target-specific control, not a byte-for-byte replay of the reply scheduler.

A cell records one sink, baseline event count, candidate event count
and the final payload class on that candidate sink (absent for count zero).
The 192 cells across the three sinks describe input aggregation. Public
feedback also records (sink, finding kind) from the compiled clean monitor.
Retain starts and any clean case exposing a new cell or public feedback
pair in a LibAFL in-memory corpus. Choose parents with its queue scheduler.
For ordinary proposals choose a missing cell uniformly and adjust a parent
to realize it. Every fourth ordinary charge instead changes a single event
or stream length. At charges 33 and 49 choose an unseen cell, use native Z3
to solve a six-slot encoding with dense prefixes, then execute that actual
assignment. Stop on model disagreement or missing evidence. The solver
models stream shape and aggregation, not the complete divergence function.

In the treatment only, after the first clean finding on a candidate-only
sink before charge 30, replay the identical pair on the training binary
at the next charge. If the full public record changes, spend the following
charge on a clean case repeating the last event on that sink (replace the
first candidate event if full). Apply feedback at most once per seed.
The treatment pays for both executions. Use no held-out labels, calibration
cases or scores in the generator. Alternating arm order balances run order.
Log every call, parent, target and public response hash, including duplicates.
Seal the ordered stream before supplying held-out source edits to the scorer.
Score clean proposals from both arms. A training replay only repeats the
preceding clean proposal and earns no separate detection credit.

The primary statistic is the paired mean difference in the fraction of
four held-out edits detected by budget. Use 10,000 paired bootstrap draws
with random seed 163. A gain of at least ten percentage points and a positive
lower percentile bound are both required. Report per-edit yield, training
witnesses, duplicates, first-hit charges and confirmed solver replays.
