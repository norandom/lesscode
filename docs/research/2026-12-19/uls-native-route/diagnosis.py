"""Offline diagnosis only. Do not retry a project or replace any recorded result."""
import re
from pathlib import Path
from urllib.parse import urlsplit,unquote

def class_origin(log,cls,directory):
    tokens=re.findall(r'\]\s+'+re.escape(cls)+r' source: (\S+)\s*$',log,re.M)
    if len(tokens)!=1:return False
    uri=urlsplit(tokens[0])
    return (uri.scheme=='file' and not uri.netloc and not uri.query and not uri.fragment
            and unquote(uri.path)==str(directory.absolute())+'/')

def mocha_status(raw,output):
    # Return the original status as well as the ordered runner exit.
    passes=re.findall(r'^\s*(\d+) passing\b',output,re.M)
    failures=re.findall(r'^\s*(\d+) failing\s*$',output,re.M)
    if len(passes)!=1 or len(failures)>1:raise ValueError('incomplete summary')
    n=int(failures[0]) if failures else 0
    if n+int(passes[0])==0 or raw!=min(255,n):raise ValueError('unmatched process exit')
    return raw,int(n!=0)

def test_class_origin():
    root=Path('/trial/java-smoke')
    line=(root/'classes').read_text()
    assert class_origin(line,'Check',root)
    assert 'Check source: '+root.as_uri()+'/' not in line
    assert class_origin(line.replace('file:/trial','file:///trial'),'Check',root)
    assert not class_origin(line,'Other',root)
    assert not class_origin(line+line,'Check',root)
    for wrong in ('file://example/trial','https://example/trial','file:/other','file:/trial/x'):
        assert not class_origin(line.replace('file:/trial',wrong),'Check',root)

def test_mocha():
    output=Path('/trial/evaluations/ts2/selected-test.out').read_text()
    # Probe exit 91 obscured the original process exit. Three is a prediction.
    assert mocha_status(3,output)==(3,1)
    assert mocha_status(0,'  2 passing (2ms)')==(0,0)
    for status,text in [(0,output),(1,output),(3,output+output),(1,''),(0,'0 passing')]:
        try:mocha_status(status,text)
        except ValueError:continue
        raise AssertionError('unmatched result accepted')
