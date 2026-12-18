# Missed input and repair replay

From the checkout in Bash, set V to a fresh absolute lesscode-owned
scratch directory. Use [the same images as R406](../uls-selected-workers/README.md)
and [the bounds](protocol.md). For an offline audit extract results.tar.xz
in a fresh directory, change into it and run this folder's audit.py.
For live capture use the following commands.

```bash
set -eu
export V
R=$PWD/docs/research/2026-12-18
K=$R/uls-protected-workers
bash "$R/uls-selected-workers/setup.sh"
for lang in js py; do bash "$R/uls-selected-workers/install.sh" "$lang"; done
bash "$K/stage.sh"
cd "$V"
for lang in js py; do python3 -B protect.py "$lang"; done
python3 -B "$K/audit.py"
```

The project's test entry changes only after the two original-suite
checks. The alternate implementation is present before both. The
worker selector follows the declared branch to observe the actual
frame. The ordinary suite runs without profiling. The five selected
regression runs per project capture state, including both attempts
with the first edit and the intervening fault. The history check
is confined to this harness.
