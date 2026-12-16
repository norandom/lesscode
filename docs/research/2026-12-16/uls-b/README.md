# Replaying Group B

Start with the [pre-execution protocol](protocol.md). The archives are
relative to one disposable directory. Verify them before unpacking.
Run the following from this directory on Linux with the Rust image
identified in [run.sh](run.sh). Use fresh scratch under the repository
storage gate. The audit needs Python in the image and no target builds.

```bash
set -eu
kit=$PWD
sha256sum -c SHA256SUMS
scratch=$(mktemp -d "$HOME/.cache/lesscode/uls-b-replay.XXXXXX")
cd "$scratch"
for archive in sources static runs; do tar xf "$kit/$archive.tar.xz"; done
grep '  cases/' "$kit/inputs.sha256" | sha256sum --quiet -c -
image=sha256:93ce27a88655056a51dbdd8f5f2d7ddc071c7b0070fb288a37b5a285fc83971e
docker run --rm --network none -u "$(id -u):$(id -g)" -v "$PWD:/w:ro" \
  -v "$kit:/kit:ro" -w /w "$image" python3 /kit/audit.py > replay.tsv
cmp replay.tsv "$kit/observations.tsv"
```

[Static results](scope.md) describe all native calls. Compare each
A-prefixed stream with its corresponding A2 stream after unpacking
[the original runs](../uls-a/real.tar.xz). The new runs store start,
end, status, stdout in out and stderr in err. The folder name gives
language, edit, observation method and sample or challenge. Extra files
preserve compiler resolution, emitted JS and digests, the JS package
marker, Java bytecode listings and Rust MIR. The first audit reproduced
the TSV from this archive. In a disposable extraction, copying the Python
base sample out over its fault counterpart made the trace comparison fail.
Archive substitution is a research control only.

## Rebuild the cases

In another fresh directory, extract [A inputs](../uls-a/inputs.tar.xz)
and sources.tar.xz. Populate full/py, full/ts, full/js and full/java
from the verified [A archives](../uls-a/protocol.md), stripping the
first path component. Alternatively use the corresponding cases/
directories as full/ inputs after removing the observer and generated
callbacks from those copies. Use the original corpus/rs for Rust.
Move cases/ aside before regeneration. The [manifest](inputs.sha256)
covers every resulting source, support and test file, all copies and
the input tools and archives. For example, from a fresh directory
using the selected sources alone and kit and image set as above, run

```bash
tar xf "$kit/../uls-a/inputs.tar.xz"
tar xf "$kit/sources.tar.xz"
mv cases full
rm full/py/src/observe.py full/ts/src/callbacks.ts full/js/src/callbacks.js
rm full/java/Observe.java full/ts/observe.mjs full/js/observe.mjs
docker run --rm --network none -u "$(id -u):$(id -g)" -v "$PWD:/w" \
  -v "$kit:/kit:ro" -w /w "$image" python3 /kit/prepare.py /kit
grep -E '  (cases|arms|trace|corpus|out)/' "$kit/inputs.sha256" | sha256sum --quiet -c -
```

For a new execution supply the identical frozen core at tools/core
and Linux x64 Node v24.22.1 at tools/node. Run `bash "$kit/fetch.sh"`
to extract the three npm archives after SHA-512 lock checks. Obtain
commons-io-2.16.1.jar and commons-codec-1.16.1.jar under deps/ from
Maven Central using the group, artifact and version in cases/java/pom.xml.
Each group equals the artifact. Verify all hashes. The Rust image also
provides CPython 3.11.2. The second image supplies Temurin 21.0.13.1.
Use `bash "$kit/run.sh" "$kit" scopes`, then sample and challenge in
that order, checking exits after each stage. Run the audit on the
fresh results. Keep evidence separate and clean only the owned scratch
after checking for active users.

The selected sources include itsdangerous under BSD-3-Clause, both uuid
versions under MIT, Commons CSV under Apache-2.0 and qrcode under MIT or
Apache-2.0. See the accompanying licences and notices. No dependency
archives or target executables are distributed here.
