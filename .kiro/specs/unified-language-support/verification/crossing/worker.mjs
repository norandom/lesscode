// Fixed project test command for both the ordinary run and the observation.
import { registerHooks } from 'node:module';
import { pathToFileURL } from 'node:url';
import { spawnSync } from 'node:child_process';
import { appendFileSync, readFileSync } from 'node:fs';
import { createHash, randomUUID } from 'node:crypto';
const [src, test] = process.argv.slice(2);
const digest = data => createHash('sha256').update(data).digest('hex');
const env = process.env;
let loaded;
registerHooks({
  load(url, context, next) {
    const result = next(url, context);
    if (url === pathToFileURL(src).href) loaded = digest(result.source);
    return result;
  }
});
const validate = (await import(pathToFileURL(src))).default;
const input = JSON.parse(env.LESSCODE_INPUT ?? '["6ba7b810-9dad-11d1-80b4-00c04fd430c8","wrong",null]');
const states = input.map(value => {
  try { return validate(value); } catch (e) { return e.name; }
});
const suite = spawnSync(process.execPath, ['--test', test], {stdio:'inherit'});
if (suite.status === null) throw Error('missing suite outcome');
const exit = Number(suite.status !== 0 || JSON.stringify(states) !== '[true,false,false]');
if (env.LESSCODE_EVENTS) {
  const row = {attempt:env.LESSCODE_ATTEMPT, worker:randomUUID(), entry:'node:test',
    test:[test,digest(readFileSync(test))], loaded:[src,loaded], provider:'validate',
    input, initial:null, states, exit};
  appendFileSync(env.LESSCODE_EVENTS, JSON.stringify(row)+'\n');
}
process.exitCode = exit;
