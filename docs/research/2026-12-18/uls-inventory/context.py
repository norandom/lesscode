from pathlib import Path
import json,tomllib,xml.etree.ElementTree as ET,os
w=Path(os.environ['W']);root=w/'sources';rows={}
py=tomllib.loads((root/'py/pyproject.toml').read_text());rows['py']=dict(build=py.get('build-system'),project=py.get('project',{}).get('name'),test_file='tests/test_more.py')
for l in ['js','ts']:
 d=json.loads((root/l/'package.json').read_bytes())
 rows[l]=dict(name=d['name'],version=d['version'],type=d.get('type','unspecified'),exports=d.get('exports'),main=d.get('main'),test_script=d.get('scripts',{}).get('test'))
rows['ts']['compiler']=json.loads((root/'ts/tsconfig.json').read_bytes())['compilerOptions']
r=tomllib.loads((root/'rs/Cargo.toml').read_text());rows['rs']=dict(name=r['package']['name'],version=r['package']['version'],features=sorted(r.get('features',{})),mixed_source_test=('#[cfg(test)]' in (root/'rs/src/char.rs').read_text()),test_file='tests/tests.rs')
for k in ['java-src','java-test']:
 p=root/k/'META-INF/maven/org.apache.commons/commons-collections4/pom.xml'
 tree=ET.fromstring(p.read_bytes());ns={'m':'http://maven.apache.org/POM/4.0.0'}
 artifact=tree.findtext('m:artifactId',namespaces=ns)
 rows[k]=dict(artifact=artifact,test_archive=k=='java-test',build_root_present=(root/k/'pom.xml').exists(),embedded_pom=True)
rows['java-test']['test_file']='org/apache/commons/collections4/queue/CircularFifoQueueTest.java'
(w/'contexts.json').write_text(json.dumps(rows,indent=2)+'\n')
print(json.dumps(rows,indent=2)[:2500])
