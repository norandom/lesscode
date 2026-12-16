"""Materialize only named regular members of digest-checked archives."""
import hashlib
from pathlib import Path
import tarfile

JAVA = "java/org/apache/commons/csv/"
ROOT = "src/main/" + JAVA
# Language, seed function, ordered production scope, tests, context.
CASES = {
    "py": ("python", "base64_decode",
           ["src/itsdangerous/" + f + ".py" for f in ("encoding", "exc", "url_safe", "__init__")],
           ["tests/test_itsdangerous/test_encoding.py", "tests/test_itsdangerous/test_url_safe.py"],
           ["LICENSE.txt", "pyproject.toml", "src/itsdangerous/py.typed"]),
    "ts": ("typescript", "version",
           ["src/" + f + ".ts" for f in ("version", "validate", "regex", "index", "nil", "max")],
           ["src/test/version.test.ts", "src/test/test_constants.ts"],
           ["LICENSE.md", "package.json", "package-lock.json", "tsconfig.json",
            "tsconfig.base.json", "tsconfig.esm.json", "tsconfig.cjs.json"]),
    "js": ("javascript", "version",
           ["src/" + f + ".js" for f in ("version", "validate", "regex", "index", "nil")],
           ["test/unit/version.test.js"],
           ["LICENSE.md", "package.json", "package-lock.json", "rollup.config.js"]),
    "java": ("java", "nextRecord",
             [ROOT + f + ".java" for f in ("CSVParser", "Lexer", "Token", "ExtendedBufferedReader")],
             ["src/test/" + JAVA + f + ".java" for f in ("CSVParserTest", "LexerTest")],
             ["pom.xml", "LICENSE.txt", "NOTICE.txt"]),
    "rs": ("rust", "push_alphanumeric_data",
           ["src/" + f + ".rs" for f in ("bits", "types", "cast", "lib", "optimize")],
           [],  # unit tests are inside the measured files
           ["LICENSE-APACHE.txt", "LICENSE-MIT.txt", "Cargo.toml", "Cargo.toml.orig",
            "Cargo.lock", ".cargo_vcs_info.json"]),
}


def materialize():
    digests = {name: h for h, name in (s.split() for s in Path("out/archives.sha256").read_text().splitlines())}
    inventory = []
    for key, (_, _, scope, tests, metadata) in CASES.items():
        path = f"archives/{key}.tgz"
        assert hashlib.sha256(Path(path).read_bytes()).hexdigest() == digests[path]
        with tarfile.open(path) as archive:
            members = {m.name.partition("/")[2]: m for m in archive if m.isfile()}
            for name in sorted(members):
                role = ("scope+inline" if key == "rs" else "scope") if name in scope else (
                    "test" if name in tests else "context" if name in metadata else "omitted")
                inventory.append(f"{key}\t{role}\t{name}\n")
            for name in scope + tests + metadata:
                target = Path("corpus", key, name)
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(archive.extractfile(members[name]).read())
    Path("out/population.tsv").write_text("".join(inventory))


def controls():
    def put(name, body):
        path = Path("controls", name)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(body + "\n")

    plain = "export function read(x) { return x.value; }"
    for suffix in ("ts", "js", "mjs", "cjs", "mts", "cts"):
        put("plain." + suffix, plain)
    for suffix in ("tsx", "jsx"):
        put("view." + suffix, "export function view() { return <div/>; }")
    put("api.d.ts", "export declare function read(x: number): number;")
    put("bad.ts", "export function broken( { return 1;")
    put("mixed/tsconfig.json", '{"compilerOptions":{"allowJs":true}}')
    put("mixed/package.json", '{"type":"module"}')
    put("mixed/nested/package.json", '{"type":"commonjs"}')
    for prefix in ("mixed", "mixed/nested"):
        put(prefix + "/read.js", plain)
    put("mixed/use.ts", "import {read} from './read.js';\nexport function use(x: any) { return read(x); }")
    put("names/src/a.py", "def f(): return 1\ndef f(): return 2")
    # Same seed, altered helper, then an explicitly narrowed discovery root.
    for prefix, value in (("full", 1), ("changed", 2)):
        put(prefix + "/src/app/main.py", "from other import helper\ndef f(): return helper()")
        put(prefix + "/src/other.py", "from leaf import g\ndef helper(): return g()")
        put(prefix + "/src/leaf.py", f"def g(): return {value}")
        put(prefix + "/src/app/stub.pyi", "def f() -> int: ...")
    put("broken/src/a.py", "def f(:\n    return 1")


if __name__ == "__main__":
    materialize()
    controls()
