# Compare the revised candidate

Reuse the [selection setup](../uls-reviewed-scope/README.md) through
case generation. Replace the disposable source/native with a clean
export of 85261a25's native tree and apply [the full diff](revised.diff.xz)
with git apply -p2 from the disposable source root. Keep the Cargo
cache, target directory and fixtures. Run the same offline build
and probe once on a clean case tree. For Dagger use the same diff
on the filtered clean CI export. Use the existing repository module.

For offline comparison extract [the first evidence](../uls-reviewed-scope/evidence.tar.xz)
and [the second evidence](evidence.tar.xz) in the same disposable folder.
Run compare.py there. Compare command arguments, review values, exit
and both streams. Exclude timestamps from equality. The budget receipt
uses the registered candidate tree and the already built R405 checker.
