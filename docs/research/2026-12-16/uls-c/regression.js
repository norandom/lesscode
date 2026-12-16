import { test } from 'node:test';
import { strict as assert } from 'node:assert';
import v4 from '../../src/v4.js';

test('version and variant bits precede copy failure', () => {
  const random = new Uint8Array(16);
  assert.throws(() => v4({ random }, Object.freeze([])), TypeError);
  assert.deepEqual([random[6], random[8]], [64, 128]);
});
