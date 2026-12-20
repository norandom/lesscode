# Checkpoint 369 · Agent quickstart · 2026-12-20

Updated the [README](../README.md#quickstart) and [agent installation
guide](../docs/agents.md#install-globally-for-your-user) for the published
3.0.0 release. Covered a clean install, upgrade, agent prompts, support
boundaries and measured reductions. This documentation follow-up leaves
the [completed specification](specs/unified-language-support/spec.json),
release tag, installers and shipped skills unchanged.

## Verification

- A disposable Ubuntu 24.04 container installed the live release, with
  Python 3.12.3 and optional tools disabled. The installer matched the
  release script. The CLI reported 3.0.0 and exposed reviewed caller
  selection. All five installed skill folders matched the checkout.
- With 2.5.1 skills present, the installer copied the binary and refused
  to overwrite differing skills. After moving the four changed folders
  aside it retained protect-before-reduce. Repeating the upgrade for
  all four personal locations refreshed 16 copies and retained four.
  No personal profiles or user binaries were modified.
- The released binary reproduced the Rust receipt, including exit 1,
  1,846 to 1,716 leaves and 1,460 to 1,350 named syntax nodes. Checked
  the five displayed comparisons against the archived density receipts.
  All are marginal. This adds no JavaScript reduction measurement.
- Reviewed the prompts against the shipped workflow and Windows setup
  against the PowerShell installer. No interactive agent or Windows or
  macOS installation was run. Checked 86 local links and anchors. Kiro
  skills were unavailable. Inline review and CLI status and check found
  20 completed items including parents, zero errors and zero warnings.
- The [publication record on main](https://github.com/norandom/lesscode/actions/runs/50546856866)
  passed all six jobs. Linux had 26 successful exit records, 790 tests
  passed and 31 skipped. SG56 verified 12 record and eight guard refusals.

## Storage

Home had 218 GiB free before and 219 GiB after. Docker had 243 GiB free.
Shared native/target remained at 16,294,036 KiB. Dagger measured 120 KiB
before and 160 KiB after. Stopped the disposable installer container and
removed the inactive 58,312 KiB uls-readme-369 scratch directory after
ownership and mount checks. Retained 28 KiB of logs and the Rust receipt
in ~/.cache/lesscode/uls-readme-369-evidence. The previous checkpoint's
Linux artifact and hosted logs occupy 7,364 KiB under the 367 evidence
directory. The entire cache tree was 2,891,292 KiB before the hosted
run for this documentation change.
