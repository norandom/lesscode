"""A criterion on the caller-visible result, run once on the selected tree."""
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys

files = sorted(Path("src").rglob("*.py")) + sorted(Path("tests").rglob("*.py"))
files.extend([Path("pyproject.toml"), Path("tests/reference.txt")])
hashes = {str(f): hashlib.sha256(f.read_bytes()).hexdigest() for f in files}
expected = Path("tests/reference.txt").read_bytes()
result = subprocess.run([sys.executable, "-B", "-P", "tests/read_stream.py", "challenge", "plain"],
                        env={"PYTHONPATH": str(Path("src").resolve())}, capture_output=True, timeout=5)
Path("cursor.json").write_text(json.dumps(dict(files=hashes, cwd=os.getcwd(), exit=result.returncode,
    output=result.stdout.decode(), error=result.stderr.decode()), indent=2))
if result.returncode or result.stderr:
    sys.exit(2)
sys.exit(int(result.stdout != expected))
