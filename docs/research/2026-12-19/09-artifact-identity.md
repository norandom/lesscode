# R424 · Exact mutation bytes survive publication and installed checks

Written 2026-12-19 CET. Executed 12:15:24–12:44:07 CET.
Preregistered [H-ULS-355](uls-artifact-identity/protocol.md) at
3878c917 after [R423](08-runner-adapter.md).
[Group C entry](../../../.kiro/specs/unified-language-support/prototype-gate.md#production-group-gates)
for 6.1–6.5, 8.1–8.4 and 9.4.

## Decision and hypothesis

Proceed for C on the bounded mechanism. Pin the exact bytes of an
ordinary mutation receipt before parsing it. Keep an independently
resolved pointer and SHA-256 reference beside typed load and state
references. The private attempt selects the evidence. A public digest
confers no publication authority. A lost byte, accepted substitution,
changed earlier decision or failed installed check would defeat entry.

## Method and evidence

Verify [SHA256SUMS](uls-artifact-identity/SHA256SUMS). Use the
[delta](uls-artifact-identity/trial-delta.tar.xz) on 88d7c099. The
[recipe](uls-artifact-identity/replay.sh) describes a clean replication.
This execution reused R423's isolated compiler and installed project
dependencies. A duplicate shell glob selected two old budget logs twice
during archival. Verified the move, corrected the glob and continued
from the delta before compiling. No repeated build or Dagger export.
Both original MIT distributions, caller edits and independently reviewed
projections use [R416](01-native-producer.md) inputs. Cases use fresh
histories. Unpack [results](uls-artifact-identity/results.tar.xz)
into an empty directory and run the [audit](uls-artifact-identity/audit.py)
with python3 -B there. The project executable and all candidate source,
fixture and budget digests are recorded in candidate.sha256.

One build cycle. Locked Linux Rust 1.98.1, nextest 0.9.143. Formatting,
Clippy and 317 focused tests passed with 30 skipped. The Rust vector
test and the independent Python reader retained all 26 earlier byte
identities including the three disagreements. The whitespace variants
parse to the same value and have different byte identities.

## Observations

| Per original project | Python | JavaScript |
| --- | ---: | ---: |
| Step commands | 51 | 51 |
| Mutation runs | 13 | 13 |
| Test workers | 37 | 37 |
| First changed state index, zero based | 1 | 2 |
| Load and effect references checked | 62 | 62 |
| Reader decisions including 22 adverse decisions | 31 | 31 |

Both original suites missed the fault. Each regression passed on the
reference and failed twice across the changed candidates. The second
difference retained the original witness. A missing predecessor stopped
the repair. Equivalent and exact repairs passed. A removed state on
a passing run produced an open obligation despite the mutant kill.
Both readers refused the genuine partial, false completion, interrupted
retry, stale selection, mixed attempts, unknown version, stale source,
missing effect and fresh repository without selection. They also
refused a trailing space after refreshing the outer verdict and a
changed artifact with refreshed public hashes. The latter reached
the private selection check. All 26 fresh receipts and 24 compact
mutation references reproduced. Two complete runs on one commit
kept distinct identities and repeated record did not append twice.
All 312 pairs of historical reader decisions agreed with Group B.

The [Linux Dagger export](uls-artifact-identity/installed.tar.xz)
checked the same source manifest before and after the run. All 26
exit files contain zero. The general suite passed 767 tests with 31
skipped. Installed SG56 suites, fault and repairs passed with 12 record
and eight committed guard refusals. The failed inner test in the
pin control is the intended rejection. Model tests, both format and
lint checks, doctests and both optimizer dry runs passed.

## Cost and limits

Of 174 maintained files 167 pass and seven retain existing dispositions.
No exceedances, unlisted or missing paths. [Cost method](uls-runner-adapter/cost.py)
counts 1,132 added lines with one removed across all native source,
tests and budget registration. Including all 406 previous kit lines and
158 additional script lines gives 1,696 gross and 1,695 net. Fixtures
add 383,797 bytes. The exact mutation receipts total 35,926 bytes
for JavaScript and 41,733 for Python before JSON escaping.

The checked adapter still knows the two project layouts, commands,
observation inputs and tool paths. It relies on reviewed workers and
a trusted local selection. This supports an in-process runner and
separate typed observations under those assumptions. It grants no
authority to self-reported evidence, gives no model proof and does
not qualify either project as an installed product path. C must use
reviewed inputs without embedding the lab. D retains integration,
migration, complete language and platform checks and total cost.
