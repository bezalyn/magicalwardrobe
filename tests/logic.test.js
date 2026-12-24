const test = require('node:test');
const assert = require('node:assert/strict');
const L = require('../js/logic.js');
const it = (id, type, colour = 'navy', seasons = [], occasions = []) => ({ id, type, colour, seasons, occasions, name: id, photo: null, created: 1 });

test('filter: untagged pieces suit every season', () => {
  const items = [it('a', 'top', 'red', ['summer']), it('b', 'top'), it('c', 'shoes')];
  assert.deepEqual(L.filter(items, { type: 'top', season: 'winter' }).map(i => i.id), ['b']);
  assert.deepEqual(L.filter(items, { colour: 'red' }).map(i => i.id), ['a']);
});
test('toggle: clothes layer over each other in the order they go on', () => {
  let o = [];
  for (const i of [it('t', 'top'), it('b', 'bottom'), it('d', 'dress'), it('t2', 'top')]) o = L.toggle(o, i);
  assert.deepEqual(o.map(i => i.id), ['t', 'b', 'd', 't2']);
  assert.deepEqual(L.toggle(o, it('b', 'bottom')).map(i => i.id), ['t', 'd', 't2']);
});
test('toggle: new shoes replace the old pair, and a fourth top replaces the first', () => {
  let o = [];
  for (const i of [it('s1', 'shoes'), it('s2', 'shoes'), it('1', 'top'), it('2', 'top'), it('3', 'top'), it('4', 'top')]) o = L.toggle(o, i);
  assert.deepEqual(o.map(i => i.id), ['s2', '2', '3', '4']);
});
test('shift: moves a piece one layer, and stops at the ends', () => {
  const o = [it('a', 'top'), it('b', 'top'), it('c', 'top')], ids = x => x.map(i => i.id).join('');
  assert.equal(ids(L.shift(o, 'a', 1)), 'bac'); assert.equal(ids(L.shift(o, 'a', -1)), 'abc'); assert.equal(ids(L.shift(o, 'c', 1)), 'abc');
});
test('toggle: a fourth accessory replaces the first', () => {
  let o = [];
  for (const n of ['1', '2', '3', '4']) o = L.toggle(o, it(n, 'accessory'));
  assert.deepEqual(o.map(i => i.id), ['2', '3', '4']);
});
test('suggest: reports when there is not enough to dress in', () => {
  assert.deepEqual(L.suggest([]), { missing: true });
  assert.deepEqual(L.suggest([it('t', 'top'), it('s', 'shoes')]), { missing: true });
});
test('suggest: always a complete outfit, matching when it can', () => {
  const items = [it('t1', 'top', 'red', ['summer']), it('t2', 'top', 'blue', ['winter']), it('b1', 'bottom'),
    it('d', 'dress', 'pink', ['summer']), it('c', 'outerwear', 'black', ['winter']), it('s', 'shoes')];
  for (let n = 0; n < 200; n++) {
    const r = L.suggest(items, { weather: 'cold' }), ids = r.outfit.map(i => i.id);
    assert.ok(ids.includes('t2') && ids.includes('b1') && ids.includes('c') && ids.includes('s'));
    assert.equal(r.relaxed, false);
  }
});
test('suggest: falls back and says so', () => {
  const r = L.suggest([it('d', 'dress', 'red', ['summer'], ['dressy'])], { occasion: 'work', weather: 'cold' });
  assert.equal(r.outfit[0].id, 'd'); assert.equal(r.relaxed, true);
});
test('suggest: avoids recent outfits when there is another', () => {
  const items = [it('t1', 'top'), it('t2', 'top'), it('b', 'bottom')];
  for (let n = 0; n < 100; n++) assert.ok(L.suggest(items, { avoid: ['b|t1'] }).outfit.some(i => i.id === 't2'));
});
test('backup: round trip', () => {
  const items = [{ ...it('a', 'top'), photo: 'data:image/jpeg;base64,AAAA' }], looks = [{ id: 'l', name: 'Look', pieces: ['a'], created: 2 }];
  assert.deepEqual(L.readBackup(L.makeBackup(items, looks)), { items, looks });
});
test('backup: rejects other files and drops unsafe content', () => {
  for (const bad of ['hello', '{}', 'null', '[]']) assert.throws(() => L.readBackup(bad), /isn’t a wardrobe backup/);
  const r = L.readBackup(JSON.stringify({ app: 'magical-wardrobe', looks: [], items: [null, { id: 'x', type: 'boat' }, { id: 'y', type: 'top', colour: 'zzz', photo: 'data:image/svg+xml;base64,AAAA' }] }));
  assert.equal(r.items.length, 1); assert.equal(r.items[0].photo, null); assert.equal(r.items[0].colour, 'grey');
});
test('closet: pieces are valid, unique, and their pictures exist', () => {
  const C = require('../js/closet.js'), fs = require('node:fs'), path = require('node:path');
  assert.equal(new Set(C.map(c => c.id)).size, C.length);
  for (const c of C) assert.ok(fs.existsSync(path.join(__dirname, '..', c.photo)), c.photo);
  assert.deepEqual(L.readBackup(L.makeBackup(C, [])).items, C);
});
test('closet: a removed or edited piece is not added again', () => {
  const a = it('a', 'top'), b = it('b', 'top'), c = it('c', 'top');
  assert.deepEqual(L.unseen([a, b, c], [{ ...b, name: 'Edited' }], ['a']).map(i => i.id), ['c']);
});
test('models: every built-in piece has its 3D files', () => {
  const C = require('../js/closet.js'), fs = require('node:fs'), path = require('node:path');
  const M = new Function(fs.readFileSync(path.join(__dirname, '../js/models.js'), 'utf8') + ';return MODELS')();
  for (const c of C) for (const e of ['bin', 'webp']) assert.ok(fs.existsSync(path.join(__dirname, '../models', `${M.worn[c.id]}.${e}`)), c.id);
  for (const b of M.backs) assert.ok(fs.existsSync(path.join(__dirname, '../models', `${b}-back.webp`)));
  for (const s of Object.keys(M.stock)) assert.ok(fs.existsSync(path.join(__dirname, '../models', `stock-${s}.bin`)));
});
