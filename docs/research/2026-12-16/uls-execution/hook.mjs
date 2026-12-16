import { registerHooks } from 'node:module';
import { appendFileSync } from 'node:fs';
import { createHash } from 'node:crypto';
import { fileURLToPath } from 'node:url';
import { relative } from 'node:path';

const emit = row => appendFileSync(process.env.WATCH + '/load.jsonl',
    JSON.stringify([process.pid, ...row]) + '\n');
emit(['start', process.argv]);
registerHooks({
  load(url, context, next) {
    const loaded = next(url, context);
    if (url.startsWith('file:')) {
      const file = relative(process.cwd(), fileURLToPath(url));
      const digest = loaded.source == null ? null :
        createHash('sha256').update(loaded.source).digest('hex');
      emit(['load', file, digest]);
    }
    return loaded;
  }
});
process.on('exit', code => emit(['exit', code]));
