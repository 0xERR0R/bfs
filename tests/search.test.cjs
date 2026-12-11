const test = require('node:test');
const assert = require('node:assert/strict');
const { search, displayName } = require('../web/search.js');
const rows = ['Zuchwil', 'Zürich', 'Biel/Bienne', 'Zell (ZH)', 'Granges (Veveyse)', 'Zug', 'Zumikon', 'Zuoz'].map((municipality, i) => ({municipality, bfs: String(i ? i : 2534), canton: ['SO','ZH','BE','ZH','FR','ZG','ZH','GR'][i]}));

test('finds municipalities by number, approximate prefix, accent or bilingual name', () => {
  for (const [q, i] of [['2534',0], ['Zucw',0], ['Zurich',1], ['Bienne',2], ['2',2]]) assert.equal(search(rows,q)[0], rows[i]);
});
test('limits or clears the list', () => {
  assert.equal(search(rows,'z').length, 5);
  for (const q of [' ', 'xyzxyz']) assert.deepEqual(search(rows,q), []);
});
test('finds a word after an apostrophe', () => {
  const row = {municipality: "Val-d'Illiez", bfs: '6156', canton: 'VS'};
  assert.deepEqual(search([row], 'Illiez'), [row]);
});
test('keeps official qualifiers and displays each canton once', () => {
  assert.equal(displayName(rows[3]), 'Zell (ZH)');
  assert.equal(displayName(rows[4]), 'Granges (Veveyse) (FR)');
});
