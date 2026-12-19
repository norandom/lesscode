"""Verify the runner's counts, selected tests and actual class or script identities."""
import json,re
from urllib.parse import urlsplit,unquote

def origin(log,cls,directory):
    urls=re.findall(r'\]\s+'+re.escape(cls)+r' source: (\S+)\s*$',log,re.M)
    if len(urls)!=1:raise ValueError(('missing or duplicate class',cls))
    uri=urlsplit(urls[0])
    if (uri.scheme!='file' or uri.netloc or uri.query or uri.fragment
            or unquote(uri.path)!=str(directory.absolute())+'/'):
        raise ValueError(('different class location',urls))
    return urls[0]

def junit(code,report,expected,protected):
    started=re.findall(r'^START (.+)$',report,re.M)
    ended=re.findall(r'^END (.+)$',report,re.M)
    failures=re.findall(r'^FAIL (.+)$',report,re.M)
    totals=re.findall(r'^SUMMARY (\d+) (\d+) (\d+)$',report,re.M)
    want=expected+int(protected)
    if (len(started)!=want or started!=ended or len(set(started))!=want
        or 'testRemoveError1' not in started or ('testSentinel' in started)!=protected
        or set(failures)-set(started) or totals!=[(str(want),str(len(failures)),'0')]
        or code!=int(bool(failures))):
        raise ValueError(('inconsistent JUnit reports',code,started,failures,totals))
    return started,failures

def mocha(code,report,expected):
    data=json.loads(report)
    stats=data['stats']
    names=lambda key:sorted(t['fullTitle'] for t in data[key])
    n=stats['failures']
    if (stats['pending']!=0 or stats['tests']!=len(expected) or data['pending']
        or names('tests')!=sorted(expected) or sorted(names('passes')+names('failures'))!=sorted(expected)
        or stats['passes']!=len(data['passes']) or n!=len(data['failures'])
        or n<0 or code!=min(255,n)):
        raise ValueError(('inconsistent Mocha reports',code,stats,names('tests')))
    return int(n!=0),names('tests'),names('failures')

def loaded(rows,artifacts):
    if not rows or any(row[:2]!=artifacts or row[3]!='Queue.dequeue' for row in rows):
        raise ValueError('unverified script or caller')
