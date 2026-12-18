# R369 · Native Python receiver edge attempt

- Written and executed: 2026-12-18 UTC
- Status: stopped before adverse controls; no native edge qualified
- Spec: [unified language support](../../../.kiro/specs/unified-language-support/prototype-gate.md#native-python-edge-attempt)
- Hypothesis: [frozen protocol](uls-native-python-edge/protocol.md)
- Type: preregistered

## Decision

The scratch native overlay compiled and preserved the old baseline fields, but proposed **zero** receiver test sites for the original `relative_seek` case. The baseline required five. The trial therefore stopped before adverse variants or nextest. The feature gate remains **revise**.

## Hypothesis and falsification

Native discovery should surface five conservative test proposals without promoting them to direct coverage, changing legacy fields or accepting stale inputs. A missing baseline site stops the claim.

## Frozen inputs and method

The current checkout was copied into a disposable source tree. The [51-line overlay](uls-native-python-edge/overlay.diff.gz) added `receiver_tests` to the discovery leads and walked the existing Python syntax tree for a package star export, import alias, constructor assignment and receiver calls. It used the SHA-pinned full more-itertools distribution and the compatible configured Cargo target directory. The first build lacked `.kiro/vocabulary.toml`, a compile-time include outside `native/`; copying it into the disposable tree used the one permitted apparatus correction. The second build succeeded. The [baseline JSON](uls-native-python-edge/baseline.json) and frozen debug binary at `~/.cache/lesscode/uls-native-python-edge-287-evidence/core` preserve the failed attempt.

## Evidence and results

The baseline had the same snapshot, inventory, `calls` and prior `leads` fields as R367. It added an empty `receiver_tests` field. The failure is local to the prototype: `Index::site` records `seed.owner` as `seekable` for this method, while the overlay expected a dotted `class.method` owner and returned before walking tests. This was diagnosed after the correction allowance had been used. The four R368 adverse controls, two stale checks and nextest were not run for this failed native claim. The checkout's native source was not edited.

## Limits and cost

The failed overlay added 51 Rust lines and removed none. The scratch source and archive used 6,852 KiB before the build; the frozen debug binary is about 156 MiB. The shared compatible `native/target` grew from 1,286,924 to 2,475,624 KiB through the scratch and restoration builds. The original checkout binary was rebuilt from the unchanged checkout after the trial, because the shared target path had temporarily held the scratch binary. No other agent had an active Cargo process at the storage check. The scratch tree is removable after evidence copying; the compatible target remains shared and is retained. No project command, new dependency, production edit or push.

## COBESY check

The failure, cause, unrun controls, correction, retained artifact and cost are explicit. A new protocol must correct the owner representation, then challenge the completed native edge with the adverse variants before any binding claim advances.
