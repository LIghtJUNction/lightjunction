import test from 'node:test';
import assert from 'node:assert/strict';
import { advance } from '../site/light.mjs';

test('type changes only at full dispersion and resolves to the latest selection', () => {
  const state = { word: 'LightJunction', release: 0 };
  advance(state, 'MagicNet', 0.16);
  assert.equal(state.word, 'LightJunction');
  assert.equal(state.release, 0.5);
  advance(state, 'Project Z', 0.16);
  assert.deepEqual(state, { word: 'Project Z', release: 1 });
  advance(state, 'Project Z', 0.6);
  assert.deepEqual(state, { word: 'Project Z', release: 0 });
});

test('leaving mid-transition returns to the name without flashing another project', () => {
  const state = { word: 'LightJunction', release: 0 };
  advance(state, 'Motion Skills', 0.2);
  const peak = state.release;
  advance(state, 'LightJunction', 0.05);
  assert.ok(state.release > 0 && state.release < peak);
  advance(state, 'LightJunction', 1);
  assert.deepEqual(state, { word: 'LightJunction', release: 0 });
});
