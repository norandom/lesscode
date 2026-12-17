# Replay the Python cursor comparison

Read the [limits](limits.md), [protocol](protocol.md) and
[decisions](decisions.md). Use Linux with Docker, Bash, GNU tar,
Python 3.11 in the image and a fresh scratch directory under the
project storage limits. The pinned image is rust:1.98.1-bookworm.
The offline audit needs neither the native engine nor test packages.

## Archived results

Start in this directory.

```bash
set -euo pipefail
kit=$PWD
b=$(realpath ../../2026-12-16/uls-b)
c=$(realpath ../../2026-12-16/uls-c)
for dir in "$kit" "$b" "$c"; do
    (cd "$dir" && sha256sum --quiet -c SHA256SUMS)
done
image=sha256:93ce27a88655056a51dbdd8f5f2d7ddc071c7b0070fb288a37b5a285fc83971e
prepare() {
    scratch=$(mktemp -d "$HOME/.cache/lesscode/uls-cursor-review.XXXXXX")
    cd "$scratch"
    tar xf "$b/sources.tar.xz" cases/py
    tar xf "$c/inputs.tar.xz" frozen/py
    sha256sum --quiet -c "$kit/inputs.sha256"
    mkdir kit
    cp "$kit"/{study,project}.py "$c/runner.sh" kit/
}
run_trial() {
    docker run --rm --network none --cpus 2 --memory 2g \
        -u "$(id -u):$(id -g)" -v "$scratch:/trial" -v "$scratch/kit:/kit:ro" \
        -v "$kit:/study:ro" -v "$c:/prior:ro" -w /trial "$image" "$@"
}
prepare
tar xf "$kit/results.tar.xz"
run_trial python3 /study/audit.py > audit.txt
cmp audit.txt "$kit/audit.txt"
```

The [archive](results.tar.xz) retains logs/commands with one JSON
line per command giving key, exit code, UTC start and end in Unix
nanoseconds, working directory and arguments. Read KEY.out and
KEY.err together. Under logs each case has a Git bundle, the actual
declaration and verdict snapshot, and native base and candidate
configurations and run receipts. The protected workers' diagnostics
are in the run receipt. The checkout with the reviewed declaration
is represented by review.bundle.

## Fresh comparison

Use the definitions above in another scratch directory. Supply the
frozen core from [Group A](../../2026-12-16/uls-a/README.md) at tools/core.
Package downloads occur during setup. Project execution stays offline.

```bash
prepare
mkdir tools
tar xf "$c/receipts.tar.xz" receipts/py
# Place the verified core binary at tools/core before the tool check.
curl -fsSL --max-time 40 https://deb.debian.org/debian/pool/main/z/z3/z3_4.8.12-3.1_amd64.deb -o z3.deb
grep ' z3.deb$' "$kit/tools.sha256" | sha256sum --quiet -c -
dpkg-deb -x z3.deb z3-root
cp z3-root/usr/bin/z3 tools/
sha256sum --quiet -c "$kit/tools.sha256"
uv pip install --target "$scratch/tools/py" --python-version 3.11 --no-compile --no-deps \
    pytest==9.1.1 pytest-xdist==3.8.0 execnet==2.1.2 iniconfig==2.3.1 \
    packaging==26.4 pluggy==1.7.0 pygments==2.21.0
find tools/py -type f -name '*.py' -print0 | LC_ALL=C sort -z | xargs -0 sha256sum | sha256sum > py.digest
cmp py.digest "$kit/python.sha256"
run_trial python3 /kit/study.py setup
run_trial python3 /kit/study.py direct structural
run_trial python3 /kit/study.py original equivalent
run_trial python3 /kit/study.py fault
```

Stop to inspect the accepted fault. The known observation is external.
Keep that verdict local. Continue with the separate history and plan.

```bash
run_trial python3 /kit/study.py protected repair
run_trial python3 /kit/study.py review
```

The reviewed route is a local study fixture. Its policy requests
Python observation coverage without registering an implementation.
Inspect review-work/baseline.json, obligation.json and solver, then
the ordinary mutation outputs in faults. The controller imposes
the frozen wall limit. It prints each underlying exit code. Stop
at unsupported coverage. Retain all available partial outputs and
do not record any step or alter the frozen scope.

## Challenge replay

In the archived replay scratch directory use the following.

```bash
run_trial python3 /study/challenge.py > challenges.txt
cmp challenges.txt "$kit/challenges.txt"
run_trial python3 /study/audit.py > again.txt
cmp again.txt "$kit/audit.txt"
```

The [challenges](challenge.py) change separate temporary copies.
They exchange a profile trace, substitute an accepted verdict from
another revision and change one unsupported row to covered. Require
each check to fail for its specific reason. Keep the archives.
Remove only the allocated directories after checking ownership
and active users. Fresh runs can differ in timings, scheduling,
temporary paths, Git IDs and the number of completed mutations.
