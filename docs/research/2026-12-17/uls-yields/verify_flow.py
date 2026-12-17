import copy
import json
from pathlib import Path

prior = Path("prior/records")


def compare_tests(key, reports):
    command, = [v for v in map(json.loads, (prior / "commands").read_text().splitlines()) if v[0] == key]
    old = prior / (command[3]["ATTEMPT"] + ".pytest")
    assert sorted(reports) == sorted(map(json.loads, old.read_text().splitlines()))


def producer(row, trial):
    source = Path("records", trial + "." + row["worker"] + ".yields")
    packet, = [r for r in map(json.loads, source.read_text().splitlines()) if r["node"] == row["node"]]
    assert len(packet["operations"]) == len(row["loads"])
    if row["test"] == "test_file":
        packet["operations"] = packet["operations"][:1]
    return packet


def controls(packets, read):
    origin = packets["tests/test_itsdangerous/test_serializer.py::TestSerializer::test_fallback_signers[Serializer]"]
    expected = ["receiver sequence", "enclosing exit", "yield count", "yield site", "missing producer",
                "producer identity", "yield settings", "yield site", "operation outcome", "configuration bounds"]
    altered = []
    for case in range(len(expected)):
        packet = copy.deepcopy(origin)
        row = packet["worker"]["loads"][-1]
        op = packet["producer"]["operations"][-1]
        events = op["yields"]
        if case < 4:
            row["calls"].pop(0)
            if case >= 1:
                row["calls"][0]["instance"] = 0
            if case >= 2:
                del row["exception"]
            if case == 3:
                events.pop(0)
        elif case == 4:
            del packet["producer"]
        elif case == 5:
            packet["producer"]["attempt"] = "previous"
        elif case == 6:
            events[0]["digest"] = events[1]["digest"]
        elif case == 7:
            events.reverse()
        elif case == 8:
            op["returned"] = False
        else:
            op["keys"] = 2
        altered.append(packet)
    earlier = json.loads(Path("prior/omission.json").read_bytes())[1]
    assert altered[1]["worker"]["loads"][-1] == earlier["observation"]
    results = read("loss", altered)
    for result, gap in zip(results, expected, strict=True):
        assert result.get("gap") == gap and result["test"] == "passed", result
        assert "unused" not in result and "decision" not in result
    assert [r["enclosing_gap"] for r in results] == ["enclosing exit"] * 2 + [None] * 8
    print("loss controls", expected)


def compare_rows(key, rows, packets):
    previous = json.loads((prior / (key + "-dispatch.out")).read_bytes())
    for row, base, packet in zip(rows, previous, packets.values(), strict=True):
        assert row == dict(base, enclosing_gap=None), row
        events = packet["producer"]["operations"][-1]["yields"]
        expected = [297, 309] if "test_fallback_signers" in row["node"] or "[alternate]" in row["node"] else [297]
        assert [e["line"] for e in events] == expected
