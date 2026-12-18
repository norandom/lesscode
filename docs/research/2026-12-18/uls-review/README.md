# Replay the reviewed revision audit

Use Bash and Docker with the [pinned image](../../2026-12-17/uls-receivers/run.sh).
From the repository root the following command checks the archived
receipts and Git histories without building or running any project.

```bash
set -euo pipefail
export R=$PWD/docs/research/2026-12-17 Y=$PWD/docs/research/2026-12-18
export P=$R/uls-receivers Q=$R/uls-unseen
export I=$Y/uls-invocation K=$Y/uls-review
export W=$(mktemp -d "$HOME/.cache/lesscode/uls-review-replay.XXXXXX")
bash "$K/replay.sh" | diff -u "$K/audit.txt" -
```

Check ownership and inactivity before removing this scratch directory.
The [manifest](SHA256SUMS) covers the kit. The archive has an inner
manifest for the logs, histories and review inputs. The two measured
audits used the same code and independent extraction for the second.

## Historical setup

The [protocol](protocol.md) includes dated apparatus amendments.
Use [R337 setup variables](../uls-invocation/README.md) with I pointing
to that kit, K to a separate writable copy of this one and W to a new
private directory. Set A to the path below after changing W. Setup
alone retrieves pinned dependencies. The live procedures below describe
the recorded run, including failed routes. Do not retry adverse results.

```bash
export A=$W/source/native/src/step
trial(){ K="$W/kit" bash "$P/run.sh" "$@"; }
mkdir "$W/prev"
tar xf "$I/records.tar.xz" -C "$W/prev" logs
for l in py java rs ts js; do
  git clone -qb main "$W/prev/logs/$l/history.bundle" "$W/$l"
done
K="$I" bash "$I/setup.sh"
K="$I" python3 "$I/wire.py"
python3 "$K/wire.py"
trial sh /kit/build.sh
trial sh /kit/test.sh
python3 "$K/prepare.py"
(cd "$W" && sha256sum --quiet -c "$K/review.sha256")
trial bash -c 'for l in py js ts java rs; do python3 -Bu /kit/review.py "$l" >"$l-review.log" 2>&1; done'
```

The [review](review.py) reads blobs only at the separately pinned
[roots](roots.json) and reruns the baseline before deriving the policy.
The [history generator](session.py) uses the known fault and
[alternate repairs](variants.py). Each new input bundle contains
only the reviewed root, declaration, fault and proposed repair.
The native [overlay](wire.py) applies to the isolated R337 export.
There is no production installation.

## Recorded execution order

The [first batch](live.sh) preserved the failed non-Python opening
controls. After identifying the pytest assertion, the unused Rust
seed was moved to rs-held before that pending launch. Its log shows
the missing directory. No Rust candidate ran in that batch. The
[routing correction](routing.py) restores the non-Python adapter
and the reserved seed for the [second batch](reroute.sh). Both
batches launch two sequences inside one capped container. Inspect
each target log independently of the wrapper exit.

The initial copy of tools/old lost its executable bit. After verifying
the bytes, restore the mode from the original R337 binary before the
other reader commands. Use [resume.py](resume.py) in the original kit
for the missing Python reader controls. A duplicated Git branch name
halted JS before the crossing. Place [crossing_resume.py](crossing_resume.py)
in the routed kit and run it only against that exact state.

```bash
cp "$K/resume.py" "$W/kit/"
cp "$K/crossing_resume.py" "$W/routed/"
trial python3 -Bu /kit/resume.py py 2>&1 | tee "$W/py-resume.log"
K="$W/routed" bash "$P/run.sh" python3 -Bu /kit/crossing_resume.py js 2>&1 | tee "$W/js-resume.log"
bash "$K/collect.sh"
trial timeout 90 python3 -Bu /kit/audit.py
```

New runs will have different times, selection identifiers and Git
objects. Keep their artifacts separate from the archived comparison.
