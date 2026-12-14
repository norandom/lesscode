from pathlib import Path
import re
for arm, argtype in (("candidate","unsigned int"),("adverse","unsigned short")):
    p=Path(arm)/"zutil.h"
    old=p.read_text()
    changed,count=re.subn(r"^#define ZSWAP32\(q\)[^\n]*\\\n[^\n]*",
                          f"#define ZSWAP32(q) ((unsigned long)__builtin_bswap32(({argtype})(q)))",
                          old,flags=re.M)
    assert count==1
    p.write_text(changed)
