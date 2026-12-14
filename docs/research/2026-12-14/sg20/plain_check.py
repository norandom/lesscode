"""Check whether swapping the queue/map backend changes a proposal or observation."""
import collections
import itertools
import json
from pathlib import Path
import sys

out=Path(sys.argv[1])
def records(path):
    for line in path.open():
        r=json.loads(line)
        if 'afl' in r['arm'] or 'hybrid' in r['arm']:
            del r['micros']
            yield r

def matched():
    counts=collections.Counter()
    for real, plain in itertools.zip_longest(records(out/'streams.jsonl'),records(out/'plain/streams.jsonl')):
        assert real==plain and real is not None
        counts[real['arm']]+=1
    assert len(counts)==4 and sum(counts.values())==6080
    return counts

print(json.dumps(matched(),sort_keys=True))
