import {registerHooks} from 'node:module';
import {readFileSync,appendFileSync} from 'node:fs';
import {fileURLToPath} from 'node:url';
import {relative} from 'node:path';
import {createHash} from 'node:crypto';

const plan=JSON.parse(readFileSync(process.env.PLAN));
const hash=data=>createHash('sha256').update(data).digest('hex');
globalThis.__uls=(...event)=>appendFileSync(process.env.TRACE,
 JSON.stringify([process.env.ATTEMPT,process.pid,...event])+'\n');
registerHooks({
 load(url,context,next) {
   const result=next(url,context);
   if (!url.startsWith('file:')) return result;
   const path=relative(process.cwd(),fileURLToPath(url));
   if (!Object.hasOwn(plan,path)) return result;
   const {edits,before,after}=plan[path];
   let data=Buffer.from(result.source);
   if(hash(data)!==before) throw Error('stale '+path);
   for(const [pos,code] of edits)
     data=Buffer.concat([data.subarray(0,pos),Buffer.from(code),data.subarray(pos)]);
   if(hash(data)!==after) throw Error('transform '+path);
   __uls('module',path,before,after);
   return {...result,source:data};
 }
});
