"""Hold comparison inputs constant across Python import and TypeScript erasure controls."""
from pathlib import Path
import shutil

for variant in ["original", "alias", "rebound"]:
    root = Path("variants", variant)
    shutil.copytree("cases/py", root)
    path = root / "src/itsdangerous/serializer.py"
    if variant != "original":
        src = path.read_text().replace("s = want_bytes(s)", "s = convert(s)")
        line = "from .encoding import want_bytes"
        alias = line + "\n" + line + " as convert"
        if variant == "rebound":
            alias += '\nconvert = lambda value: b"."'
        path.write_text(src.replace(line, alias))

for variant in ["implicit", "explicit"]:
    root = Path("variants", variant)
    shutil.copytree("cases/ts", root)
    path = root / "src/v4.ts"
    if variant == "explicit":
        path.write_text(path.read_text().replace("import { UUIDTypes", "import type { UUIDTypes"))
