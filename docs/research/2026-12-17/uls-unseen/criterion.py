from compare import *
import re
l,test=sys.argv[1:]
for cmd in commands(l,test):
    if cmd:
        p=subprocess.run(cmd,capture_output=True,check=True)
value,=re.findall(rb'STATE=([a-zA-Z0-9,]+)',p.stdout+p.stderr)
save(Path('observed.json'),dict(output=value.decode()+'\n',error='',exit=0))
