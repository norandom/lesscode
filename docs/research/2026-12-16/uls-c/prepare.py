"""Materialize five isolated project slices before any suite or Lesscode run."""
import json
from pathlib import Path
import shutil

kit = Path("/kit")
java = "java/org/apache/commons/csv/"
targets = {
    "py": ("python", "src/itsdangerous/serializer.py", "load", "tests/", "test_cursor.py", "regression.py"),
    "ts": ("typescript", "src/v4.ts", "v4", "src/test/", "failure.test.ts", "regression.ts"),
    "js": ("javascript", "src/v4.js", "v4", "test/", "unit/failure.test.js", "regression.js"),
    "java": ("java", "src/main/" + java + "ExtendedBufferedReader.java", "read",
             "src/test/", java + "PositionTest.java", "PositionTest.java"),
    "rs": ("rust", "src/bits.rs", "push_header", "tests/", "indicator.rs", "regression.rs"),
}
for lang, (name, site, function, tests, regression, fixture) in targets.items():
    root = Path("frozen", lang)
    base = root / "base"
    shutil.copytree(Path("cases", lang), base)
    if lang == "py":
        (base / "src/observe.py").unlink()
    if lang in ("ts", "js"):
        (base / "observe.mjs").unlink()
    if lang == "js":
        for folder in ["src", "test"]:
            (base / folder / "package.json").write_text('{"type":"module"}\n')
        (base / "test/globals.mjs").write_text(
            "import { test, describe } from 'node:test';\nObject.assign(globalThis, { test, describe });\n")
    if lang == "java":
        (base / "Observe.java").unlink()
        folder = tests + java
        (base / folder / "CSVParserTest.java").unlink()
        shutil.copyfile(Path("full/java", folder, "TokenMatchers.java"), base / folder / "TokenMatchers.java")
    if lang == "rs":
        (base / "src/observe.rs").unlink()
        (base / "src/lib.rs").write_text("pub mod bits;\nmod cast;\npub mod optimize;\npub mod types;\n")
        (base / "Cargo.toml").write_text('[package]\nname="qrcode"\nversion="0.14.1"\nedition="2021"\n'
                                        '[features]\nbench=[]\n')
        (base / "Cargo.lock").write_text('version = 4\n\n[[package]]\nname = "qrcode"\nversion = "0.14.1"\n')
        (base / tests).mkdir()
        (base / tests / "smoke.rs").write_text(
            '#[test]\nfn empty() {\n    assert!(qrcode::bits::Bits::new(qrcode::types::Version::Micro(2)).is_empty());\n}\n')
    files = sorted(str(f.relative_to(base)) for f in (base / "src").rglob("*." + lang)
                   if not str(f.relative_to(base)).startswith(tests))
    assert site in files
    original = (base / site).read_text()
    if lang == "py":
        old, new = "self.loads(f.read(), salt)", "self.loads(f.getvalue(), salt)"
    elif lang in {"js", "ts"}:
        old = next(line for line in original.splitlines() if "const rnds =" in line)
        new = "  const rnds = (" + old.split(" = ")[1][:-1] + ").slice();"
    elif lang == "java":
        old, new = "position++;", "if (current != EOF) position++;"
    else:
        old = "self.push_mode_indicator(ExtendedMode::Data(mode))?;"
        new = "if raw_data_len < (1 << length_bits) { " + old + " }"
    assert original.count(old) == 1
    (root / "fault").write_text(original.replace(old, new))
    (root / "equivalent").write_text(original + "\n")
    shutil.copyfile(kit / fixture, root / "regression")
    command = ["/bin/sh", "/kit/runner.sh", lang]
    options = dict(workers=2, timeout_floor_s=15, timeout_ceiling_s=45,
                   exclusions=["target", "classes", "dist", "__pycache__", ".pytest_cache"])
    if lang == "py":
        options["invalid_exit_codes"] = [2, 3, 4, 5]
    if lang == "rs":
        options["invalid_output_patterns"] = ["error[E", "could not compile"]
    if lang in {"js", "ts"}:
        options["invalid_output_patterns"] = ["SyntaxError:"]
    config = dict(language=name, source_root="", files=files, test_paths=[tests],
                  functions={f: [function] if f == site else [] for f in files},
                  test=command + ["tests"], build=command + ["build"] if lang in {"ts", "java"} else None,
                  **options)
    (root / "spec.json").write_text(json.dumps(dict(config=config, options=options, site=site,
        regression=tests + regression, function=function), indent=2) + "\n")
