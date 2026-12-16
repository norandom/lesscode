// The isolated launcher check observes a single import and stops there.
// The integrated trace runs the real module body and instruments the v5 call.
import { registerHooks } from 'node:module';
import { appendFileSync } from 'node:fs';
import { createHash } from 'node:crypto';

const event = (...values) => appendFileSync(process.env.TRACE, JSON.stringify(values) + '\n');
globalThis.observeCrossing = event;
event('start', process.argv.slice(2));
registerHooks({
  load(url, context, next) {
    if (!url.endsWith('/dist/esm/uuid-bin.js')) return next(url, context);
    if (process.env.ISOLATE === '1') {
      event('stub', process.argv.slice(2));
      return { format: 'module', source: '', shortCircuit: true };
    }
    const result = next(url, context);
    const source = result.source.toString();
    const marker = 'console.log(v5(name, namespace));';
    if (source.split(marker).length !== 2) throw Error('unrecognized emit');
    event('load', createHash('sha256').update(source).digest('hex'));
    result.source = "globalThis.observeCrossing('receive', process.argv.slice(2));\n" +
        source.replace(marker, "globalThis.observeCrossing('call', name, namespace, args);\n" + marker);
    return result;
  }
});
const write = process.stdout.write;
process.stdout.write = function (data, ...rest) {
  event('stdout', data.toString());
  return write.call(this, data, ...rest);
};
process.on('uncaughtExceptionMonitor', e => event('throw', e.name, e.message));
process.on('exit', code => event('exit', code));
