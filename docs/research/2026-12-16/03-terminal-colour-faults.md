# R292 · Two wrong terminal colours passed the original checks

**Keep the independent regression test.** The Rust library `colored`
chooses a terminal colour for text. Lesscode's ordinary planner missed
both known errors in that conversion. With the original tests,
`step check` accepted both faulty refactorings. Adding the same test to
both sides made it refuse each error and still accept the clean edit.

Written 2026-12-16 at 14:47 UTC. The preregistered trial ran from
14:39:36 to 14:46:10 UTC that day. Reviewed inline.
[SG58 protocol](sg58/protocol.md) · [Prototype decision](../../../.kiro/specs/solver-guided-reduction/prototype-gate.md#sg58--terminal-colour-faults--2026-12-16)
· [Source mutation criteria](../../../.kiro/specs/solver-guided-reduction/acceptance.md#what-each-result-means)
· [Predecessor R291](02-independent-palette.md).

## Six checks of the same refactoring

| Change to the refactored library | Original 155 tests | With R291's regression test | Public foreground result |
| --- | --- | --- | --- |
| None | Accepted `4fc0e53` | Accepted `604a188` | Clean control |
| Assign bright cyan the magenta code | Accepted `76733eb` | Refused `bbaa65b` | 95 instead of 96 |
| Raise the red reference from 205 to 206 | Accepted `a0678bd` | Refused `11b3dde` | RGB (103, 0, 0) chose black 30 instead of red 31 |

All seven ordinary checks passed for each accepted revision. The tests
detected 15 of 15 generated faults on the baseline and 19 of 19 on
each accepted edit. In the two refusals the baseline passed and the candidate
failed the added test twice with COLORTERM absent. No candidate mutants
ran after those failures. The nearest-colour calculation explains the
second result. A red value of 103 is closer to 205 than to zero.
Changing 205 to 206 creates a tie and black comes first.

The [receipts](sg58/receipts.tar.xz) include both plans in `out/`
and six directories named by suite and change. For example, compare
`original-red/verdict.json` with `protected-red/verdict.json` and
the two `first-run` logs inside `protected-red/`. The paired changes
in `change.patch` match byte for byte. Commit IDs refer to those
disposable repositories.

## What the planner saw

The [protocol](sg58/protocol.md) required a surviving source change
with a replayed wrong foreground result. The ordinary planner received
the original tests and identical scope on both runs. The named helpers
follow the implementation on each side. The two source trees differed
only in `src/color.rs`. All 32 files per tree have saved digests.
Six linked Rust modules were in scope. The selected functions covered
the public conversions, environment lookup, colour search and the
caller that formats styled text. The 333 sites outside that selection
on each side were not tested.

| Ordinary plan | Original implementation | Refactoring |
| --- | ---: | ---: |
| Selected sites | 90 | 54 |
| Sites without a mutation operator | 76 | 36 |
| Faults in the formatting caller | 14 | 14 |
| Faults in the environment lookup | 1 | 1 |
| Faults reversing foreground and background decisions | 0 | 4 |
| Detected / generated | 15 / 15 | 19 / 19 |
| Surviving, invalid or unjudged | 0 | 0 |

One site can produce multiple faults. Neither plan changed a terminal
code or a channel value. The [Rust rules](../../../native/packs/rust.json)
can empty a string argument or swap certain literals in calls. The
foreground code was a method receiver and then a tuple element. The
red value was a field initializer and then a tuple element. Neither
position triggered those rules. The planner printed `no fault planted`
for both original conversion methods and for the nearest-colour search
on both sides. A function without a survivor can still lack a relevant
test.

The plans finished at 14:42:31 UTC. Only after saving their checksums
outside the container did I supply the archive's patches and protected
test. Reconstructing the two faulty files per version gave four digests
absent from their respective plans. The generated mutant digests matched
R291's protected runs in order. With no survivors, no alternative change
qualified for witness replay.

## Method and limits

The [SG57 archive](sg57/receipts.tar.xz) supplies the MPL-2.0 library,
lockfile, declarations and controls. Its disposable Git revisions are
`67d9f75` for the published source, `80daffd` for the protected baseline
and `fd4656d` for the protected refactoring. See [R291](02-independent-palette.md)
for the source revision, licence and independent test oracle. Every
check used a separate repository on main, a fresh work directory and
one mutation worker. Independent checks overlapped. Each clean or
faulty edit was identical across the two suites. Only the test and its
Cargo registration distinguished the protected source trees. The
declaration followed the corresponding baseline. No verdict was
recorded in a ledger.

The Lesscode checkout started this trial at `660dec8` with 42 unrelated
paths excluded. The frozen 2.5.1 evaluator matched R291 by executable
digest. Its build revision remains unknown. The trial used the Linux
x64 rust:1.98.1-bookworm image (`sha256:93ce27a88655056a51dbdd8f5f2d7ddc071c7b0070fb288a37b5a285fc83971e`),
nextest 0.9.143 and offline locked dependencies. Python 3.11.2 served
only for the research audit. No solver model covers this operation.
The two known cases provide no blinded estimate of input generation,
general detection rates, new code savings or platform support.

### Setup failures

The first CLI help probe omitted the subcommand group. The nextest
download timed out three times. The cached binary and the completed
download matched R291. A separate fetch with host networking populated
the isolated Cargo cache. Trial execution had networking disabled.
After the baseline plan, the script looked for `edit-config.json`
instead of `step-config.json`. It stopped before invoking the second
plan. I corrected the file and source root mapping and resumed only
that arm. The archive retains the initial and resumed scripts. Both
configurations match the earlier ones apart from source roots.

## Replay

For an offline receipt audit, use a fresh directory with the contents
of [sg58](sg58) and the [prior archive](sg57/receipts.tar.xz) renamed
`sg57.tar.xz`. Use a Linux container with Git, Python 3 and GNU tools.
The [new archive](sg58/receipts.tar.xz) has SHA-256
`a540f343639d5fca6869d0022b37d93b99e0eeded7cc868eba78aa802de6ddd6`.
Both archives include MPL-2.0 material from `colored` and its LICENSE.
The offline audit reproduced the six results. In a separate copy,
substituting the clean verdict for the red fault's verdict failed the
revision check.

```bash
mkdir old
tar -xJf sg57.tar.xz -C old
(cd old && sha256sum --quiet -c SHA256SUMS)
tar -xJf receipts.tar.xz
sha256sum --quiet -c SHA256SUMS
sha256sum --quiet -c support.sha256
(cd out && sha256sum --quiet -c ../plans.sha256)
python3 audit.py
```

For fresh execution, use an empty `/trial` in a disposable container.
Provide the verified binaries as `bin/core` and `bin/cargo-nextest` on
PATH. Use the archived Cargo.lock to fetch dependencies for
`x86_64-unknown-linux-gnu` before disconnecting networking. Set
`CLICOLOR_FORCE=1 COLORTERM=truecolor`. Outside the container, prepare
the two trees with the following commands in the audit directory.
Mount only the contents of `inputs` and the tools and caches for planning.

```bash
git clone -b main old/colored.bundle library
mkdir -p inputs/base inputs/edit
git -C library archive 67d9f75 | tar -xf - -C inputs/base
cp -a inputs/base/. inputs/edit/
git -C library show fd4656d:src/color.rs > inputs/edit/src/color.rs
cp old/base-config.json old/step-config.json protocol.md plan.sh inputs/
```

Run `bash plan.sh` in /trial. Save `plans.sha256` externally. After
verifying it against the new output, use Cargo to clean the two
disposable worker targets under `{base,edit}-work/w1/tree`. Supply
`old/`, `check.sh` and `audit.py` in /trial. The fresh plan timestamp
changes the disposable commit IDs. Compare observed outcomes and
source digests.

```bash
set -e
for suite in original protected; do
    for fault in clean code red; do
        bash check.sh "$suite" "$fault"
    done
done
python3 audit.py
```

## Next decision

**Revise the expectation that ordinary planning will uncover these
missing assertions.** Retain R291's protected reduction. Reject the two
faulty variants. A possible next experiment is to test a small source
mutation rule for literal values in returned data against independent
code. Freeze the cost ceiling and count invalid changes, unchanged
behaviour and useful new witnesses separately. Keep these two disclosed
cases outside any held-out evaluation. No production change is approved.
