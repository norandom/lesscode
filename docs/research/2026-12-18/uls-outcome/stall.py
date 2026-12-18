from pathlib import Path
import subprocess,json,time
w=Path('/trial/stall-control');w.mkdir()
(w/'StallControl.java').write_text('''public class StallControl {
 public static void main(String[] args) throws Exception {
  String expected="ok/";
  String observed="ok/";
  if(!observed.equals(expected)){System.out.println("CONFIRMED");return;}
  System.out.println("OUTCOME_MATCHED");System.out.flush();
  Thread.sleep(100000);
  System.out.println("STATE_MATCHED");
 }
}
''')
p=subprocess.run(['/trial/tools/openjdk/bin/javac',str(w/'StallControl.java')],capture_output=True,timeout=30)
assert p.returncode==0,p.stderr
start=time.monotonic();p=subprocess.run(['timeout','2','/trial/tools/openjdk/bin/java','-cp',str(w),'StallControl'],capture_output=True,timeout=5)
out=p.stdout.decode();assert p.returncode==124 and out=='OUTCOME_MATCHED\n' and not p.stderr
row=dict(returncode=p.returncode,output=out,seconds=round(time.monotonic()-start,3),confirmed_difference=False,state_complete=False)
Path('/trial/stall.json').write_text(json.dumps(row,indent=2)+'\n');print(row)
