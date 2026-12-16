import { test } from 'node:test';
import { strict as assert } from 'node:assert';
import v4 from '../v4.js';

test('version and variant bits precede buffer failure', () => {
  const random = new Uint8Array(16);
  assert.throws(() => v4({ random }, new Uint8Array(15)), RangeError);
  assert.deepEqual([random[6], random[8]], [64, 128]);
});
