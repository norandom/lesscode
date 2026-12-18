"""Archived R385 witness to an explicitly incomplete R365-shaped candidate."""
import copy
import gzip
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
R385 = HERE.parent / "uls-python-attempt-reader"
R365 = HERE.parent / "uls-compact-receipt/evidence/repair.evidence.json"


def sha(data):
    return hashlib.sha256(data).hexdigest()


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def read(name):
    return json.loads((R385 / name).read_text())


def derive(record, manifest, native, worker, log_bytes):
    require(manifest["schema"] == "uls-run-v1", "manifest schema")
    require(manifest["native_exit"] == manifest["test_exit"] == 0, "process exit")
    require(record["schema"] == "uls-shared-v2" and record["status"] == "partial", "record status")
    require(record["attempt_id"] == manifest["attempt_id"] == worker["attempt_id"], "attempt ID")
    require(record["snapshot"] == native["snapshot"], "native snapshot")
    require(record["source"]["sha256"] == worker["source_sha256"] == native["inventory"]["files"][record["source"]["path"]]["sha256"], "source digest")
    require(record["test"]["sha256"] == worker["test_sha256"] == native["inventory"]["files"][record["test"]["path"]]["sha256"], "test digest")
    require(record["executed_calls"] == worker["calls"] and len(worker["calls"]) == 5, "executed frames")
    require(record["static_proposals"] == native["leads"]["receiver_tests"] and len(record["static_proposals"]) == 5, "static proposals")
    require(native["complete"] is False, "native completeness")
    require(all(call["code_file"] == worker["source"] and
                call["code_first_line"] == native["seed"]["line"] for call in worker["calls"]), "executed target")
    require(record["open"] == ["native-incomplete", "observer-scope-incomplete"], "open obligations")
    require(record["native_sha256"] == manifest["artifact_sha256"]["native.json"] == sha((R385 / "native.json").read_bytes()), "native artifact")
    require(record["worker_sha256"] == manifest["artifact_sha256"]["worker.json"] == sha((R385 / "worker.json").read_bytes()), "worker artifact")
    require(record["test_log_sha256"] == manifest["artifact_sha256"]["install-test.log"] == sha(log_bytes), "test log artifact")
    require(record["source_mount"] == worker["root"] == manifest["worker_root"], "worker root")
    require(record["worker_pid"] == worker["worker_pid"], "worker process")
    require(record["container_image_id"] == manifest["container_image_id"], "container image")
    require(record["test_result"] == "passed", "test result")
    require(b"1 passed" in log_bytes, "test log result")
    # This is an input candidate, not an ordinary invocation observation.
    return {
        "schema": "uls-shared-v2", "language": "python", "run": record["attempt_id"],
        "status": "partial",
        "open": [{"side": "base", "kind": x} for x in record["open"]] +
                [{"side": "base", "kind": "ordered-effects-missing"},
                 {"side": "base", "kind": "loaded-artifacts-missing"},
                 {"side": "step", "kind": "checked-side-missing"},
                 {"side": "step", "kind": "protected-repair-missing"}],
        "sides": {
            "base": {"source": {record["source"]["path"]: record["source"]["sha256"],
                                record["test"]["path"]: record["test"]["sha256"]},
                     "test": None, "calls": None, "references": []},
            "step": None,
        },
        "input_witness": {"schema": "uls-run-v1", "attempt_id": record["attempt_id"],
                          "snapshot": record["snapshot"],
                          "native_sha256": record["native_sha256"],
                          "worker_sha256": record["worker_sha256"]},
    }


def main():
    record, manifest, native, worker = (read(n) for n in
                                       ("record.json", "manifest.json", "native.json", "worker.json"))
    log_bytes = gzip.decompress((R385 / "install-test.log.gz").read_bytes())
    candidate = derive(record, manifest, native, worker, log_bytes)
    old = json.loads(R365.read_text())["criteria"][0]["observation"]["shared"]
    require(set(candidate).issuperset(set(old)), "compact top-level shape")
    require(set(candidate["sides"]) == set(old["sides"]), "compact side names")
    require(candidate["status"] == "partial" and candidate["open"], "partial withheld")
    outcomes = {}
    for kind in ("changed-attempt", "changed-source", "missing-frame", "false-complete"):
        bad = copy.deepcopy(record)
        if kind == "changed-attempt":
            bad["attempt_id"] = "0" * 32
        elif kind == "changed-source":
            bad["source"]["sha256"] = "0" * 64
        elif kind == "missing-frame":
            bad["executed_calls"].pop()
        else:
            bad["status"] = "complete"
        try:
            derive(bad, manifest, native, worker, log_bytes)
        except ValueError as exc:
            outcomes[kind] = "refused: " + str(exc)
        else:
            raise AssertionError("accepted " + kind)
    (HERE / "candidate.json").write_text(json.dumps(candidate, indent=2) + "\n")
    (HERE / "decisions.json").write_text(json.dumps(outcomes, indent=2) + "\n")
    print(json.dumps({"status": candidate["status"], "open": len(candidate["open"]),
                      "controls_refused": len(outcomes)}))


if __name__ == "__main__":
    main()
