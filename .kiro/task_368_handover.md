# Checkpoint 368 · Lesscode 3.0.0 · 2026-12-19

**Published.** The owner approved [v3.0.0](https://github.com/norandom/lesscode/releases/tag/v3.0.0)
after the [combined review](specs/unified-language-support/verification/release/README.md).
The annotated tag resolves to 827a1b289da6689e3ac4d10afdf2c53a2de7d696.
Both the [candidate](https://github.com/norandom/lesscode/actions/runs/50534175405)
and [qualification evidence](https://github.com/norandom/lesscode/actions/runs/50539341337)
passed all six hosted jobs. Only the candidate was tagged.

## Publication checks

After all five builds passed, the owner's approval was applied to the
release environment for that tag and revision. [The workflow](https://github.com/norandom/lesscode/actions/runs/50545670489)
signed the assets, attested the archives and published the latest release
at 22:15:10 UTC. Verification on downloaded copies covered the following.

- All 26 asset names, lengths and SHA-256 digests matched GitHub.
  Both installers matched Git at the tag.
- Pinned zipsign 0.2.2 verified all 11 archive signatures and the
  detached SHA256SUMS signature against the public key from the tag.
  All 24 entries and 11 individual checksum files matched.
- GitHub CLI verified all 11 attestations against the release workflow,
  tag ref and full source revision. All 15 skills, setup, documentation
  and license files matched Git in the skills ZIP and every core package.
- The x86-64 Linux core and model ran on Ubuntu 24.04, reporting versions
  3.0.0 and 0.1.0 respectively. Discovery help included the caller and
  snapshot flags. An earlier launch on Bookworm stopped at the documented
  glibc 2.39 requirement. Older Linux installations need a source build.
  The other platforms ran their binary version checks in hosted builds.

## Closeout

Kiro skills were unavailable. Inline review, CLI status, check, graph and
criterion checks covered all 15 children and 44 criteria. This update
records the release on main. It changes no tagged source or assets.
No remaining task or release decision is open for this specification.

Home had 218 GiB free and Docker had 243 GiB before and after the
checks. The shared native/target remained at 16,294,036 KiB and Dagger
at 216 KiB. Removed the inactive 143,040 KiB verifier build and downloads
under ~/.cache/lesscode/uls-release-verify-368 after checking ownership
and mounts. The retained cache tree grew from 2,883,584 to 2,883,900 KiB.
The additional 316 KiB in uls-release-367-evidence/publication contains
the signed manifest, public key, workflow record, provenance and logs.
Hosted evidence for the closeout commit is collected separately.
