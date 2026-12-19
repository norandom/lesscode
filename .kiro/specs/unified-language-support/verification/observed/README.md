# Group C command controls

Run these scripts only in a disposable Linux compiler container. Use the
repository toolchain, cargo-nextest and Git. The launcher copies are
test inputs for reviewed projects. The shipped workflow does not select
them by name.

Mount a fresh directory at `/trial` and put these scripts there. Use the
[R418 setup](../../../../../docs/research/2026-12-19/uls-direct-effects/setup.sh)
images and TypeScript integrity check. Copy Node to `rt/node`, extract
the TypeScript package to `rt/ts`, copy the JDK to `rt/jdk` and install
the pytest and xdist pair in `rt/pip` under that mount. Use
`/usr/bin/python3`, `/usr/local/cargo/bin` and `/cargo/bin/cargo-nextest`.
Run the native binary from outside the fixture folders. Keep Git identity
and all mutations local.

From an empty directory under the mount, run the following for each of
`python`, `javascript`, `typescript`, `java` and `rust`.

```sh
python3 /trial/five.py /trial/core "$language"
```

The check at 3.2 returns 2 on the verified repair because publication
is withheld. With publication enabled, set `EXPECTED=0`. Keep the
earlier refusal, second refusal, stale check and wrong predecessor
assertions unchanged.

For original targets, mount the [R425](../../../../../docs/research/2026-12-19/10-review-anchor.md)
Git histories at `/trial/js-case` and `/trial/py-case`. Use the original
lockfile and `npm ci --ignore-scripts` to supply `/trial/node_modules`.
The original projection and the pre-existing regression are read from
Git. The first version uses the original source with the protected tests.
The next two versions introduce different faults. The repair reverts
the source while retaining the regression.

```sh
python3 /trial/real.py /trial/core js originals
python3 /trial/real.py /trial/core py originals
```

The resulting directories contain private workflow state. Do not copy
that state to a fresh checkout. The durable summaries identify the
observations and control outcomes without granting publication rights.
