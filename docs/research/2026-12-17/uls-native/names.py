import other,re
from common import *

def renamed(lang,key):
    dst,w,spec=copy(lang,'names')
    path=w/spec['site']
    s=path.read_text()
    if lang=='py':
        a=s.index('    def load(')
        b=s.index('    def loads_unsafe',a)
        s=s[:a]+re.sub(r'\bf\b','input_stream',s[a:b])+s[b:]
    if lang=='java':
        s=re.sub(r'\bcurrent\b','unit',s)
    if lang=='rs':
        a=s.index('pub fn push_alphanumeric_data')
        b=s.index('\n    }',a)
        s=s[:a]+re.sub(r'\bdata\b','payload',s[a:b])+s[b:]
    assert s!=path.read_text()
    path.write_text(s)
    return dst,w,spec

other.copy=renamed
for lang in ['py','java','rs']:
    try: other.exercise(lang,'base')
    except AssertionError as issue:
        print('STOP',lang,issue)
