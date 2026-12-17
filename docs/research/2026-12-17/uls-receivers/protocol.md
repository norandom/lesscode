# Which signer handled this load?

**H-ULS-L · 2026-12-17 · group 230.** [R311](../03-python-call-sites.md)
could attach one observed declaration to a use. It did not establish
whether that declaration identifies the receiver or explains the
result. Test this remaining [B decision](../../../../.kiro/specs/unified-language-support/prototype-gate.md#current-disposition)
for [4.1–4.3, 5.1–5.4, 6.3, 8.2, 9.5–9.7](../../../../.kiro/specs/unified-language-support/requirements.md).
A still needs independent JavaScript admission. C lacks ordinary
integration. D lacks installed and crossing evidence. No phase change.

## Choice

Compare a set of executed method locations with an ordered record
of receiver classes, selected settings, invocation order and exits
at Serializer.loads:341. Can the latter recover distinctions lost
by the former directly in pytest workers, without manually associating
tests with traces? Reject location alone if different configurations
or outcomes share one declaration. Reject the new representation if
it misses any required distinction, closes an unsampled alternative,
loses independent evidence or accepts an invalid control. Stop and
diagnose false acceptance before expanding. Preserve failure evidence.

## Frozen scope and oracle

Start at 9aaf1e9 with [pinned inputs](inputs.sha256). Reuse the
[R311 copies and native receipts](../uls-binding/README.md) for
itsdangerous 2.2.0 at 096c8d42545d3b68ea21a4f890fb2b2d8979c0bd
([licence](../uls-planning/itsdangerous-LICENSE.txt)). Eight sources,
pyproject.toml, serializer tests, providers and the regression when
present. Exclude other suites and tooling. Verify file hashes, the
Python pack, the unresolved use and each prior result. Do not execute
the project for discovery. Reuse its one-hop, 10 or 11 file scope.
Add only external probes for a default signer and Other as a fallback.
Bind their bytes separately. Use the existing offline Linux image,
R311 Python tools, locked Rust and serde_json. Freeze code, checks,
commands and support identities before launching pytest.

- Require plain and traced original, repeat traced original, extra
  newline, fault, protected fault and repair. Keep R311's 41 upstream
  passes, the extra cursor failure and 42 repaired passes. Compare
  test identities and statuses independent of worker assignment.
- Both serializer fixtures exercise test_file (default signer),
  test_signer_cls (a local Other that inherits Signer.unsign but uses
  hmac), test_loads_unsafe (a local BadUnsign on the last load),
  and test_fallback_signers. The latter must try two instances of
  Signer.unsign:244 at the same use. The primary SHA1 attempt raises
  BadSignature, the SHA256 fallback returns. Do not conflate an
  inherited method or nested super call with a new dispatch there.
- Three fresh stream checks use signed 7 with Other configured,
  invalid bad with Other configured and invalid bad without it.
  Expect return 7 with one attempt, return 7 with two, then
  BadSignature with one. Require 29, 3 and 3 consumed bytes except
  zero on both faulty copies. The added tests assert only the public
  result. Refuse cursor differences independently. Give the consumer
  the first sample alone before the others. Require the unused choice,
  source and consequences to remain visible. Distinguish configuration
  from reachability and all four historical name matches from calls.
- Withhold worker evidence, substitute another attempt, reverse the
  fallback, drop a failed try, remove the configured alternative from
  recorded evidence, and omit cursor evidence on both sides. Require
  a structured gap and the independent result in each case. No
  unqualified acceptance. Require two identical offline replays.

## Limits

From protocol freeze allow 25 minutes, 512 MiB extra scratch, one
isolated offline dev build up to 120 seconds and one setup correction.
Seven pytest-xdist commands with two workers, at most 45 tests each,
20 seconds per command, 180 cumulative command seconds excluding
build. At most 60 invocations of the comparison including audits,
no retries of completed cases. Stop at a limit. Target zero manual
test-to-trace associations, recover all four upstream distinctions
and keep each traced suite below five seconds. Count all added
adapter, fixture, consumer, controller, checks and replay commands
against 450 physical lines. Report reused support separately. No
production, mutation, solver, new dependency or automatic follow-up.
