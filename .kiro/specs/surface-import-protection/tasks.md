# Protect Python import scanning

Each task changes only `native/tests/surface.rs`. Keep production files unchanged. Store receipts in `pins/pin-<number>.json` and logs alongside them or in the external work directory if ignored.

- [x] 1. A nested from-import of a submodule records the module and attributes used through its alias.
  - Requirements 2, 3
  - Faults `drop_statement@304:12` (#18), `negate@314:31` (#20), `drop_statement@315:32` (#21), `drop_statement@316:32` (#22), `arg_literal:string->empty@252:68` (#14), `arg_literal:string->empty@252:89` (#15), `drop_statement@253:20` (#16)
- [x] 2. A plain module import contributes a module marker even when no attribute is read.
  - Requirements 2
  - Faults `drop_statement@337:28` (#26)
- [x] 3. A renamed symbol import lists the original symbol without treating the source module as another imported name.
  - Requirements 3
  - Faults `arg_literal:string->empty@240:34` (#11)
- [ ] 4. A module under a nondefault directory keeps its full dotted name.
  - Requirements 4
  - Faults `swap:&&->||@39:46` (#3), `arg_literal:string->empty@43:22` (#5)
- [ ] 5. When an alias is reassigned to another module, later reads belong to that module.
  - Requirements 5
  - Faults `drop_statement@215:8` (#6)
- [ ] 6. A future import without a module field leaves the report usable.
  - Requirements 6
  - Faults `rewrite:try_expression@228:15` (#8)
- [ ] 7. A qualified setattr call with a dotted string target records the patch only for a scoped module.
  - Requirements 1
  - Faults `arg_literal:string->empty@385:43` (#36), `swap:&&->||@402:52` (#43), `negate@408:30` (#45), `negate@413:35` (#46), `drop_statement@414:36` (#47)
- [ ] 8. A setattr call with only one positional argument contributes no patch and scanning continues.
  - Requirements 1
  - Faults `swap:<=-><@398:40` (#40)
- [ ] 9. Document any remaining faults and reasons in `write-offs.json` for owner review.

## Result

Not judged yet.
