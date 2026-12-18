from pathlib import Path
import os,subprocess,shutil,json,time
w=Path('/trial/probe')
source=w/'repo/org/apache/commons/collections4/queue/CircularFifoQueue.java'
original=source.read_bytes()
assert original.count(b'end >= maxElements')==1
assert original.count(b'            end = 0;')>=1
reference=(w/'repo/reference.txt').read_text().strip().split('|')[:-1]
assert reference==['ok/false','ok/false','java.lang.NullPointerException/true','ok/false']
report=[]
import hashlib
expected_hash={'branch':'5ac9f991be3c1ad18fb1b9cca420222c97208ac69fc17c2ae7fa8ccaa856e404',
               'reset':'5b10702c74655693aa8b020e129be2e5038158a8234c57fec89c56737b2e157c'}
for name,body in [
    ('original',original),
    ('branch',original.replace(b'end >= maxElements',b'end > maxElements',1)),
    ('reset',original.replace(b'if (end >= maxElements) {\r\n            end = 0;',b'if (end >= maxElements) {\r\n            ;',1)),
]:
    if os.environ.get('ONLY') and name!=os.environ['ONLY']:continue
    if name!='original':assert hashlib.sha256(body).hexdigest()==expected_hash[name]
    root=w/name
    shutil.copytree(w/'repo',root,ignore=shutil.ignore_patterns('.git','classes'))
    src=root/source.relative_to(w/'repo')
    src.write_bytes(body)
    test=root/'org/apache/commons/collections4/queue/OutcomeProbe.java'
    test.write_text('''package org.apache.commons.collections4.queue;
import java.util.*;
public class OutcomeProbe {
 public static void main(String[] args) {
  String[] expected={"ok/false","ok/false","java.lang.NullPointerException/true","ok/false"};
  for(int i=0;i<4;i++){
   Queue<String> q=new CircularFifoQueue<>(Arrays.asList("A","B","C"));
   String outcome="ok";
   try {
    q.add(i==2?null:i==3?"":"D");
    if(i==1)q.add("D");
   }catch(RuntimeException ex){outcome=ex.getClass().getName();}
   String want=expected[i].split("/")[0];
   if(!outcome.equals(want)){
    System.out.println("CONFIRMED "+i+" "+outcome+" expected "+want);
    return;
   }
   String state=String.valueOf(q.contains("A"));
   String observed=outcome+"/"+state;
   if(!observed.equals(expected[i])){System.out.println("STATE_DIFFERENCE "+i+" "+observed);return;}
   System.out.println("MATCH "+i+" "+observed);
  }
  Queue<String> prior=new CircularFifoQueue<>(Arrays.asList("A","B","C"));
  prior.add("D");
  String err="none";
  try{prior.add(null);}catch(RuntimeException ex){err=ex.getClass().getName();}
  String state=String.valueOf(prior.contains("A"));
  if(!err.equals("java.lang.NullPointerException") || !state.equals("false"))
   throw new AssertionError("prior write and expected error "+err+"/"+state);
  System.out.println("EXPECTED_WITH_PRIOR_WRITE "+err+"/"+state);
 }
}
''')
    classes=root/'classes';classes.mkdir()
    files=[str(p) for p in root.rglob('*.java')]
    t=time.monotonic()
    build=subprocess.run(['timeout','30','/trial/tools/openjdk/bin/javac','-J-XX:TieredStopAtLevel=1','-proc:none','-cp','/trial/tools/jars/*','-d',str(classes),*files],capture_output=True)
    assert build.returncode==0,(name,build.stderr.decode()[-1500:])
    command=['timeout','15','/trial/tools/openjdk/bin/java','-XX:TieredStopAtLevel=1','-cp',str(classes)+':/trial/tools/jars/*','org.apache.commons.collections4.queue.OutcomeProbe']
    result=subprocess.run(command,capture_output=True)
    row=dict(case=name,returncode=result.returncode,output=result.stdout.decode(),stderr=result.stderr.decode(),seconds=round(time.monotonic()-t,3))
    print(row,flush=True)
    report.append(row)
(w/'probe.json').write_text(json.dumps(report,indent=2)+'\n')
