from pathlib import Path
import json
import sys

rows = Path(sys.argv[1]).read_text().splitlines()
method = None
locals_by_method = {}
out = []
for row in rows:
    parts = row.split('\t')
    kind = parts[0]
    if kind == 'METHOD':
        method = parts[2]
        locals_by_method[method] = {}
    elif kind == 'LOCAL':
        _, line, typ, name, value = parts
        locals_by_method[method][name] = (typ, value)
    elif kind == 'CALL':
        _, line, receiver, name = parts
        decl = locals_by_method[method].get(receiver)
        if decl is None:
            status = 'unresolved'
        elif decl[0].startswith('CircularFifoQueue<') and decl[1].startswith('new CircularFifoQueue<'):
            status = 'direct_target_proposal'
        elif decl[0].startswith('List<'):
            status = 'other_list'
        else:
            status = 'unresolved_interface'
        out.append(dict(method=method, line=int(line), receiver=receiver, name=name,
                        local_type=decl[0] if decl else None, constructor=decl[1] if decl else None,
                        status=status))
Path(sys.argv[2]).write_text(json.dumps(out, indent=2) + '\n')
print({status: sum(x['status'] == status for x in out) for status in sorted({x['status'] for x in out})})
