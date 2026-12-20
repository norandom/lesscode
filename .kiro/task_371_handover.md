# Checkpoint 371 · Lesscode 3.0 documentation · 2026-12-20

The [quickstart](../README.md#quickstart) and linked user guides now
cover 3.0.0 only. Installer URLs and binary selection use v3.0.0.
The guide keeps the first agent session, optional LLM setup, language
coverage, current skill conflict handling and measured trial results.
The Python example uses inventory and reviewed discovery. The release
tag, shipped artifacts, research archives and release evidence are intact.

## Verification

- Ran the pinned shell installer in disposable Ubuntu 24.04. It reported
  core 3.0.0. A separate download for optional model setup stalled.
  Fetched the same pinned script with a timeout, compared its bytes with
  the checkout and installed the helper successfully. No live model call.
- On a small checkout example the published CLI located both production
  sources and the Python test. Reviewed discovery reported incomplete
  evidence. The two-file measurement passed. The guide asks the reader
  to check gaps before drawing conclusions.
- Checked 144 local links and anchors, fenced blocks, version references
  and all five density comparisons. Inline review and Kiro CLI status and
  check covered the completed spec with zero errors and warnings. Kiro
  skills were unavailable. Windows and macOS instructions were inspected
  without installing on those platforms. No live agent trial.
- Documentation only. Hosted checks on each documentation commit remain
  separate from the release run.

## Storage

Home and Docker retained 219 and 243 GiB free. Shared native/target
remained at 16,294,036 KiB. Dagger measured 160 KiB. Removed the isolated
installer container and inactive 34,064 KiB uls-readme-371 scratch tree
after checking mounts, ownership and users. Retained 40 KiB in
~/.cache/lesscode/uls-readme-371-evidence for logs and CLI output.
The whole cache tree measured 2,891,444 KiB before the hosted captures.
