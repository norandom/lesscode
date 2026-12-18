# Replay the selected workers

From the checkout root in Bash, set V to a fresh absolute directory in
~/.cache/lesscode. Use [the frozen bounds](protocol.md) for a live run.
The two images in the evidence must already be present. Only dependency
installation uses the network. The original source archives and JS lock
are in the repository. The Python install records the resolved versions.

```bash
set -eu
export V
K=$PWD/docs/research/2026-12-18/uls-selected-workers
bash "$K/setup.sh"
cp "$K/capture.py" "$V/capture_worker.py"
cp "$K"/{watch.cjs,run.py,produce.py} "$V/"
```

For offline verification after setup, extract the saved observations
and regenerate the partial records from those exact inputs.

```bash
cd "$V"
tar xf "$K/results.tar.xz"
sha256sum --quiet -c workers.sha256 inputs.txt
python3 -B produce.py
sha256sum -c records.sha256
```

For live capture use a new setup and omit the offline step. Start in
the checkout. Verify the input and image identities against the archive
before proceeding.

```bash
for lang in js py; do bash "$K/install.sh" "$lang"; done
cd "$V"
for lang in js py; do
  for arm in base equal fault repair; do python3 -B run.py "$lang" "$arm"; done
done
python3 -B produce.py
```

The two tests retain their original bytes. The worker records live
locations and observations. The producer uses the reviewed test
shape and known source edits to check them. AVA reports the first failed
JavaScript assertion and continues executing the
three calls. Python stops after the first call on the fault.
