"""Audit downloaded native-host receipts against the sealed Linux comparison."""
import hashlib
import json
from pathlib import Path
import re
import sys
import tarfile
import zipfile


def decoded_rows(lines):
    return [json.loads(line) for line in lines]


def document(host, name):
    return json.loads((host / name).read_bytes())


def inspect(host, linux, revision):
    platform = document(host, "host.json")
    assert platform["revision"] == revision
    assert platform["machine"].lower() in ("amd64", "x86_64")
    assert platform["solver"].startswith("Z3 version 4.8.12")
    with zipfile.ZipFile(host / "search.zip") as archive:
        rows = decoded_rows(archive.read("streams.jsonl").splitlines())
        assert len(rows) == 2640 and rows == linux
        witnesses = [r for r in rows if r["kind"] == "z3"]
        assert len(witnesses) == 80
        for row in witnesses:
            prefix = f"queries/{row['seed']}-{row['arm']}-{row['charge']}"
            assert row["charge"] in (33, 49)
            answer = archive.read(prefix + ".out").decode()
            assert answer.splitlines()[0] == "sat"
            assert b"(check-sat)" in archive.read(prefix + ".smt2")
            assignment = dict(re.findall(r"\((v\d+) (\d+)\)", answer))
            cells = [int(assignment[f"v{i}"]) for i in range(6)]
            word = [[v-1 for v in side if v] for side in (cells[:3], cells[3:])]
            assert word == row["word"] and row["goal"] in row["cells"]
    digest = hashlib.sha256(json.dumps(rows, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
    search = document(host, "search-result.json")
    assert digest == search["linux_sha256"] == search["native_sha256"]
    scores = document(host, "search-score.json")
    assert scores["distinct_pairs"] == 1362 and scores["held_out_totals"] == {"control": 56, "line_set": 55}

    c = document(host, "c-result.json")
    assert c["bits"] == (32 if "windows" in host.name else 64)
    assert c["examples"]["adverse"] != 0 and c["examples"]["baseline"] == c["examples"]["candidate"] == 0
    data = int(c["witness"], 16).to_bytes(4, "little")
    assert int(c["ids"]["baseline"], 16) == int.from_bytes(data, "big")
    assert c["ids"]["candidate"] == c["ids"]["baseline"]
    assert c["ids"]["adverse"] != c["ids"]["candidate"]
    answer = (host / "byte-order.out").read_text().split()
    assert answer == ["unsat", "sat", "((x", f"#x{c['witness']}))"]
    for arm in ("baseline", "candidate", "adverse"):
        locations = decoded_rows((host/(arm+".locations")).read_bytes().splitlines())
        assert [x["begin"]["expansionLoc"]["line"] for x in locations] == [812,1197]

    stream = document(host, "stream-result.json")
    assert (stream["cases"], stream["clean_differences"], stream["adverse_differences"]) == (26584, 0, 13903)
    assert stream["output_sha256"] == "0db88b01a9ccbdead9c0883da4917ab7ac57a18537fffd525f2c3c872b94b0c6"
    verdict = document(host, "candidate-verdict.json")
    assert verdict["result"] == "accepted" and verdict["size"]["tokens"] == [1222,1109]
    assert len(verdict["checks"]) == 8 and all(check["result"] == "pass" for check in verdict["checks"])
    assert document(host, "plan.json")["incomplete"] is False
    assert document(host, "adverse-verdict.json")["result"] == "refused"
    tied = document(host, "candidate-evidence.json")
    assert tied["revision"] == verdict["revision"] and tied["criteria"][0]["passed"]
    assert document(host, "lifecycle-candidate-proof.json")["answer"] == "unsat"
    assert document(host, "lifecycle-adverse-proof.json")["differences"] == 13903
    assert "accepted" in (host/"record.log").read_text()
    assert "accepted" in (host/"guard.log").read_text()
    assert "refused" in (host/"stale-guard.log").read_text()
    return dict(host=host.name, abi_bits=c["bits"], dictionary_ids=c["ids"],
                held_out=scores["held_out_totals"], scope_tokens=verdict["size"]["tokens"])


if __name__ == "__main__":
    folder, revision = sys.argv[1:]
    reference = Path(__file__).resolve().parents[1] / "sg26/receipts.tar.xz"
    with tarfile.open(reference) as archive:
        linux = decoded_rows(archive.extractfile("results/streams.jsonl"))
    hosts = sorted(Path(folder).glob("research-*"))
    assert {host.name for host in hosts} == {"research-windows-2025-1", "research-macos-15-intel-1"}
    print(json.dumps([inspect(host,linux,revision) for host in hosts], indent=2))
