"""Run in the scratch directory after unpacking A and verifying the four archives."""
from pathlib import Path
import shutil
import sys

kit = Path(sys.argv[1])
csv = "src/main/java/org/apache/commons/csv"
files = {
    "py": ("src/itsdangerous/*.py", "tests/test_itsdangerous/test_serializer.py", "pyproject.toml", "LICENSE.txt"),
    "java": (csv + "/*.java", "src/test/java/org/apache/commons/csv/LexerTest.java",
             "src/test/java/org/apache/commons/csv/CSVParserTest.java", "pom.xml", "LICENSE.txt", "NOTICE.txt"),
    "rs": ("src/bits.rs", "src/cast.rs", "src/types.rs", "src/optimize.rs", "Cargo.*", "LICENSE*"),
}
for lang in ("ts", "js"):
    modules = ["v4", "rng", "rng-browser", "stringify", "validate", "regex"]
    extra = ["native", "types"] if lang == "ts" else []
    test = "src/test/v4.test.ts" if lang == "ts" else "test/unit/v4.test.js"
    files[lang] = [f"src/{name}.{lang}" for name in modules + extra] + [
        test, "package*.json", "LICENSE.md"] + (["tsconfig*.json"] if extra else [])

for lang, patterns in files.items():
    source = Path("corpus" if lang == "rs" else "full", lang)
    root = Path("cases", lang)
    for pattern in patterns:
        paths = sorted(source.glob(pattern))
        assert paths, pattern
        for path in paths:
            dest = root / path.relative_to(source)
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(path, dest)
    if lang in ("ts", "js"):
        shutil.copyfile(kit / "callbacks.ts", root / "src" / ("callbacks." + lang))
    probe = {"rs": "observe.rs", "py": "observe.py", "java": "Observe.java"}.get(lang, "observe.mjs")
    shutil.copyfile(kit / probe, root / ("src" if lang in ("rs", "py") else ".") / probe)


def change(path, old, new):
    data = path.read_text()
    assert data.count(old) == 1, (path, old)
    path.write_text(data.replace(old, new))


for lang, file in [
    ("py", "src/itsdangerous/serializer.py"), ("ts", "src/v4.ts"), ("js", "src/v4.js"),
    ("java", csv + "/ExtendedBufferedReader.java"), ("rs", "src/bits.rs")
]:
    for arm in ["base", "equivalent", "fault", "restored"] + (["line"] if lang == "java" else []):
        root = Path("arms", lang, arm)
        shutil.copytree(Path("cases", lang), root)
        target = root / file
        if arm == "equivalent":
            target.write_text(target.read_text() + "\n")
        if arm in {"fault", "line"}:
            if lang == "py":
                change(target, "self.loads(f.read(), salt)", "self.loads(f.getvalue(), salt)")
            if lang in ("ts", "js"):
                for i in [6, 8]:
                    line = next(s for s in target.read_text().splitlines() if s.startswith(f"  rnds[{i}] ="))
                    change(target, line, "")
            if lang == "java":
                if arm == "fault":
                    change(target, "position++;", "if (current != EOF) position++;")
                else:
                    change(target, "eolCounter++;\n        }\n        lastChar", "if (current != EOF) eolCounter++;\n        }\n        lastChar")
            if lang == "rs":
                call = "self.push_mode_indicator(ExtendedMode::Data(mode))?;"
                change(target, call, "if raw_data_len < (1 << length_bits) { " + call + " }")
        traced = Path("trace", lang, arm)
        shutil.copytree(root, traced)
        target = traced / file
        if lang in ("ts", "js"):
            for i in [6, 8]:
                if arm != "fault":
                    line = next(s for s in target.read_text().splitlines() if s.startswith(f"  rnds[{i}] ="))
                    change(target, line, line + f'\n  console.error("write {i}", rnds[{i}]);')
            change(target, "if (buf) {", 'console.error("buffer");\n  if (buf) {')
        if lang == "java":
            change(target, "return lastChar;\n    }\n\n    @Override\n    public int read(final char",
                   'System.err.println("read " + current + " " + position + " " + eolCounter);\n'
                   "        return lastChar;\n    }\n\n    @Override\n    public int read(final char")
            lexer = traced / csv / "Lexer.java"
            change(lexer, 'throw new IOException("(startline ', 'System.err.println("strict EOF"); throw new IOException("(startline ')
        if lang == "rs":
            change(target, "self.push_number_checked(length_bits, raw_data_len)?;",
                   'eprintln!("length check {} {}", self.len(), length_bits); self.push_number_checked(length_bits, raw_data_len)?;')
            types = traced / "src/types.rs"
            decl = "pub fn length_bits_count(self, version: Version) -> usize {"
            change(types, decl, decl + ' eprintln!("Mode::length_bits_count");')
