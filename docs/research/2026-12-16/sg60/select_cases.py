"""Generate and freeze the two matched panels before running a suite."""
from datetime import datetime, timedelta, timezone
from hashlib import sha256
import json
from pathlib import Path
import re

RANGES = {"imf": (277, 314), "rfc": (316, 368), "asc": (370, 416)}
OUT = Path("out")
SOURCE = Path("base/src/date.rs")


def digest(data):
    return sha256(data).hexdigest()


def select():
    raw = SOURCE.read_bytes()
    assert digest(raw) == "87e7de1394f6b0d37128bfbf5943e256c886c35ed3f9078d15a08309c2206c69"
    lines = raw.splitlines(keepends=True)
    records = json.loads((OUT / "mutations.json").read_text())["mutants"]
    pools, selected = {}, {}
    for fmt, (lo, hi) in RANGES.items():
        native, literal = {}, {}
        prefix, suffix = b"".join(lines[:lo-1]), b"".join(lines[hi:])
        for m in records:
            site = m["site"]
            if lo <= site["start_line"] <= site["end_line"] <= hi:
                data = Path("native", m["file"]).read_bytes()
                assert digest(data) == m["sha256"]
                if data.startswith(prefix) and data.endswith(suffix):
                    native[m["sha256"]] = (site["start_line"], m["operator"], data)
        for i in range(lo-1, hi):
            match = re.search(rb"=> ([0-9]+),$", lines[i])
            if match:
                n = str(int(match[1]) + 1).encode()
                edit = lines[i][:match.start(1)] + n + lines[i][match.end(1):]
                data = b"".join(lines[:i] + [edit] + lines[i+1:])
                literal[digest(data)] = (i+1, "+1", data)
        for arm, pool in (("native", native), ("literal", literal)):
            assert len(pool) > 5
            pools[f"{fmt}-{arm}"] = sorted(pool)
        for rank in range(5):
            for arm, pool in (("native", native), ("literal", literal)):
                sha = sorted(pool)[rank]
                line, operator, data = pool[sha]
                name = f"{fmt}-{arm}-{rank+1}"
                selected[name] = dict(line=line, operator=operator, sha256=sha)
                (OUT / "edits" / name).write_bytes(data)
    assert len({m["sha256"] for m in selected.values()}) == 30
    return pools, selected


def inputs():
    formats = ("%a, %d %b %Y %H:%M:%S GMT", "%A, %d-%b-%y %H:%M:%S GMT",
               "%a %b %e %H:%M:%S %Y")
    start = datetime(2000, 1, 1, 12, 34, 56, tzinfo=timezone.utc)
    days = [start + timedelta(days=i) for i in range(366)]
    days.extend(start.replace(year=y) for y in (1970, 1999, 2069))
    cases = {}
    for day in days:
        for index, pattern in enumerate(formats):
            text = day.strftime(pattern)
            cases[text] = str(int(day.timestamp()))
            if day.year == 2000 and day.day == 1:
                weekday = day.strftime("%A" if index == 1 else "%a")
                wrong = (day + timedelta(days=1)).strftime("%A" if index == 1 else "%a")
                bad = [text[:-1], text.replace(weekday, wrong, 1),
                       text.replace(day.strftime("%b"), f"X{day.month:02}", 1),
                       text.replace(" 1 " if index == 2 else "01", " 0 " if index == 2 else "00", 1)]
                for clock in ("24:34:56", "12:60:56", "12:34:60", "12*34:56", "12:34*56",
                              "x2:34:56", "12:x4:56", "12:34:x6"):
                    bad.append(text.replace("12:34:56", clock))
                for value in bad:
                    assert value != text and value not in cases
                    cases[value] = "err"
    assert len(cases) == 1107 + 432
    return cases


if __name__ == "__main__":
    (OUT / "edits").mkdir()
    pools, selected = select()
    for name, data in (("pools", pools), ("selected", selected), ("inputs", inputs())):
        (OUT / (name + ".json")).write_text(json.dumps(data, indent=2) + "\n")
    print({name: len(pool) for name, pool in pools.items()})
