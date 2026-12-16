import crypto from 'node:crypto';
import { syncBuiltinESMExports } from 'node:module';
import v4 from './src/v4.js';
import { zeros, ones } from "./src/callbacks.js";

crypto.randomFillSync = pool => {
  console.error(new Error('pool refill').stack);
  return pool.fill(0);
};
syncBuiltinESMExports();

function observe(rng, invalid) {
  const bytes = rng();
  const destination = !invalid ? new Uint8Array(16)
    : process.argv[2] === 'ts' ? new Uint8Array(15) : Object.freeze([]);
  console.log('before', bytes[6], bytes[8]);
  try {
    const result = v4({ random: bytes }, destination);
    console.log('return', result === destination, ...result);
  } catch (error) {
    console.log(error.name, error.message);
  }
  console.log('after', bytes[6], bytes[8], ...destination);
}

function dispatch(rng) {
  console.log('dispatch', ...v4({ rng }, new Uint8Array(16)));
}

console.log('direct', ...v4({}, new Uint8Array(16)));
observe(zeros, false);
observe(zeros, true);
dispatch(zeros);
if (process.argv[3] === 'challenge') dispatch(ones);
