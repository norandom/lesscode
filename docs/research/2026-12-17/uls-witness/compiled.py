from pathlib import Path
import json, hashlib
from filters import script

java = r'''package org.apache.commons.csv;
import java.nio.file.*;
class Witness {
    static void event(String msg) {
        try {
            long pid = ProcessHandle.current().pid();
            Files.writeString(Path.of(System.getenv("TRACE")+".raw"+pid),
                System.getenv("ATTEMPT")+" "+pid+" "+Thread.currentThread().getId()+" "+msg+"\n",
                StandardOpenOption.CREATE, StandardOpenOption.APPEND);
        } catch(Exception e) { throw new RuntimeException(e); }
    }
    static void identify(Class<?> cls) throws Exception {
        var name = cls.getName().replace('.', '/')+".class";
        try (var in = cls.getResourceAsStream("/"+name)) {
            var bytes = in.readAllBytes();
            var sha = java.security.MessageDigest.getInstance("SHA-256").digest(bytes);
            event("load classes/"+name+" "+java.util.HexFormat.of().formatHex(sha));
        }
    }
}
'''
rust = r'''
pub fn witness(message: String) {
    use std::io::Write;
    let pid = std::process::id();
    let dest = format!("{}.raw{}",std::env::var("TRACE").unwrap(),pid);
    let mut f = std::fs::OpenOptions::new().create(true).append(true).open(dest).unwrap();
    writeln!(f,"{} {} {} {}",std::env::var("ATTEMPT").unwrap(),pid,
        std::thread::current().name().unwrap(),message).unwrap();
}
'''


def patch(lang,work,test):
    def edit(file,anchor,insert,before=False):
        path = work/file
        src = path.read_text()
        assert src.count(anchor)==1,anchor
        path.write_text(src.replace(anchor,insert+anchor if before else anchor+insert))
    if lang=='java':
        folder = Path('src/main/java/org/apache/commons/csv')
        (work/folder/'Witness.java').write_text(java)
        reader = folder/'ExtendedBufferedReader.java'
        edit(test,'void strictEofAdvancesPosition() throws Exception {',
             'Witness.identify(PositionTest.class); Witness.identify(ExtendedBufferedReader.class);'
             'Witness.identify(Lexer.class); Witness.event("test strictEofAdvancesPosition");')
        edit(reader,'position++;','Witness.event("single "+current+" "+position);')
        edit(reader,'final int len = super.read(buf, offset, length);',
                                                       'Witness.event("array");',True)
        edit(test,'assertTrue(ex.getMessage().contains("EOF reached"));',
             'Witness.event("error "+ex.getClass().getSimpleName()+" "+lexer.getCharacterPosition());')
    else:
        with (work/'src/lib.rs').open('a') as f:
            f.write(rust)
        edit(test,'fn overflow_keeps_indicator() {',
             'qrcode::witness(format!("exe {}",std::env::current_exe().unwrap().display()));'
             'qrcode::witness("test overflow_keeps_indicator".into());')
        edit('src/bits.rs','self.push_header(Mode::Alphanumeric, data.len())?;',
             'crate::witness(format!("alphanumeric {} {}",data.len(),self.len()));',True)
        edit('src/types.rs','pub fn length_bits_count(self, version: Version) -> usize {',
             'crate::witness("mode length_bits_count".into());')
        edit('src/bits.rs','if n > 16 || number >= (1 << n) {',
             'crate::witness(format!("overflow {} {} {}",n,number,self.len()));')
        edit(test,'Err(QrError::DataTooLong));',
             'qrcode::witness(format!("error DataTooLong {}",bits.len()));')


def build(lang,shell):
    cmd = script(lang,'build')
    if lang=='rs':
        cmd = cmd.replace('--lib --test smoke','--test indicator --no-run')
    assert not shell('build',cmd)


def collect(lang,work,dst,token):
    raw, = dst.glob('event.raw*')
    events = []
    for line in raw.read_text().splitlines():
        ident,pid,thread,what,*args = line.split()
        assert ident==token and raw.name=='event.raw'+pid
        if what=='exe':
            exe = Path(args[0])
            what,args = 'load',[str(exe.relative_to(work)),hashlib.sha256(exe.read_bytes()).hexdigest()]
        events.append([ident,int(pid),thread,what,*args])
    (dst/('event.'+pid)).write_text(''.join(json.dumps(e)+'\n' for e in events))
    raw.rename(dst/'raw')


def oracle(lang,test,fault,loads):
    if lang=='rs':
        n = '0' if fault else '1'
        return [['test','overflow_keeps_indicator'],['alphanumeric','8','0'],['mode','length_bits_count'],
                ['overflow','3','8',n],['error','DataTooLong',n]]
    folder = 'classes/org/apache/commons/csv/'
    if not all(folder+p+'.class' in loads for p in ['Lexer','ExtendedBufferedReader']):
        return None
    n = '4' if fault else '5'
    return [['test','strictEofAdvancesPosition'],['single','97','1'],['single','44','2'],
            ['single','34','3'],['single','98','4'],['single','-1',n],['error','IOException',n]]
