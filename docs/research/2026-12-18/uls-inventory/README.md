# Reproduce the full-distribution inventory

The six archives in `dist` are the pinned upstream distributions
from R331. Verify them with `cd dist && sha256sum -c SHA256SUMS`.
The repository study ran `inventory.py`, then applied one bounded
Rust pattern correction with `rust-correction.py`. `controls.py`
and `context.py` read the extracted distributions. Their negative
results are retained. The host trial used Python 3.14 and did not
execute target project code. Extract into a fresh lesscode-owned
scratch directory and set `W` to it before running the scripts.
The protocol sets the file and byte limits.
