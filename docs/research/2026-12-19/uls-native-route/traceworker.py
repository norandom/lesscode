import sys,json,hashlib,os
from pathlib import Path
def pin(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def hit(f,event,arg):
    if event=='call' and f.f_code.co_name=='relative_seek':
        c=f.f_back
        if c.f_code.co_name=='test_relative_seek':
            with open(os.environ['TRACEFILE'],'a') as out:
                print(json.dumps([c.f_lineno,pin(f.f_code.co_filename),pin(c.f_code.co_filename),os.getpid()]),file=out)
def pytest_runtest_call(item):
    sys.setprofile(hit)
def pytest_runtest_teardown(item):
    sys.setprofile(None)
