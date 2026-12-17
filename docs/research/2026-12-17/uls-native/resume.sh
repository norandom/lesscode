set -eu
cd "$W"
sed -i 's/event\.raw/events.raw/g' kit/compiled.py
{
 echo 'from other import *'
 echo 'for lang in ["java","rs"]:'
 echo '    key="base"; dst=logs/lang/key; w=root/"work"/lang/key'
 echo '    test=read(root/"slices/frozen"/lang/"spec.json")["regression"]'
 echo '    built=read(dst/"built")'
 echo '    token=json.loads((logs/(lang+".jsonl")).read_text().splitlines()[-1])[7]["ATTEMPT"]'
 sed -n '/^        compiled.collect/,/^    save(dst\/.*ordered/p' kit/other.py | sed 's/^    //;s/^save(dst/    save(dst/'
 echo '    for key in ["fault","unseen"]: exercise(lang,key)'
} > kit/resume.py
