"""Verify downloaded artifacts for the isolated R407 dispatch without running their contents."""
import hashlib
import json
from pathlib import Path
import re
import sys
import zipfile

if not __debug__:
    raise RuntimeError("Run with assertions enabled")
SHA = "b7a897bc75fb4ff0823e0fdce41fc4fb8d24cb3d"
RUN = 50370288636
ROOT = Path(sys.argv[1])
TESTS = [
    "every_shipped_pack_has_a_compiled_grammar",
    "shipped_and_model_written_packs_are_admitted",
    "discovery_command_is_read_only_stable_and_rejects_stale_scans",
    "budgets_subcommand_enforces_frozen_ceilings_through_the_binary",
    "pre_push_passes_clean_codebase_budgets",
    "refactor_branch_push_behaves_like_normal_branch_push",
    "sg56_checks_registered_sources_against_both_sets_of_limits",
]


def sha(data):
    return hashlib.sha256(data).hexdigest()


def installed(z):
    sums = {}
    for line in z.read("sg56.sha256").decode().splitlines():
        digest, name = line.split("  ", 1)
        assert name.startswith("./") and name not in sums
        assert sha(z.read("sg56/" + name[2:])) == digest, name
        sums[name] = digest
    assert len(sums) == len([p for p in z.namelist() if p.startswith("sg56/") and not p.endswith("/")])
    refusals = z.read("sg56/refusals.log").decode().splitlines()
    counts = {op: sum(line.startswith(op + " ") for line in refusals) for op in ("record", "guard")}
    assert counts == {"record": 12, "guard": 8}
    both = set("missing altered substituted stale fault capture previous interrupted".split())
    extra = set("repair-receipt repair-query repeat-receipt repeat-query".split())
    for op, cases, reason in (("record", both | extra, "not recorded:"), ("guard", both, "refused:")):
        rows = [line for line in refusals if line.startswith(op + " ")]
        assert {line.split()[1] for line in rows if reason in line} == cases
    workflow = z.read("sg56/workflow.log").decode()
    guards = re.findall(r'^\s*guard (repair|repeat) ([0-9a-f]{40}) "([0-9a-f]{64})"$', workflow, re.M)
    assert [g[0] for g in guards] == ["repair", "repeat"]
    assert guards[0][1] != guards[1][1] and guards[0][2] != guards[1][2]
    for stage, count in (("install", 1), ("suites", 1), ("workflow", 2), ("publication", 2), ("compatibility", 4)):
        stage_log = z.read("sg56/" + stage + ".log").decode()
        assert re.search(rf"Summary .* {count} tests? run: {count} passed\b", stage_log)
    return dict(checksums=len(sums), refusals=counts, committed_guards=guards)


def audit(artifact):
    path = ROOT / (artifact["name"] + ".zip")
    assert artifact["workflow_run"]["id"] == RUN and artifact["workflow_run"]["head_sha"] == SHA
    assert path.stat().st_size == artifact["size_in_bytes"]
    with path.open("rb") as f:
        digest = hashlib.file_digest(f, "sha256").hexdigest()
    assert "sha256:" + digest == artifact["digest"]
    with zipfile.ZipFile(path) as z:
        assert len(set(z.namelist())) == len(z.namelist())
        assert z.read("source-revision.txt").decode().strip() == SHA
        exits = {p: int(z.read(p)) for p in z.namelist() if p.endswith(".exit-code")}
        assert {"overall.exit-code", "test.exit-code", "doctest.exit-code", "build.exit-code"} <= exits.keys()
        failures = {name: code for name, code in exits.items() if code}
        log = z.read("test.log").decode()
        for case in TESTS:
            assert any("PASS" in line and case in line for line in log.splitlines()), case
        summary = next(line.strip() for line in log.splitlines() if "tests run:" in line and "Summary" in line)
        report = dict(name=artifact["name"], id=artifact["id"], sha256=digest, size=path.stat().st_size,
                      summary=summary, exits=len(exits), nonzero_exits=failures)
        if "ubuntu-24.04-" in path.name and "arm" not in path.name:
            assert len(exits) == 26 and all(exits[f"sg56-{stage}.exit-code"] == 0
                                            for stage in ("budgets", "install", "project"))
            report["installed"] = installed(z)
        else:
            assert len(exits) == 14
            assert "Checks: success" in z.read("outcome.txt").decode()
        return report


if __name__ == "__main__":
    items = json.loads((ROOT / "artifacts.json").read_text())["artifacts"]
    platforms = ("ubuntu-24.04", "ubuntu-24.04-arm", "macos-15", "macos-15-intel", "windows-2025")
    assert len(items) == len(platforms)
    assert {item["name"] for item in items} == {f"native-core-{p}-1" for p in platforms}
    reports = [audit(item) for item in sorted(items, key=lambda a: a["name"])]
    print(json.dumps(reports, sort_keys=True, indent=2))
    sys.exit(int(any(report["nonzero_exits"] for report in reports)))
