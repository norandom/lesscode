from common import *
import traceback
for l in sys.argv[1:]:
    try:
        raw=scan(l,'raw',root/'fresh'/l)
        w=arm(l,'scan')
        x=scan(l,'start',w)
        op,test=choose(l,x)
        src=w/op
        t=w/test
        orig=t.read_bytes()
        t.write_bytes(orig+b'\n')
        scan(l,'stale',w,x['snapshot'],3)
        t.write_bytes(orig)
        moved=w/('relocated'+t.suffix)
        t.rename(moved)
        assert scan(l,'moved',w)['leads']==[moved.name]
        moved.unlink()
        assert scan(l,'absent',w)['status']=='no direct test'
        t.write_bytes(orig)
        duplicate=w/('competitor'+src.suffix)
        shutil.copyfile(src,duplicate)
        y=scan(l,'compete',w)
        assert y['status']=='ambiguous' and len(y['declarations'])==2 and y['entry'] is None
        duplicate.unlink()
        assert scan(l,'restored',w,x['snapshot'])==x
        save(logs/l/'eligible',x['snapshot'])
    except Exception: traceback.print_exc()
