# Checkpoint 370 · First session and upgrades · 2026-12-20

The [quickstart](../README.md#quickstart) now follows one checkout
discount example from the language and coverage check through the first
agent prompt, a regression and a decision about sharing code. It gives
the observed reduction range before installation and separates an
existing agent's model from optional Lesscode generation. The
[update instructions](../docs/agents.md#back-up-and-update-the-skills)
explain how different personal copies block the skill update, even after
the CLI was replaced. This changes documentation only.

## Verification

- Ran the published installer in an isolated Ubuntu 24.04 container
  with the model option enabled. Verified core 3.0.0 and helper 0.1.0.
  With no settings, the offline status command returned 2 as specified.
  The interactive menu opened and Skip returned 0 without creating a
  profile. No real API key, paid request or live endpoint was used.
- Ran the exact Bash update block against four simulated profiles
  populated from the 2.5.1 tag. It retained 16 old folders in the backup
  and left all five skill trees in each destination matching 3.0.0.
  No personal installation was changed. Reviewed the documented Windows
  path against the scripts. No Windows, macOS or live agent trial.
- Checked 95 local links and anchors. Compared the table against the
  archived density receipts and the Rust example from checkpoint 369.
  Kiro skills were unavailable. Inline review, CLI status and check
  confirmed the published spec remains complete with zero warnings.
  [The preceding documentation run](https://github.com/norandom/lesscode/actions/runs/50602278081)
  and this tip have separate hosted checks.

## Storage

Home and Docker retained 219 and 243 GiB free respectively. The native
target remained at 16,294,036 KiB and Dagger at 160 KiB. Removed the
isolated installer container and 54,160 KiB uls-readme-370 directory
after checking ownership, mounts and active users. Retained 28 KiB in
~/.cache/lesscode/uls-readme-370-evidence for the script, logs and Rust
receipt. The whole tree measured 2,891,348 KiB before the hosted captures.
