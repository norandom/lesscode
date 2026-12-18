from pathlib import Path
import hashlib
import json
import sys

source = Path(sys.argv[1])
tree = Path(sys.argv[2])
output = Path(sys.argv[3])
pending = []
product = []
tests = []
limits = []
for row in tree.read_text().splitlines():
    depth, kind, line, text = row.split('\t', 3)
    if depth != '1':
        continue
    line = int(line)
    if kind == 'attribute_item':
        pending.append((line, text))
    elif kind in {'function_item', 'struct_item', 'const_item'}:
        if kind == 'function_item' and any(a == '#[test]' for _, a in pending):
            tests.append({'line': line, 'declaration': text, 'attributes': pending})
            if any('cfg_attr(miri, ignore)' in a for _, a in pending):
                limits.append('miri-ignore')
        elif kind in {'function_item', 'struct_item'} and text.startswith('pub '):
            product.append({'line': line, 'declaration': text})
        pending = []
result = {
    'source_sha256': hashlib.sha256(source.read_bytes()).hexdigest(),
    'roles': sorted(['product'] * bool(product) + ['test'] * bool(tests)),
    'product': product,
    'tests': tests,
    'execution_limits': limits,
}
output.write_text(json.dumps(result, indent=2) + '\n')
print(result['roles'], len(product), len(tests), result['execution_limits'])
