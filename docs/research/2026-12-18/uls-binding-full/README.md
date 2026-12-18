# Read-only binding trial

Use the SHA-verified R347 full distributions, extract them with its
inventory script into a fresh lesscode-owned `W`, and copy the frozen
R346 core to `W/tools/core`. The `run.py` and `controls.py` scripts
run in the pinned offline container with `/kit` bound to this folder.
No target project code is executed. The reports preserve command
outputs, including unresolved edges and stale/duplicate controls.
