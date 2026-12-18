from pathlib import Path
import json
import re
import shutil

base = Path('/trial')
source = base / 'source'
test = base / 'test'
root = 'org/apache/commons/collections4/'
all_files = {('source', p.relative_to(source).as_posix()): p for p in source.rglob('*.java')}
all_files.update({('test', p.relative_to(test).as_posix()): p for p in test.rglob('*.java')})
selected = {key for key in all_files if key[1].startswith(root + 'queue/')}
target = 'CircularFifoQueue'
for key, path in all_files.items():
    if target in path.read_text(errors='replace'):
        selected.add(key)

reason = {key: 'queue package or target mention' for key in selected}
changed = True
while changed:
    changed = False
    for key in list(selected):
        raw = all_files[key].read_text(errors='replace')
        package = re.search(r'^package\s+([\w.]+);', raw, re.M)
        package_path = package.group(1).replace('.', '/') if package else ''
        names = {m.group(1).replace('.', '/') + '.java' for m in re.finditer(r'^import\s+(?:static\s+)?([\w.]+);', raw, re.M)}
        for word in re.findall(r'\b(?:extends|implements)\s+([A-Z]\w+)', raw):
            names.add(package_path + '/' + word + '.java')
        for name in names:
            for kind in ('source', 'test'):
                candidate = (kind, name)
                if candidate in all_files and candidate not in selected:
                    selected.add(candidate)
                    reason[candidate] = 'import or parent of ' + key[1]
                    changed = True

out = base / 'component'
for key in sorted(selected):
    dest = out / key[1]
    dest.parent.mkdir(parents=True, exist_ok=True)
    if not dest.exists():
        shutil.copyfile(all_files[key], dest)
report = {
    'all_java': len(all_files),
    'selected_entries': len(selected),
    'selected_paths': len(list(out.rglob('*.java'))),
    'excluded_entries': len(all_files) - len(selected),
    'selected': [{'kind': k[0], 'path': k[1], 'reason': reason[k]} for k in sorted(selected)],
    'omitted_target_mentions': [list(k) for k, p in all_files.items() if target in p.read_text(errors='replace') and k not in selected],
}
(base / 'selection.json').write_text(json.dumps(report, indent=2) + '\n')
print(report['all_java'], report['selected_entries'], report['selected_paths'], report['excluded_entries'])
assert report['selected_paths'] <= 256
assert not report['omitted_target_mentions']
