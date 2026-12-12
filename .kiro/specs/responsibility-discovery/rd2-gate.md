# RD2 · Can locations repair the shortlist?

Frozen on 2026-12-12 after source inspection and before execution.
[RD1](prototype-gate.md) · [index](../../../docs/research/README.md) ·
[R219](../../../docs/research/2026-12-12/02-located-discovery.md)

Repeat RD1 with the same pins, release, one hop, file and time limits.
Add Pallets Werkzeug 6389612fd1ee1bd93579eed5026e8fd471d04abd.
One run and one replay per tree, one missing-file and one stale-content
control. Use an independently extracted Git inventory. Allow the Python
standard library AST as research apparatus to test what additional
information is needed. Compare against native incident edges alone.
No edits, new production dependencies or implementation tasks.

| Seed declaration | Required source evidence | Adverse cases |
|---|---|---|
| Click utils.py:404 | RD1 plus two separate convert definitions at types.py:704 and 857, LazyFile:143, FileError:268, assignment 273 to read 278, export 69 and test call 104 | Exclude BoolParamType.convert:597 and the unrelated repr at 212 |
| ItsDangerous encoding.py:28 | RD1 plus signer.py:227, timed.py:72, url_safe.py:23, export 5, test calls 21 and 27, helper 32, library 36 and exception 38 | Exclude SigningAlgorithm.verify_signature:24 and overloads 57 and 65 |
| Werkzeug sansio/utils.py:49 | Request.host at request.py:230, alias call in wsgi.get_host:106, test call tests/sansio/test_utils.py:37, host_is_trusted and SecurityError | Exclude Map.get_host, calls to self.get_host and calls to the distinct wsgi wrapper |

Require all listed locations with qualified owners where applicable, no
adverse case admitted as a seed caller, explicit unresolved leads, and
rejection of both inventory controls before analysis. Count selected files
including exports and reader sites against RD1 floors. Run RD1 tests and
Werkzeug test_get_host plus focused state and error checks. Any miss
requires revision. A pass permits only a new experiment on native fidelity.
The [production constraints](prototype-gate.md) remain unchanged.

## Amendment after RD2 and before RD3 · 17:16 Europe/Berlin

RD2 requires revision. Click's five calls through the public package
remained among other spellings. Correct the control's class label above
to MapAdapter.get_host (routing/map.py:696). The excluded method and
its calls are unchanged.

RD3 will test a single explicit package re-export link on the three saved
RD2 projections, once. Require the five test calls at 104–108 with their
export witness, zero promotions with that witness withheld, and no new
callers for either other case. Keep all earlier obligations. Include files
defining locally imported outgoing exceptions in review volume, resolving
them manually and labeling this intervention. Retain all unresolved leads.
No new native runs beyond RD2 replay. No production authorization.

## Assessment after RD3

RD2 failed the Click test obligation. RD3 recovered the five expected
sites with the package witness and none without it. The other controls
passed. [R219](../../../docs/research/2026-12-12/02-located-discovery.md)
documents the manual additions and remaining gaps. Overall status stays
**revise**. No production tasks or phase approvals.
