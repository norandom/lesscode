"""Read only paired projections. Treat unknown or missing evidence as open."""
import json, sys


def trace(part):
    selected, test, hashes, workers, contract = part
    if len(workers)!=1 or not selected or not contract:
        raise ValueError('worker count or selection')
    pid,rows = workers[0]
    seen,events = {},[]
    for token,proc,worker,kind,*args in rows:
        if [token,proc,worker]!=[selected,pid,rows[0][2]] or not worker:
            raise ValueError('worker identity')
        if kind=='load':
            path,h,*transform = args
            if hashes.get(path)!=h or path in seen:
                raise ValueError('loaded '+path)
            seen[path]=bool(transform and transform[-1])
        else:
            events.append([kind,*args])
    if test not in seen or not events or events[0][0]!='test':
        raise ValueError('test '+test)
    return seen, events


def compare(first,second):
    try:
        if first[0]==second[0] or first[1]!=second[1] or first[-1]!=second[-1]:
            raise ValueError('attempt or contract')
        a,left = trace(first)
        b,right = trace(second)
        if a!=b or left[0]!=right[0]:
            raise ValueError('test or module set')
        shape = lambda xs:[(x[0],len(x)) for x in xs]
        if shape(left)!=shape(right):
            raise ValueError('incomplete or changed event structure')
        for index,(x,y) in enumerate(zip(left,right)):
            if json.dumps(x,sort_keys=True)!=json.dumps(y,sort_keys=True):
                return ['different',index,x,y]
        return ['same']
    except (ValueError,TypeError,IndexError) as error:
        return ['open',str(error)]


for line in sys.stdin:
    print(json.dumps(compare(*json.loads(line))))
