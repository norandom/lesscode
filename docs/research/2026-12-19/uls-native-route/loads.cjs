const {readFileSync,appendFileSync}=require('node:fs');
const {pathToFileURL}=require('node:url');
const {createHash}=require('node:crypto');
const s=new (require('node:inspector').Session)();
const paths=JSON.parse(process.env.NAMES), urls=paths.map(f=>pathToFileURL(f).href);
const hash={};
s.connect();
s.on('Debugger.scriptParsed',({params:p})=>{
  if(!urls.includes(p.url))return;
  s.post('Debugger.getScriptSource',{scriptId:p.scriptId},(e,v)=>{
    if(e)throw e;
    hash[p.scriptId]=createHash('sha256').update(v.scriptSource).digest('hex');
  });
});
s.on('Debugger.paused',({params:p})=>{
  const [a,b]=p.callFrames;
  if(b && hash[a.location.scriptId] && hash[b.location.scriptId]){
    appendFileSync(process.env.LOADS,JSON.stringify([hash[a.location.scriptId],hash[b.location.scriptId],
      b.location.lineNumber+1,a.functionName,process.pid,require('node:worker_threads').threadId])+'\n');
  }
  s.post('Debugger.resume');
});
s.post('Debugger.enable',{},e=>{
  if(e)throw e;
  const lines=readFileSync(paths[0],'utf8').split('\n');
  const i=lines.findIndex(line=>process.env.OP==='enqueue'?line.includes('enqueue(value) {'):line.includes('Queue.prototype.dequeue = function'));
  if(i<0)throw Error('missing target');
  s.post('Debugger.setBreakpointByUrl',{url:urls[0],lineNumber:i+1},err=>{if(err)throw err;});
});
