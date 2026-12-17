import { registerHooks } from 'node:module';
import { appendFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { relative } from 'node:path';
import { createHash } from 'node:crypto';
import ts from '/trial/tools/node_modules/typescript/lib/typescript.js';

const digest = x => createHash('sha256').update(x).digest('hex');
globalThis.__uls = (...args) => appendFileSync(process.env.TRACE+'.'+process.pid,
  JSON.stringify([process.env.ATTEMPT,process.pid,'node',...args])+'\n');
registerHooks({
  load(url, context, next) {
    const result = next(url,context);
    if (!url.startsWith('file:') || result.format !== 'module') return result;
    const path = relative(process.cwd(),fileURLToPath(url));
    if (path.startsWith('..')) return result;
    const original = result.source.toString();
    const file = ts.createSourceFile(path,original,ts.ScriptTarget.Latest,true,ts.ScriptKind.JS);
    const edits = [];
    function walk(node) {
      if (ts.isFunctionDeclaration(node) && node.body) {
        const name = node.name?.text;
        if (name === 'rng') edits.push([node.body.getStart()+1,'__uls("rng");']);
        if (name === 'v4') {
          edits.push([node.body.getStart()+1,'__uls("v4",options.random[6],options.random[8]);try{']);
          edits.push([node.body.end-1,'}catch(e){__uls("error",e.name,options.random[6],options.random[8]);throw e;}']);
        }
      }
      if (ts.isExpressionStatement(node) && ts.isBinaryExpression(node.expression)) {
        const target = node.expression.left;
        if (ts.isElementAccessExpression(target) && target.expression.getText(file)==='rnds')
          edits.push([node.end,'__uls("write",rnds[6],rnds[8]);']);
      }
      if (ts.isCallExpression(node) && node.expression.getText(file)==='test') {
        const body = node.arguments[1]?.body;
        if (body && ts.isBlock(body)) {
          edits.push([body.getStart()+1,'__uls("test",'+JSON.stringify(path)+');']);
          const assertion = body.statements.at(-1);
          edits.push([assertion.getStart(),'__uls("end",random[6],random[8]);']);
        }
      }
      ts.forEachChild(node,walk);
    }
    walk(file);
    let source = original;
    for (const [pos,code] of edits.sort((a,b)=>b[0]-a[0]))
      source = source.slice(0,pos)+code+source.slice(pos);
    __uls('load',path,digest(original),digest(source),edits);
    return {...result,source};
  }
});
