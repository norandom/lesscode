# B2 · What the native commands expose

All 15 calls completed. In [the raw output](static.tar.xz),
`results/static/log` gives each name, UTC start, seconds, exit and
arguments. Each stem has .out and .err. Compare the five A-prefixed
pairs to out/A2 in [the original archive](../uls-a/real.tar.xz).
Both streams were byte-identical in each pair. The exits still match
[the A matrix](../uls-a/matrix.tsv). The original TS package scope
still fails at index.ts:1:7.

| New scope | Files | Edges | Native result for the chosen site |
| --- | ---: | ---: | --- |
| Python | 9 | 103 | Serializer.loads has edges to both want_bytes files and all three unsign files. |
| TypeScript | 9 | 5 | v4 has two rng edges, Node and browser. The per-file call_occurrences value is zero for v4.ts even though three edges originate there. |
| JavaScript | 7 requested | unavailable | Unsupported language, exit 3. |
| Java | 12 | 373 | parseEncapsulatedToken names all three getCurrentLineNumber owners. The direct same-name forwarding call at Lexer:107 has no corresponding edge. nextToken names the observer and the extended reader for read. |
| Rust | 5 | 74 | push_header connects to both files defining length_bits_count. The function pointer call through write in observe has no edges to the two target methods. |

The [driver](../../../../native/src/adapters/driver/calls.rs) indexes
declarations by name and deduplicates file and function tuples. The
scope receipt has no selected declaration, overload, use span or effect
sequence. These are structural results. A zero exit cannot accept or
reject an edit. No complete verdict was issued.

Python discovery exits 0 with review required and completeness false.
It locates Serializer.load at serializer.py:347–349. Both self.loads and
f.read remain unresolved. TestSerializer.test_file at test_serializer.py:119
appears as an unresolved alternative alongside the observer. There are
zero direct tests. The one hop does not reach the signer choice. The
other four discovery commands refuse the language with exit 3 before
examining the source or test roots. None reports a dispatch-specific
refusal tied to divergent effects.
