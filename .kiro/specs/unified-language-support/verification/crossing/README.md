# Reproduce the reviewed import

Use a fresh offline Linux compiler container with Git, Python 3 and
Node 24.22.1. Mount an empty scratch directory as /trial. Install
the candidate as /trial/bin/lesscode-core and Node as /trial/node.
Verify [R427](../../../../../docs/research/2026-12-19/uls-portable-replay/SHA256SUMS)
and unpack results.tar.xz under /trial/replay. The archived operator
review fixes the 125 original files, deployment variants and Node
digest. Retrieve its policy without checking out another branch.

```sh
cd /trial
mkdir frozen controls
git -C frozen init -q -b main
git -C frozen bundle unbundle ../replay/crossing/review.bundle
git -C frozen show 7493c9a7379d40032a94f0ca2a7cfa42728fd15b:policy > frozen/policy
echo '03c9a23b8c05d728c475aca2ce364504fff66fb6ffd6e2a72b00aab868860ffb  frozen/policy' | sha256sum -c -
kit=/repo/.kiro/specs/unified-language-support/verification/crossing
cd controls
for key in base caller callee both restored missing stale0 stale1 stale2 stale3
do
  python3 "$kit/run.py" /trial/bin/lesscode-core /trial "$key" || exit 1
done
(cd base/repo && python3 "$kit/dirty.py" /trial/bin/lesscode-core)
```

Each independent history starts with a new operator commit. The worker
invokes the library's existing test suite and exercises validation
directly. The launcher check is syntax only. The integrated invocation
compares plain execution with a fixed, reviewed probe. The probe
requires a unique marker in this particular emit. It cannot observe
another command by inference. The replay does not invoke a compiler.
No private selection crosses repositories.
