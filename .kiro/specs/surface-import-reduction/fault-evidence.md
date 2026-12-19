# Import scanner fault evidence

On 2026-12-13, lesscode-core 2.5.1 checked `df71629` against `05bbc01`
with the unchanged [declaration](step.json) and fresh external copies.
Both `step check` and `step record` exited zero. All four workers passed
their closing baselines on each side. The [verdict](verdict.json) reports
35,305 → 35,190 tokens across six Rust files. The declaration ties no
separate criteria, so the CLI omitted the provisional criteria receipt
`evidence.json`. This report summarizes the two driver receipts.

| Function | Detected before → after | Missed before → after | Timeouts before → after |
| --- | ---: | ---: | ---: |
| top_level_kinds | 6 → 8 | 2 → 0 | 0 → 0 |
| imported_names | 6 → 6 | 0 → 0 | 0 → 0 |
| scan_imports | 10 → 8 | 0 → 0 | 2 → 2 |
| derive_surface | 8 → 13 | 5 → 0 | 0 → 0 |
| Total | 30 → 35 | 7 → 0 | 2 → 2 |

The deleted alias field lookups account for baseline faults 21 and 22.
The other 37 sites match by text, operator and line adjusted for the
13-line deletion. All seven [previous misses](behavior.md) were detected.
Baseline faults 1, 8, 27 and 31–34 correspond to candidate faults 1, 8,
25 and 29–32. No detected fault at a retained site became a miss.

Negating the traversal condition (15 on both sides) and dropping the
level update (26 → 24) timed out with exit 124 after about 190 seconds
on each side. These correspond to wider plan faults 25 and 36. The
same operations in `scan_uses` (plan 37 and 56) timed out in the
[plan](../../task_136_handover.md) and were outside this check. All four
remain unresolved. See the [separate behavior comparison](comparison.md)
for replay coverage and the temporary allocation.

SHA-256 of local receipts in `~/.cache/lesscode/import-reduction/g4-work/`

```text
8a6c5d206d366c077dedcd760c770b5b40676ec4cbee999420b19675c4668968  base-run.json
08cf456948a8c32aef0a55f13b4fd37dfe33f7da5bd7dcacb256b3749508154a  step-run.json
```

## Recheck after the Unix test correction

All-target Clippy rejected the decimal permission mode in the new test.
Commit `b8440a7` spells zero as `0o000`. The guard refused the earlier
verdict as expected after the test changed. The new check reused all 39
matching baseline outcomes and ran all 37 candidate faults afresh.
Both sides passed all four closing baselines. Every site, operator,
mutant SHA-256 and outcome class matched the corresponding first run.
The check and record exited zero again. The ledger retains both entries
for this single change. No override was used.

SHA-256 of the recheck receipts in `~/.cache/lesscode/import-reduction/g4-final/`

```text
670a0342c1dff8a00fe0293d25eb1048352eba11ec69b5ff4ef482f1b8b1485f  base-run.json
eb2645ad1731c4dd521b7d86bf76379d1bcd1916e0f384d977b3975e8a72d24f  step-run.json
```

## Recheck after SG56 · 2026-12-16

The [hosted guard](https://github.com/norandom/lesscode/actions/runs/49752458822/job/153266961352)
refused `afb8783`. Twenty paths under `native/tests/` had changed since
`b8440a7`. The two declared test binaries still cover the same scanner.
The [declaration](step.json) binds the entire test directory.

The original step permits changes only to the six sources, tests, its
spec and outputs. A separate clone replayed the original reduction from
`df71629` to `e4c86d3`. That candidate is `b8440a7` with the complete
test tree from corrected main `d998456`. The other SG56 changes are
outside that comparison. All six source blobs, all 113 test paths and
the declaration matched `d998456` byte for byte.

To reproduce the local candidate object in a disposable clone, run
these commands from its root. They use a separate index and leave
the branch untouched.

```sh
(
set -eu
export GIT_INDEX_FILE="$PWD/.git/import-replay-index"
git read-tree b8440a7
git restore --source=d998456 --staged -- native/tests/
tree=$(git write-tree)
export GIT_AUTHOR_NAME=Codex GIT_COMMITTER_NAME=Codex
export GIT_AUTHOR_EMAIL=codex@localhost GIT_COMMITTER_EMAIL=codex@localhost
export GIT_AUTHOR_DATE='1797411924 +0100' GIT_COMMITTER_DATE='1797411924 +0100'
git commit-tree "$tree" -p b8440a7 -m "Replay the approved scanner reduction with the test tree of $(git rev-parse d998456)"
)
```

The CLI built from `d998456` ran `step check` with the original declaration
on the replay clone's main. Both sides ran fresh with Rust 1.98.1 and
nextest 0.9.143. All eight closing baselines passed. Every fault number,
site, operator, mutant digest and classification matched the December 13
recheck. The table above still applies. The two traversal timeouts on
each side remain unresolved.

An additional `deconvolute run --no-reuse` used the same candidate
configuration with only the source root changed to a full archive of
`d998456`. The source and test digests matched, as did all 37 mutant
identities and outcomes. All four closing baselines passed. The full
checkout also passed 91 surface and regenerator tests, the separate
event-order assertion and all 11 frozen CLI comparisons.

The [verdict](verdict.json) identifies the replay revision. The
[ledger](../../steps/ledger.jsonl) records its digest against `d998456`,
where the CLI checked the declaration, source and test hashes again.
Repeating `step record` left the ledger identical. This renews the same
import reduction without an override or additional reduction credit.

SHA-256 of local receipts in `~/.cache/lesscode/ci206-evidence/`

```text
41c3f18c97bed727583125c803d0dbf025b86dd85a1f55db47f53598edff7f74  base-run.json
7601bd09edf4ec39877fb3abd2f841ea111b8c4606114cf381c9ce92b8fb366f  step-run.json
122cd4edca30158b4d00b1f338df4677eefa6746d6e3fef359f91a3e456e5376  full-run.json
```

## 2026-12-19 · Group A test tree renewal

[Hosted run 50465206220](https://github.com/norandom/lesscode/actions/runs/50465206220)
refused the changed test tree. The scanner sources, focus and declaration
were unchanged. Restored the existing evidence by replaying the reduction
with all 114 test paths from 7e67ed28176f5f93db0d836aba057f46e6f9ab3f.
Used only main, the current checkout and a temporary bare object store
and index under ~/.cache/lesscode. No extra checkout or production branch.

To reconstruct the candidate, read b8440a7687f003016d42bc5be6e8c2bf92a889cc
into the temporary index, replace the entire native/tests subtree with
the tree above and use that base as the single parent. Set both identities
to Codex <codex@localhost> with timestamp `1797668957 +0100`.
Use this exact commit message with one trailing newline.

```text
Replay the approved scanner reduction with the test tree of 7e67ed28176f5f93db0d836aba057f46e6f9ab3f
```

This yields `064161bb8d494d87ef8812007a0c4442e0baf88d`. Checked
the declaration, all six scoped sources and tests against the actual
revision. The unchanged step check ran with the replay object as HEAD
in the temporary store. The additional no-reuse comparison used the
whole 7e67ed28 source archive and changed only the candidate root.
Rust 1.98.1 and nextest 0.9.143 ran all three populations. The original
91 surface and regenerator tests, private event order test and 11
frozen CLI comparisons passed.

Every mutant number, site, operator, digest and classification matched
the prior renewal. No reused outcomes. The baseline had 30 kills, seven
survivors and timeouts 15 and 26. Both candidate runs had 35 kills and
timeouts 15 and 24, with identical source and test digests. The two
traversal timeouts remain unresolved. All twelve closing baselines passed.

On actual main at 993382ed the unchanged reader accepted the
[verdict](verdict.json). Repeating record left the
[ledger](../../steps/ledger.jsonl) identical. No override or new
reduction credit. SHA-256 of local receipts in ~/.cache/lesscode/ci345-evidence

```text
8507297f924e586cc8a73b5263ded8a76125dc7f2173f8637ee03dff82bfebae  base-run.json
7abfe4fff62f30af8ff7e3003b387c044d3ce63bbf280e0314ad84d0879fdda3  step-run.json
c845fec04ec54fd5caa6b48e2f0317e6508470b1c56757576b99c2376eb44b03  full-run.json
```

## 2026-12-19 · Group C test tree renewal

[Step guard](https://github.com/norandom/lesscode/actions/runs/50493327600/job/155800614847)
refused 8164a645 after two new test files. All six scoped blobs and
the declaration still matched the approved reduction. Repeated the
Group A reconstruction above using the entire 116-file test tree from
8164a64519d897f04230cd63b4ad8a62baa1a5a1 in the temporary index.
The timestamp was `1797687409 +0100` for both identities. With this
single-line message the new replay object was
`fceca4cac10dd5b6862e7257d45b9eb659305702`.

```text
Replay the approved scanner reduction with the test tree of 8164a64519d897f04230cd63b4ad8a62baa1a5a1
```

The declared check accepted the replay. On main at 0cc9f25b the
current reader recorded it and repeating record left the ledger
unchanged. No override. The scanner tests passed 91 cases, the
private event-order check and 11 frozen command comparisons.
Rust 1.98.1 and nextest 0.9.143 ran in the offline compiler
container with four workers and five Cargo build jobs. Increased
the container CPU allowance from five to ten during the baseline
after observing compiler contention. No timeout or test changed.

The historical base retained its original 95 test files. It reported
29 kills, seven survivors and timeouts 15, 18 and 26. The accepted
candidate had 35 kills and timeouts 15 and 24, exactly as before.
The independent no-reuse comparison on the full 8164a645 archive
matched the candidate's source and test digests, mutation sites,
operators and IDs. It had 30 kills and seven timeouts including
25–29. All twelve closing baselines passed. The first targeted replay
of 18 during concurrent builds also timed out. These additional
timeouts are unresolved evidence, never additional kills or credit.
The comparison checks the candidate and full test digests against
each other and the original base against its prior receipt separately.

SHA-256 of the original results in ~/.cache/lesscode/uls-verified-357-evidence/scan

```text
f311b366ba4e81dc081c011ea708d5d6c4f5f3f7ceb15fb9be32c95851f27a1a  base-run.json
a7ac21764d1fbe7f81d01bda3119128bbf859af4ee7a6b22d4eacd6d428faf90  step-run.json
12514139a347973b474cb3062634a3bf90cafb8fad72d186174d003ea01d125b  full-run.json
e80d6e952fbe490f7d4669c8c49dd44b86c8baefae2c08f2517aeb4fa9a4e5ea  isolated18.json
```

### Serial timing controls on 2026-12-19

Once the three complete runs ended, ran each extra timeout with
`deconvolute run`, the respective original configuration and work
directory, `--workers 1 --no-reuse` and either `--only 18` on
the base or `--only 25,26,27,28,29` on the full comparison.
The source and test digests and each selected mutant hash matched
the original run. Both closing baselines passed. The 180 second
limit was unchanged. Mutation 18 was killed in 18.07 seconds. The
five full comparison cases were killed in 22.85–24.15 seconds.
These observations are consistent with build contention. Preserve
the original verdict and timed-out receipts. The two recurring
traversal timeouts remain unresolved. The hosted
[guard](https://github.com/norandom/lesscode/actions/runs/50499385968/job/155819108214)
accepted afdf22fe.

Additional receipts in the same scan directory

```text
38f45d7de873d8a96090b0da0a78ca30f4a327ff533aaa75448af10282dbce0a  serial-base.json
b1c60a9a0a959cad80453ca8a28cef56206cd516ae89d9e58e048e53bf045a56  serial-full.json
```
