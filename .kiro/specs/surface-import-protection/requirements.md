# Python import scanning in the surface report

Plan `/home/mc/.cache/lesscode/surface-b98b99f/plan.json` at `b98b99fcfc9327c02264cead51f6b86855f56e63`.

Test command `sh -c exec docker exec -w "$PWD" lc-surface-b98b99f cargo nextest run --locked --manifest-path native/Cargo.toml --test surface --test regenerator --test-threads 4 --no-fail-fast`.

All six functions with missed faults were chosen. None reported separately or excluded.
Four traversal faults timed out. No fault was planted in `omap_get`.
Relative imports can produce different reports at different roots. This stage leaves that discrepancy open.

## 1. `scan_uses`

Recognize qualified setattr calls and dotted patch targets in scope. Ignore calls lacking a second positional argument.

Missed faults `arg_literal:string->empty@385:43`, `swap:<=-><@398:40`, `swap:&&->||@402:52`, `negate@408:30`, `negate@413:35`, `drop_statement@414:36`.

## 2. `scan_imports`

Report module imports even without subsequent attribute reads. Follow aliases and imports nested inside blocks.

Missed faults `drop_statement@304:12`, `negate@314:31`, `drop_statement@315:32`, `drop_statement@316:32`, `drop_statement@337:28`.

## 3. `imported_names`

For renamed imports report the original symbol, excluding the source module itself.

Missed faults `arg_literal:string->empty@240:34`, `arg_literal:string->empty@252:68`, `arg_literal:string->empty@252:89`, `drop_statement@253:20`.

## 4. `module_name`

Retain the package prefix and dotted path for modules outside the default scan directories.

Missed faults `swap:&&->||@39:46`, `arg_literal:string->empty@43:22`.

## 5. `upsert`

Resolve a reused alias to its last binding.

Missed faults `drop_statement@215:8`.

## 6. `module_text`

Accept future imports without requiring a module field.

Missed faults `rewrite:try_expression@228:15`.
