# R323 · The handler reversed the launcher's change

**Revise.** The final v5 call and all four public responses matched
the original, yet all four requests reaching the handler had changed.
Keep received arguments separate from transformed inputs and replies.
The independent structural check retained the missing endpoint and
refused stale emit without a target runtime.

Written and executed 2026-12-17. Commands 19:58:49–19:59:11 UTC.
[Group 241](../../../.kiro/task_241_handover.md) covers D.1–2 and A.3
in the [gate](../../../.kiro/specs/unified-language-support/prototype-gate.md#compensating-edits).

## H-ULS-241 and method

[Protocol](uls-crossing/protocol.md) at fbf7f1a and
[controller](uls-crossing/cross.py) at 101c25a. Use clean ESM builds
of MIT uuid v11.0.5, the [R304 observer](../2026-12-16/uls-d/probe.mjs)
and the [R320 CLI](uls-snapshot/README.md) in isolated Linux copies.
No additional hook. An undetected altered request or disagreement
between plain and traced output defeats the proposal. The independent
[audit](uls-crossing/audit.py) computes uuid5 from the expected inputs
and compares the ordered trace, raw digests, exceptions and exits.

## Results

The JavaScript launcher added a leading exclamation mark before
import. The TypeScript handler removed one before the v5 call.
With both edits, example.com reached the handler as !example.com,
then reached v5 as example.com with the DNS namespace and no remaining
arguments. The original, handler alone and repair returned the same
UUID as the pair. The launcher alone returned a different UUID for
all three valid inputs. The padded namespace produced the same
Invalid UUID TypeError and exit 1 across all five builds. Direct and
integrated calls, Unicode and padded names are in the [archive](uls-crossing/README.md).

- All six syntax checks and six sets of 19 upstream tests passed,
  including the missing-handler copy. That copy could not launch.
  The structural report identified its missing target.
- Each complete build had 125 matching file digests. The observed
  loaded handler matched the reviewed target. Each static analysis
  kept the crossing explicitly unverified. Removing Node from PATH
  prevented execution. Changing only emitted code invalidated the
  previous snapshot. Fresh review with Node still off PATH restored
  a located gap and a different digest. No structural pass was
  mistaken for end-to-end execution.
- [Two audits](uls-crossing/audit.txt) agreed on 94 calls and 21.827
  summed seconds. No retries. 216,020 KiB scratch including replay.
  174 new script lines reused a 33-line observer, the R320 binary,
  Node 24.22.1 and the locked TypeScript 5.0.4 toolchain.

This comparison still relies on the emitted spelling recognized by
the observer. The input set excludes original names beginning with
the prefix. It makes no general equivalence claim. Installed runtime
isolation, publication and migration remain separate obligations.
