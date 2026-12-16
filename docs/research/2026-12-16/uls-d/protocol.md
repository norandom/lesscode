# D2 · Freeze the two endpoints · 2026-12-16 UTC

Follow the [limits](limits.md), [R303](../14-ordinary-checked-steps.md)
and [Group D gate](../../../../.kiro/specs/unified-language-support/prototype-gate.md#ordinary-steps--2026-12-16).
Test the actual uuid CLI at v11.0.5, MIT, A archive for revision
46ada3cbc4acdc907dd6924eaedcc2c53dc6095a. The JS launcher is copied
by scripts/build.sh to the package bin entry. Its import reaches
uuid-bin.ts compiled for Node ESM. The handler slices process.argv,
consumes version, name and namespace, expands DNS or URL, then invokes
v5. v35 encodes the name, parses the namespace, hashes through sha1,
sets version and variant and stringifies. parse can reject before a
UUID is printed. The observable state is argv at receipt, remaining
arguments, stdout and exit. There is no persistent service state.

## Schedule

Use the [50 frozen files](inputs.sha256) and [tool pins](tools.sha256).
Include all 39 src files, both launch edits, licence, package metadata,
configs and scripts. Omit examples, browser harness, packaging and
documentation. Build into a fresh directory per arm from tsconfig.esm,
copy bin and leave browser outputs unselected. No install hooks.
A direct Node invocation exercises the distribution entry. It does
not establish npm installation, CommonJS or browser behaviour.

1. Run [build](run.py) once with four fresh arms. Require the same
   emit hashes except the launcher. Replace static import with top-level
   awaited dynamic import as equivalent. In the fault also trim each
   argument before import. Restore the original launcher over the fault
   for repair. Require matching original and repaired trees.
2. Run parts for base, equivalent, fault and repair. Check JS syntax,
   then the upstream v35 suite. Check the JS handoff alone with an empty
   module replacing the import for two nominal inputs. Exercise the
   actual compiled TS handler directly for all four. This deliberately
   limited stub cannot supply crossing evidence.
3. Run pair on each arm in order. Use the real modules twice without
   instrumentation and twice with the [preload](probe.mjs). No stub.
   Require agreement on stdout, exit and error type and message, ignoring
   paths and stacks. Require repeated traces to agree in order, emitted
   receiver hash, process arguments, v5 call, stream write or throw,
   and exit. Stop on any accepted discrepancy. After observing the fault,
   diagnose before repair. Withhold the emitted handler in a separate
   copy of base and run missing. Syntax and the v35 suite may still pass.
   A module resolution failure must withhold the integrated claim.
4. Run native independently. Replay Group A's first analysis, full scope
   and discovery invocation per row. Compare stdout, stderr and status
   with the original 15 transcripts. Also request JavaScript scope on
   the launcher, all TS production files and a separate Node subset
   omitting index and browser modules. Preserve full-scope refusal.
   No reports or structural edges can substitute for observed invocation.

## Fixed inputs and disproof

Use fresh processes, version v5 and the following literal name and
namespace pairs. Derive UUIDs independently using Python uuid.uuid5
with the standard DNS or URL constant. Compare newline-terminated
stdout bytes on success and empty stdout with TypeError Invalid UUID
on failure. Require exit 0 and 1 respectively. Compare each arm
with its own prediction and separately with the reference.

| Name | Namespace | Original, equivalent and repair | Trim fault |
| --- | --- | --- | --- |
| `example.com` | `DNS` | DNS UUID | same |
| `café` | `URL` | Unicode URL UUID | same |
| ` example.com ` | `DNS` | spaces retained in UUID input | first row UUID |
| `example.com` | ` DNS ` | invalid UUID, no write | first row UUID |

Disprove sufficiency of isolated checks only if they pass on the
fault and a real invocation changes. A mismatch in nominal calls,
missing trace events or observer interference invalidates the affected
comparison. A missing endpoint cannot count as a behavioural refusal.
The stub only samples ordinary arguments. Do not infer the result
against a stronger launcher test. No solver or production edits.
