"""Exercise the extra guard on compiled source and challenge the supported shape."""
from itertools import product
import json
from pathlib import Path
import subprocess as sp

assert __debug__
trial = Path("/trial")
artifacts = trial / "out/extra"
artifacts.mkdir()
source = artifacts / "repair.rs"
original = (trial / "reference.rs").read_text()


def variant(name, old, new, reason):
    assert original.count(old) == 1
    text = original.replace(old, new)
    source.write_text(text)
    result = sp.run([trial / "bind", "predict", source], capture_output=True, timeout=30)
    if reason:
        assert result.returncode == 1 and not result.stdout
        assert result.stderr.decode() == f'Error: "{reason}"\n', result.stderr
        print(name, "refused", reason)
        return
    assert result.returncode == 0, result.stderr
    (artifacts / "predicted.json").write_bytes(result.stdout)
    return json.loads(result.stdout)


def compare(expected):
    crate = trial / "extra"
    crate.mkdir()
    with sp.Popen(["git", "-C", trial / "reply", "archive", "main", "Cargo.toml", "Cargo.lock", "src"],
                  stdout=sp.PIPE) as archive:
        sp.run(["tar", "xf", "-", "-C", crate], stdin=archive.stdout, check=True, timeout=30)
        assert archive.wait(timeout=30) == 0
    (crate / "src/repair.rs").write_bytes(source.read_bytes())
    target = trial / "criterion-build/step"
    sp.run(["cargo", "build", "--locked", "--offline", "--target-dir", target],
           cwd=crate, check=True, timeout=180)
    words = [w for n in range(1, 4) for w in product(range(7), repeat=n)]
    data = "".join(json.dumps(w) + "\n" for w in words).encode()
    records = sp.check_output([target / "debug/lesscode-model"], input=data, timeout=15)
    (artifacts / "observed.jsonl").write_bytes(records)
    actual = list(map(json.loads, records.splitlines()))
    assert expected == actual and len(actual) == 399
    print("extra comparison matched 399 histories")


variant("helper", "Write the corrected answer.", "Try again.", "fixed effects")
variant("effect", "attempts.push(Attempt", 'eprintln!("extra"); attempts.push(Attempt', "fixed effects")
variant("reason", "attempts[attempts.len() - 1]", "attempts[0]", "reason read or extra effect")
variant("blank", "!reply.text.trim().is_empty()", "true", "nonblank test")
compare(variant("cutoff", "if reply.stop == Stop::Complete", "if reply.stop == Stop::CutOff", None))
