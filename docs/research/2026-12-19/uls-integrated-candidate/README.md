# R426 replay

Use the [frozen protocol](protocol.md) and 8164a645's CLI and Group C
scripts. Check SHA256SUMS before extracting the result archive. The
two comparisons and five projects are independent.

Mount disposable scratch as /trial as described by the
[Group C controls](../../../../.kiro/specs/unified-language-support/verification/observed/README.md).
Use the original verification script at 8164a645 for these original
artifact paths. From the repository root set V to the host mount path.

```bash
export F="$V/entry"
export D="$PWD/docs/research/2026-12-19/uls-integrated-candidate"
export R="$PWD/docs/research/2026-12-17" Y="$PWD/docs/research/2026-12-18"
mkdir -p "$F/bin"
install -m 755 "$V/core33c" "$F/bin/lesscode-core"
timeout 270 bash "$D/migration.sh"
bash "$D/setup.sh"
cp "$D/interfaces.sh" "$F/"
```

Inside the Group C compiler container run
`bash /trial/entry/interfaces.sh`. Check five nonempty inputs reports
and every exit in each log. The script proceeds to the other projects
after a failed control.

Run `bash "$D/live.sh"` on the host. The R410 image is offline.
Expect the initial audit to stop on the import-only bin. Keep the
original commands and outputs. The independent join initially looked
for a file named inventory where the recorder saves inventory.out.
Run the two [apparatus corrections](diagnose.py) on those same
outputs. No new project invocation or revision pin is needed.

```bash
export W="$F/crossing" K="$F/crossing/kit"
cp "$D/diagnose.py" "$K"
bash "$R/uls-receivers/run.sh" env LESSCODE_REVIEW_REVISION="$(cat "$W/pin")" python3 -Bu /kit/diagnose.py
```

A new review created for reproduction has a different commit time.
The archive includes the exact policy and review commit for inspection.
The external join reads both components under one operator pin. It
does not extend native publication authority.
