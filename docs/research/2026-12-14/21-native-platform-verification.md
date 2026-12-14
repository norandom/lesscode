# R262 · Native Windows and macOS verification

- Completed 2026-12-14. The initial workflow ran 17:04:27–17:12:33 UTC and the revised workflow ran 17:07:33–17:18:45 UTC.
- Spec: [solver-guided reduction](../../../.kiro/specs/solver-guided-reduction/brief.md).
- Type: platform replication of [R258 paired search](17-line-set-paired-search.md), [R259 compiler-derived byte reversal](18-compiler-derived-byte-order.md), [R260 stream reduction](19-different-code-stream-reduction.md) and [R261 Windows ABI replay](20-win64-byte-order.md).

## Hypothesis and falsification

On native Windows x64 and Intel macOS, the source-derived byte-order model should predict the observable dictionary ID on both clean libraries and distinguish the narrowing edit. The guided search should reproduce the frozen Linux decisions, solver assignments and held-out totals. The released CLI should accept the smaller pinned stream candidate, refuse the adverse edit and reject a stale revision. A different public response, search decision, verdict or guard outcome fails its corresponding check.

## Method and execution

The [verification branch](https://github.com/norandom/lesscode/tree/verify/solver-guided-native-20261214/verification/stream-study) starts at published main `37a94781`. The harness pins Z3 4.8.12 and downloads the host's released lesscode-core 2.5.1 by checksum. The C probe uses each host's Clang AST at both inflate call sites and runs the linked C++ caller against each library. The Rust probe executes the compiled programs on the same ordered corpus. The paired search reruns both arms on all 20 seeds, including their scheduled solver calls. The lifecycle probe creates its own Git repository and exercises the ordinary CLI with the declared proof and concrete replay.

The [first run](https://github.com/norandom/lesscode/actions/runs/49342960140) found a Windows C++ toolchain mismatch. The runner's MSVC standard library rejected its older Clang C++ frontend. The Windows Rust comparison and paired search succeeded. Intel macOS completed all three probes. The next revision used MSVC for the Windows C++ caller, retained Clang for C extraction and compilation, and added the released CLI lifecycle on both hosts.

## Evidence and interpretation

| Observable | Windows Server 2025 x64 | macOS 15 Intel |
|---|---:|---:|
| Width of unsigned long | 32 bits | 64 bits |
| Solver witness (hex) | 01000000 | 0000000000010000 |
| Public dictionary ID, original / candidate / adverse | 1 / 1 / 0 | 256 / 256 / 0 |
| Ordered search decisions matching Linux | 2,640 / 2,640 | 2,640 / 2,640 |
| Replayed solver goals reached | 80 / 80 | 80 / 80 |
| Held-out seed–edit detections, control / line-set | 56 / 80 and 55 / 80 | 56 / 80 and 55 / 80 |
| Public Rust comparisons, clean / adverse differences | 0 / 13,903 of 26,584 | 0 / 13,903 of 26,584 |

Z3 can choose different satisfying assignments for the byte-order query. Each native caller returned the predicted clean dictionary ID for its own witness and a different ID for the adverse library. The distinct witnesses are retained. The independent [receipt audit](sg30/audit.py) also compares every search decision with the sealed Linux rows, decodes all solver assignments and checks that their concrete executions reached their goals.

The released CLI completed plan, check, record and guard on each host. All eight candidate checks passed as the scoped token count fell from 1,222 to 1,109. The adverse edit was refused, its separate proof replay found 13,903 public differences, and guard rejected a later source change on both hosts.

The [hosted workflow](https://github.com/norandom/lesscode/actions/runs/49343639380) ran at `87fa2e847e3ec4efec3a02a9718c30a52e1e0d77`. All eight jobs passed. The [receipt archive](sg30/receipts.tar.xz) retains native outputs, queries and answers, CLI verdicts, run metadata and the initial Windows diagnostic. To repeat the audit, extract the archive to a scratch directory and run the following command from the repository root.

```sh
python3 docs/research/2026-12-14/sg30/audit.py "$scratch" 87fa2e847e3ec4efec3a02a9718c30a52e1e0d77
```

## Consequence for the prototype

Keep the guided control. Platform replication strengthens the original comparison but adds no seeds or held-out edits. The stream criterion still uses a researcher-supplied model. Automatic installed model derivation, general C expression coverage and product deployment remain open. The [prototype gate](../../../.kiro/specs/solver-guided-reduction/prototype-gate.md) stays at **revise**. The research replay covers x86-64 on these two hosted systems. The existing native correctness jobs have a separate runner matrix.
