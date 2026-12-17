"""External projection only. Unknown cursor values stay missing."""
import json
import sys


def project(lines):
    cases = []
    for line in lines:
        if line.startswith("start "):
            _, start, size = line.split()
            cases.append(dict(start=int(start), size=int(size), result=None, cursor=None))
        elif line.startswith("cursor "):
            cases[-1]["cursor"] = int(line.split()[1])
        else:
            cases[-1]["result"] = line
    return cases


if __name__ == "__main__":
    print(json.dumps(project(sys.stdin.read().splitlines())))
