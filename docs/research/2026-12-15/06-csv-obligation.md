# R281 · The same planner withheld a CSV comparison despite identical output

**The scheduling rule transferred to one Java observer.** A new stderr
write left all 547 Java trace lines unchanged. The scheduler withheld
the comparison because the committed source tree had changed. It
also kept the same required comparison when Z3 was missing or wrong.
The [gate](../../../.kiro/specs/solver-guided-reduction/prototype-gate.md#csv-obligation--2026-12-15)
remains at **revise**. The rule depends on an explicitly reviewed
contract for each target.

Completed exploratory SG48 after [R280](05-obligation-planning.md).
Written 2026-12-15 08:15 UTC. Execution 08:13:20–08:14:48 UTC on
d762959. Covers [§§1 and 9](../../../.kiro/specs/solver-guided-reduction/requirements.md)
for this Linux fixture. All controls were known.

## Hypothesis and falsification

Changing the supplied observer contract should be sufficient for the
same Rust executable to schedule the CSV comparison. A stale selection,
a missing required observation, a solver-dependent classification or
failure to reproduce the independent SG8 differences would reject the
corresponding claim. The [protocol](sg48/protocol.md) allowed 15 minutes
and two harness repairs. No repairs were needed.

## Frozen inputs and method

Continue in the same TRIAL after SG47. Run [setup](sg48/setup.sh),
[run](sg48/run.sh) and [collect](sg48/collect.sh) in order with bash
from the repository root. Setup checks the SG47 scheduler digest
`3d23e83b5e6b23b86b75a705bd3fe4cb1173da11199b03117df39be8bf1797cf`.
The [SG43 setup](../2026-12-14/sg43/setup.sh) pins Apache Commons CSV
2bd66bf (Apache-2.0), Commons IO 2.22.0, observer, invoker and Z3.
The source snapshot excludes unrelated changes listed by digest in R280.

The [profile](sg48/csv.json) binds all 12 Java sources, GuardReplay,
POM, jar and compilation script at 347b171. GuardReplay is the test
and observer. hasNext can fetch a record and leave it pending. close
closes the lexer. next checks for closure before returning a record.
The observer records the operation, result or exception and record
number after every call. The Java graph gives possible calls, including
ambiguous receiver matches. The concrete oracle is the JVM execution.
The original, redundant parentheses and faulty guard each measured
230 functions, 568 calls and 501 edges including the observer.

[Controls](sg48/controls.sh) reuse the [reply probes](sg47/probes.sh)
and compare all source and build inputs with the SG43 execution copy.
Rust schedules the supplied adapter. A shell harness gates the SG43
run on that decision. The planning check uses a Python assertion script.
Temurin 21 runs the target without Python. Rust generates queries from
supplied semantics. AWK checks the trace and the [offline audit](../2026-12-14/sg43/audit.py)
compares all differences with the prior [oracle](../2026-12-13/sg8/verified.json).

## Evidence and results

[Receipts](sg48/receipts.tar.xz) SHA-256
`403b9200be17c0556c3c0c786467500c85b431caa7dbf2bcfc96fca29fb974a4`.
Extract and run `sha256sum -c SUMS` inside planning. Extract the nested
sg43.tar.xz separately and repeat the checksum check there. Run the
SG43 audit with the nested extraction directory as its argument.
The plan SHA-256 starts with 59dfbe5c90f2. See inventory, changes.patch,
controls.log, each result's selection and the raw traces and queries.

| Linux check | Observation | Decision |
| --- | --- | --- |
| Missing and wrong Z3 | Both blocked before edit with byte-identical plans. | Passed |
| Build, observer, source drift | All refused the old plan and withheld fresh comparisons. An omitted exception map also withheld SMT. | Passed |
| Added write in next | 142 stderr lines. Ordinary JVM output matched the original byte for byte. | Withheld as intended |
| Original and clean guard | All 121 histories matched per arm. Five bounded UNSAT answers. Two distinct publications. | Passed |
| Pending-record fault | One difference at length three and seven at four. Both lengths SAT. | Refused |
| Stale artifact and positive verdict on the fault | Both refused without publication. All five attempt IDs distinct. | Passed |

In a separate JVM, hasNext, close, next threw NoSuchElementException
on the original and returned oak on the faulty code. Both counts were one.

## Limits and next decision

The tree check flagged an unreviewed change. It cannot infer that the
new write is observable or safely admit an arbitrary equivalent rewrite.
The two contracts are supplied. The scheduler plan is separate from the
SG43 publication plan. No ordinary Java step, upstream suite, general
extraction, mixed-language execution or installation was tested.

The original SG43 guards are controls. No production reduction or
dependency change was attempted. This adds 109 lines of shell scripts
including inline Python, plus 27 lines of contract data. The scheduler
and invoker are unchanged. Java, Rust and extracted Python scope receipts
are separate. Kiro does not measure shell or inline Python here.
Return to the [ordinary reply edit](../../../.kiro/specs/solver-guided-reduction/research-loop.md#next-decision-after-sg48)
and test the missing connection between the selected comparison and
the criterion actually executed.
