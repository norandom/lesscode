# Partial receipt publication decision · 2026-12-18

## Decision needed

The owner selected the compact R365 invocation shape and retained the approved five-language release scope. [R393](../../../docs/research/2026-12-18/62-python-fail-prefix-pair.md) now supplies a checked partial two-sided original-distribution Python input with one observed fault prefix and 11 open obligations. R365's ordinary validator regenerates a complete shared object and requires empty `open` before `step record`; it cannot consume or publish that partial input. The [repository owner rule](../../../AGENTS.md#when-to-involve-the-owner) asks for owner input on a material architecture decision. This choice controls where incomplete evidence can live and what a ledger entry means; it does not approve the provisional design or production work.

## Options

| Choice | Ordinary behavior | Cost and evidence |
| --- | --- | --- |
| **A · Partial check evidence, complete publication** | `step check` writes a versioned compact partial receipt with explicit open obligations. `step record` and committed `guard` require a checked complete receipt and refuse partial results. A later fresh check can resolve obligations. | Preserves R365's tested accepted-ledger meaning and six prior v3 decisions. Requires a current-attempt adapter, explicit digest encoding and proof that partial evidence cannot be rebound into a complete verdict. R393 supplies the input witness; no ordinary command has exercised this behavior yet. |
| **B · Partial ledger with claim-level guard** | `step record` may persist a partial ledger entry; `guard` evaluates each requested claim against its open obligations. | Makes partial progress visible in the ledger, but changes the meaning of recorded results and requires migration, claim mapping and stale/mixed-attempt controls across all consumers. No existing ordinary reader has tested this path. |

## Recommendation

Choose **A** for the next bounded feasibility prototype. Keep partial evidence inspectable while withholding acceptance and publication until a fresh complete check. It fits the previously selected compact shape with fewer ledger and migration changes. Freeze a real original-distribution `step check` protocol first; require partial evidence emission, record/guard refusal, changed-source and mixed-attempt controls, preserved v3 decisions and an explicit whole-replacement cost. R393 does not itself meet those checks. The prototype gate remains **revise**, with design approval pending and production tasks absent.

## Owner decision · 2026-12-18

The owner selected **A · Partial check evidence, complete publication**.
For the next bounded feasibility prototype, keep a checked partial
compact receipt inspectable in `step check` evidence with explicit open
obligations. `step record` and committed `guard` must withhold acceptance
until a fresh complete check resolves them. Preserve earlier reader
decisions and challenge changed source, missing effects, mixed attempts
and false completion. This is a feasibility contract choice, not design
approval, task approval or production authorization. The gate remains
**revise**.
