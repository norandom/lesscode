# A3 · Boundary checks

All 39 commands and both streams are in `controls.tar.xz` under
`out/A3`. Each refusal below returned 3. As in A2, the predicted code
2 for a discovery language choice was wrong. No timeout or retry.

| Control | Observation | Decision |
| --- | --- | --- |
| py, ts, rs, JAVA | Identical analysis bytes to their A2 canonical forms. Literal py rejected for discovery. | Preserve explicit operation limits, normalize aliases in one place. |
| js, javascript, unknown, jsx, tsx | All unsupported as analysis choices, including identical source with .ts and .js suffixes under javascript. | No JavaScript selection by inheritance. |
| .ts, .mts, .cts, .js, .mjs, .cjs | Forced typescript accepts the same exported function under each suffix. | Receipt language records the chosen pack. Withhold module and runtime claims. |
| .jsx and .tsx | Both fail at 1:0 for the element under typescript. | Keep these paths distinct from the TSX metrics grammar. |
| .d.ts and .pyi | Analysis passes with zero TypeScript functions and one Python boundary respectively. Discovery excludes the stub. | Keep declaration roles distinct from runtime evidence. |
| Nested .js under module and commonjs packages | Equal syntax results under typescript after removing the path. Explicit javascript refused. | Package context is absent from the analysis result. |
| Mixed allowJs project | The only import in use.ts names ./read.js. Scope returns two edges including nested/read.js. | Preserve candidate counts. Require separate resolution before using a target as a binding. |
| Same-file duplicates | Unqualified f reports lines 1 and 2. Selecting 2 locates the second declaration. | Keep line and snapshot together. |
| Full, narrowed and altered roots | Three Python files yield a resolved helper at one hop. One file yields an unresolved helper. Both require review and exclude the stub. The unchanged snapshot repeats. Changing only leaf.py causes stale refusal. | Retain snapshot, exclusions and incompleteness. An omitted directory needs external review. |
| Broken Python and TypeScript | Both analyses, Python discovery and TypeScript scope reject parse errors. | Retain failure at the first located error. |

The mixed control isolates a false inference. A successful forced
pack selection and a name edge cannot identify an imported runtime
definition. The commands make structural claims only. A future binding
trial must discriminate between the two read definitions or refuse.
No semantic qualification or expansion of the mixed path follows.
