# R367 · Installed Python discovery on the full distribution

- Written and executed: 2026-12-18 UTC
- Status: integration claim stopped at a missing actual test lead
- Spec: [unified language support](../../../.kiro/specs/unified-language-support/prototype-gate.md#installed-python-discovery)
- Hypothesis: [frozen protocol](uls-native-discovery/protocol.md)
- Type: preregistered

## Decision

The current native `discover` command inventoried the exact pinned more-itertools source and test roots and refused changed manifest and source snapshots. It did **not** link the actual `test_relative_seek` call to `relative_seek`, although `tests/test_more.py` was in its inventory. The frozen integration claim therefore stops. This is a concrete gap between the experimental full-distribution leads and the ordinary installed selection path. The feature gate remains **revise**.

## Hypothesis and falsification

The installed path should reproduce a source and actual test lead from the full distribution, bind pyproject to the snapshot and retain an explicit incomplete state if tests are missing. Failure to find the test or acceptance of a stale input would reject the claim.

## Frozen inputs and method

The SHA-256 verified R347 `py.tgz` contained more-itertools 10.5.0. The current [native binary](uls-native-discovery/core.sha256) was run with `deconvolute discover --lang python`, repository root at the extracted distribution, `--source-root more_itertools`, `--test-root tests`, `--reference pyproject.toml`, `--file more_itertools/more.py` and `--function relative_seek`. The baseline supplied no prior snapshot. Controls used copies with one added newline in pyproject or the source under `--expect-snapshot`, and one copy omitted the test root. No project command ran.

## Evidence and results

The [baseline](uls-native-discovery/baseline.json) reports six Python files, including `more_itertools/more.py` and `tests/test_more.py`; seed `relative_seek`; three outgoing calls and five alternatives; zero direct or indirect test leads; `review_required=true` and `complete=false`. The actual test source has `test_relative_seek` and calls the method. The [controls](uls-native-discovery/controls.json) report exit 3 and `stale discovery snapshot` for both changed inputs. Omitting tests reduced inventory to three files, changed the snapshot and retained `complete=false`, but introduced no specific missing-test obligation. The archive and binary hashes, raw baseline and control stderr are preserved.

## Limits and cost

The four commands completed within the three-minute bound. Scratch peaked at 2,924 KiB. The baseline output was 6,014 bytes; control summary was 787 bytes. No production code, existing helper or manual review was removed, and no new dependency or build was created. This trial applies only to Python and one real responsibility. The current CLI accepts only Python for discovery, so this result cannot be extended to the other four languages by changing a flag. A target-aware binding rule and explicit missing-test obligation need a new bounded native prototype before a complete plan can be claimed. No push.

## COBESY check

The claim failed on the predeclared actual-test condition. Stale-input protection passed, and the missing-test result stayed incomplete but lacked a located obligation. Both positive and negative observations are retained without converting the result to qualification.
