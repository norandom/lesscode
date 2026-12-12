# Responsibility discovery

Current status · The owner approved the [design](design.md) for v2.4.0. The [implementation plan](tasks.md) was approved on 2026-12-12.

**Initial RD1 decision · revise the discovery hypothesis.** A seed and its immediate
callers can focus inspection. A maintainer still has to reconstruct which
definitions, contracts and effects belong together. Review the
[draft requirements](requirements.md), [native gap analysis](research.md)
and [RD1 gate](prototype-gate.md). [R218](../../../docs/research/2026-12-12/01-responsibility-discovery.md)
records the two real repositories and replay.

The intended output is a proposed scope with reasons and unknowns for
lesscode-discovery. Selecting a replacement and measuring it stay with the
existing workflow. No design, implementation tasks or approvals are implied.

[Follow-up R219](../../../docs/research/2026-12-12/02-located-discovery.md)
adds Werkzeug and tests declaration identity, aliases, package exports and
inventory controls. The prototype uses a separate Python syntax pass.
Native reproduction of those results remains open.

[R220](../../../docs/research/2026-12-12/03-native-locations.md) reproduced
the caller locations in Rust. Six target bindings remain open. See the
[native boundary](research.md#native-boundary).

[R221](../../../docs/research/2026-12-12/04-import-witnesses.md) traces
the six remaining calls from supplied locations. Automatic scope selection
remains unverified. See the [review boundary](research.md#import-evidence).

[Flask trial](../../../docs/research/2026-12-12/05-flask-seeds.md) and
[proposed v2.4.0 design](design.md) supersede the initial revise decision
for the bounded Python slice only. See [RD8–RD10](rd8-gate.md).
