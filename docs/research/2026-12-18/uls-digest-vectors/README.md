# Digest comparison

Use the [R407 disposable source and image](../uls-scope-limits/README.md)
with the existing offline Cargo registry. Copy vectors.rs to
source/native/examples and verify.py to the trial root. Supply R365's
uls-compact-receipt/evidence/repair.evidence.json and records.json
from [the worker archive](../uls-selected-workers/results.tar.xz)
there. Use the R405 container with the same dev build settings.

```bash
sha256sum -c vectors.sha256
cargo build --manifest-path source/native/Cargo.toml --locked --offline --example vectors -j2
python3 -B verify.py
```

Copy [the input hashes](vectors.sha256) before replay. Compare the
resulting [vector list](vectors.json) byte for byte. Each tuple
contains a label, the exact hexadecimal wire bytes and either a digest
or the literal refuse. The invocation receipt itself remains unchanged.
