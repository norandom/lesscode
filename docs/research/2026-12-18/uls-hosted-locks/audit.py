"""Check the corrected hosted run and compare each R411 failure with its own exit."""
import hashlib
import importlib.util
import json
from pathlib import Path
import sys
import zipfile

if not __debug__:
    raise RuntimeError("Run with assertions enabled")

ROOT = Path(sys.argv[1])
PRIOR = Path(__file__).resolve().parent.parent / "uls-hosted-selection"
RUN = 50376662504
SHA = "fee0dd31fffb0dffd85de1075942096223571aad"
BRANCH = "verify/uls-r407-locks-20261218"
LINUX = "native-core-ubuntu-24.04-1"
PLATFORMS = ("macos-15", "macos-15-intel", "ubuntu-24.04-arm", "windows-2025")
DAGGER = "Native core Linux via Dagger"


def load_checks():
    # Keep the original script and the failed experiment's constants intact on disk.
    path = PRIOR / "audit.py"
    assert hashlib.sha256(path.read_bytes()).hexdigest() == (
        "54a7042484e460aff57ab8677a35d9096c926f6652d89cc5c593cfaf101d85d9"
    )
    spec = importlib.util.spec_from_file_location("r411", path)
    checks = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(checks)
    checks.RUN, checks.SHA = RUN, SHA
    return checks


def check_run(run):
    assert run["headBranch"] == BRANCH and run["headSha"] == SHA
    assert run["url"] == f"https://github.com/norandom/lesscode/actions/runs/{RUN}"
    assert run["status"] == "completed" and run["event"] == "workflow_dispatch" and run["attempt"] == 1
    jobs = {j["name"]: j for j in run["jobs"]}
    assert len(run["jobs"]) == 6
    assert set(jobs) == {"Step guard", DAGGER} | {"Native core " + p for p in PLATFORMS}
    required = {
        "Step guard": "Guard the pushed branch",
        DAGGER: "Enforce Dagger check result",
        "Native core windows-2025": "Check Windows installation without Python",
    }
    for job, step in required.items():
        assert any(s["name"] == step and s["conclusion"] == "success" for s in jobs[job]["steps"]), step
    return run["conclusion"] == "success" and all(j["conclusion"] == "success" for j in jobs.values())


def downstream():
    prior = json.loads((PRIOR / "audit.json").read_text())
    failed = next(item["nonzero_exits"] for item in prior if item["name"] == LINUX)
    assert failed.pop("overall.exit-code") == 1 and len(failed) == 7
    result = {}
    with zipfile.ZipFile(ROOT / (LINUX + ".zip")) as z:
        for path, code in failed.items():
            name = path.removesuffix(".exit-code")
            log = z.read(name + ".log")
            result[name] = dict(previous=code, current=int(z.read(path)), log_bytes=len(log),
                                log_sha256=hashlib.sha256(log).hexdigest())
    return result


if __name__ == "__main__":
    checks = load_checks()
    artifacts = json.loads((ROOT / "artifacts.json").read_text())["artifacts"]
    assert len(artifacts) == 5 and sum(a["size_in_bytes"] for a in artifacts) <= 2**31
    assert {a["name"] for a in artifacts} == {LINUX} | {f"native-core-{p}-1" for p in PLATFORMS}
    reports = [checks.audit(item) for item in sorted(artifacts, key=lambda a: a["name"])]
    changes = downstream()
    jobs_passed = check_run(json.loads((ROOT / "run.json").read_text()))
    print(json.dumps(dict(jobs_passed=jobs_passed, archives=reports, downstream=changes),
                     sort_keys=True, indent=2))
    sys.exit(int(not jobs_passed or any(r["nonzero_exits"] for r in reports)
                 or any(c["current"] for c in changes.values())))
