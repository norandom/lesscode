"""Measure a separate replay, preserving the original sealed stream."""
import runpy
import time

# The timing pass adds a timestamp beside each original row and preserves its bytes.
# Inject only the stream output sink and keep the generator file unchanged.
import builtins
import json

start = 0
with open("timing.jsonl", "w") as timing:
    def timed_print(message, *, file):
        global start
        row = json.loads(message)
        now = time.monotonic_ns()
        if row["charge"] == -1:
            start = now
        builtins.print(json.dumps([row["seed"], row["arm"], row["charge"], now-start]), file=timing)
        builtins.print(message, file=file)
    runpy.run_path("search.py", init_globals={"print": timed_print})
