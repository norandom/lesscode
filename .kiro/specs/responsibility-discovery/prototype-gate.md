# Provisional experiment · RD1

Frozen 2026-12-12 before running the probe, after manual source inspection.
[Research index](../../../docs/research/README.md) · [R218](../../../docs/research/2026-12-12/01-responsibility-discovery.md)

Can one incident-edge filter over a joint native receipt replace manual
caller and helper enumeration while retaining the observable boundary?
Use released Linux x86_64 2.3.0. One clean Pallets checkout each, all Python
under src and tests together, one hop both ways, at most 100 files per
repository and 60 seconds per native invocation. One baseline run per
repository, one omission control, one replay allowed. No specimens edited.
Compare with literal seed mentions and these hand-traced minimum obligations.

| Seed | Required callers | Helpers, effects and public surface | Direct tests |
|---|---|---|---|
| Click 934813e4d421071a1b3db3973c02fe2721359a6e utils.format_filename | types.File.convert, types.Path.convert, utils.LazyFile.__repr__, exceptions.FileError.__init__ | FileError.ui_filename write and format_message read, package re-export | test_filename_formatting |
| ItsDangerous 096c8d42545d3b68ea21a4f890fb2b2d8979c0bd encoding.base64_decode | signer.Signer.verify_signature, timed.TimestampSigner.unsign, url_safe.URLSafeSerializerMixin.load_payload | encoding.want_bytes, stdlib urlsafe_b64decode and BadData translation | test_base64, test_base64_bad |

Require every listed item separately identifiable with source support,
zero silent merges or invented certainty, and at most half the Python files
and at least five fewer files for review per repository. Compare file counts
only as review volume. Force a missing signer.py and check whether the
receipt exposes the loss. Treat Click's two convert callers as the collision
control. Run listed upstream tests unchanged with pytest-xdist for baseline
behavior. Stop at a failed boundary, recording both cases. No tuning.

No owned replacement is identified in these examples. No compression trial
or production proceed is possible here. A later gate would need a specific
removal hypothesis, at least 10 physical production lines and 10% net removal
across the reviewed responsibility including support and callers, no extra
decisions, unchanged checks and a detected behavioral fault. These proposed
floors need review before a separate trial. Native-core U1–U7 and normal
phase approvals remain independent.

## 2026-12-12 assessment after execution

**Revise.** Both review-volume floors passed. Caller identity, state and
contract evidence failed. Omitting signer.py produced an ordinary receipt.
The separate diagnostic commands in R218 leave the original result intact.
See the [revised question](research.md#revised-question). No production gate passed.

## 2026-12-12 amendment after RD10

The original RD1 rejection stands. The revised [Flask gate](rd8-gate.md)
supports proceeding to review of the limited [design](design.md).
[R222](../../../docs/research/2026-12-12/05-flask-seeds.md) separates
the Rust probe from the manually authored replacement.
