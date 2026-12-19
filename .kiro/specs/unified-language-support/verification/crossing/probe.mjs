import { pathToFileURL } from 'node:url';
import { registerHooks } from 'node:module';
import { appendFileSync } from 'node:fs';
import { createHash } from 'node:crypto';

const event = (...values) => appendFileSync(process.env.TRACE, JSON.stringify(values) + '\n');
globalThis.observeCrossing = event;
event('start', process.env.LESSCODE_ATTEMPT, process.argv.slice(2));
registerHooks({
  load(url, context, next) {
    if (url === pathToFileURL(process.argv[1]).href) {
      const result = next(url, context);
      event('launcher', createHash('sha256').update(result.source).digest('hex'));
      return result;
    }
    if (url !== pathToFileURL(process.env.LESSCODE_HANDLER).href) return next(url, context);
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
