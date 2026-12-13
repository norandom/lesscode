"""Replay frozen CLI bytes in the original Linux container from the checkout root."""
import json
import subprocess
from pathlib import Path


def replay():
    frozen = json.loads(Path(__file__).with_name("fixtures.json").read_bytes())
    root = Path(frozen["cases"][0]["argv"][4]).parent
    inputs = frozen["inputs"]
    for name, source in inputs.items():
        path = root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        if not path.exists():
            path.write_bytes(source.encode())
        if path.read_bytes() != source.encode():
            raise ValueError(f"fixture changed: {path}")
    if {str(p.relative_to(root)) for p in root.rglob("*.py")} != set(inputs):
        raise ValueError("unexpected fixture files")

    for case in frozen["cases"]:
        result = subprocess.run(case["argv"], capture_output=True, check=False)
        for key, actual in (("status", result.returncode), ("stdout", result.stdout),
                            ("stderr", result.stderr)):
            expected = case[key] if key == "status" else case[key].encode()
            if actual != expected:
                raise ValueError(f"{case['label']} {key}: {actual!r} != {expected!r}")
        print(case["label"], "matched")


if __name__ == "__main__":
    replay()
