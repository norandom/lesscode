# R298 · Language support before alignment

**Python and TypeScript have ordinary driver packs. JavaScript still
needs its own grammar selection and pack.** A simple JavaScript file
parsed when labelled TypeScript. That result cannot establish JavaScript
support. Only Python exposes discovery starting from a function.

Retrospective inventory written 2026-12-16 at 17:20 UTC. The earlier
read-only inspection and CLI probes ran on 2026-12-16 before the
17:13:59 UTC checkpoint. Exact start and finish times and raw terminal
output were not archived. The summary below is suitable for planning.
The [new feasibility gate](../../../.kiro/specs/unified-language-support/prototype-gate.md)
remains unrun. See [requirements 1–4](../../../.kiro/specs/unified-language-support/requirements.md)
and the [alignment review](../../../.kiro/specs/unified-language-support/alignment.md).

## Question and evidence

Can the current driver accept each language by its own name, identify a
branch and generate a valid source change? A rejected language name
rules out the ordinary path. An accepted file establishes only the
operation exercised on that input.

At Lesscode revision `5090662` the [manifest](../../../native/Cargo.toml)
enables Tree-sitter grammars through ast-grep for Python, TypeScript,
Java and Rust. The [registry](../../../native/src/adapters/driver/registry.rs)
embeds those four packs and the [CLI](../../../native/src/cli_deconvolute.rs)
enumerates their names and aliases. The separate [comparison code](../../../native/src/lib.rs)
recognizes TSX. The [Python discovery command](../../agents.md#find-a-python-responsibility)
reads up to 100 Python files. Review the [earlier adapter audit](../../../.kiro/specs/typescript-deconvolution-adapter/spec.json)
before interpreting the old TypeScript and JavaScript profile name.

The local Linux x64 debug binary reported version 2.5.1 and SHA-256
`d94977d22f95e6d1a4018c1e9fe6188b0288ff7f3f08a4c4cf91d9fe85ab146c`.
Its exact build revision is unknown. The probe mounted that binary
read-only in a network-disabled rust:1.98.1-bookworm container.
The four inputs were disposable snippets. No target project, package
install or test suite participated.

| Input | Requested language | Observed outcome |
| --- | --- | --- |
| a.py | python | Analysis and mutation exited 0, four changed files |
| a.ts | typescript | Analysis and mutation exited 0, four changed files |
| a.js | javascript and js separately | Both analyses rejected the language with exit 3 |
| a.js | typescript | Analysis exited 0 |
| a.tsx | tsx | Analysis rejected the language with exit 3 |
| a.tsx | typescript | Analysis rejected the JSX syntax with exit 3 |

## Reproduce the probes

Use an empty container directory with the matching binary on PATH as
`lc`. Run the calls independently so the expected errors remain visible.

```bash
printf 'def f(x):\n    if x > 0:\n        return True\n    return False\n' > a.py
echo 'export function f(x: number) { if (x > 0) return true; return false; }' > a.ts
echo 'export function f(x) { if (x > 0) return true; return false; }' > a.js
echo 'export const View = () => <div>Hello</div>;' > a.tsx
for pair in 'python a.py' 'typescript a.ts' 'javascript a.js' 'js a.js' 'typescript a.js' 'tsx a.tsx' 'typescript a.tsx'; do
    set -- $pair
    lc deconvolute analyze --lang "$1" --source "$2" --out "$1-$2.json"
    echo "$pair exit $?"
    if [[ "$2" = a.py || "$2" = a.ts ]]; then
        lc deconvolute mutate --lang "$1" --source "$2" --out-dir "mut-$1" --out "changes-$1"
        echo "$pair mutation exit $?"
        ls "mut-$1" | wc -l
    fi
done
lc deconvolute discover --help
```

## Decision and limits

Keep structural analysis, binding, observed execution and solver evidence
separate. No experiment here established a fault detection rate, model
fidelity, mixed-language transfer or a reduction. Java and Rust are
included from source inspection only. No C or C++ checks ran. The
owner prioritized alignment of the five languages before continuing
the [experiment stream](../../../.kiro/specs/solver-guided-reduction/research-loop.md).
The proposed follow-up to [R297](08-qr-ordered-pairs.md) stays deferred.
