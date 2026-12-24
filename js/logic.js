/* Rules with no screen or storage in them, so they can be tested with Node. */
const Logic = (() => {
  const TYPES = [
    { id: 'top', one: 'Top', many: 'Tops' },
    { id: 'bottom', one: 'Bottom', many: 'Bottoms' },
    { id: 'dress', one: 'Dress', many: 'Dresses' },
    { id: 'outerwear', one: 'Outerwear', many: 'Outerwear' },
    { id: 'shoes', one: 'Shoes', many: 'Shoes' },
    { id: 'accessory', one: 'Accessory', many: 'Accessories' }
  ];
  const COLOURS = [
    { id: 'white', name: 'White', hex: '#f7f4ee', neutral: true },
    { id: 'cream', name: 'Cream', hex: '#e9d9b8', neutral: true },
    { id: 'grey', name: 'Grey', hex: '#9a9ba3', neutral: true },
    { id: 'black', name: 'Black', hex: '#2b2930', neutral: true },
    { id: 'brown', name: 'Brown', hex: '#7d5235', neutral: true },
    { id: 'navy', name: 'Navy', hex: '#2c3c6e', neutral: true },
    { id: 'red', name: 'Red', hex: '#b92c3c', hue: 355 },
    { id: 'orange', name: 'Orange', hex: '#dd7d35', hue: 25 },
    { id: 'yellow', name: 'Yellow', hex: '#e8bd3f', hue: 45 },
    { id: 'green', name: 'Green', hex: '#3f8560', hue: 150 },
    { id: 'blue', name: 'Blue', hex: '#4c88c6', hue: 210 },
    { id: 'purple', name: 'Purple', hex: '#7c549c', hue: 275 },
    { id: 'pink', name: 'Pink', hex: '#e08fa8', hue: 340 },
    { id: 'multi', name: 'Patterned', hex: '#c05a78', pattern: true }
  ];
  const SEASONS = [['spring', 'Spring'], ['summer', 'Summer'], ['autumn', 'Autumn'], ['winter', 'Winter']];
  const OCCASIONS = [['everyday', 'Everyday'], ['work', 'Work'], ['dressy', 'Dressy'], ['active', 'Active']];
  const WEATHER = [['any', 'Any weather', []], ['hot', 'Hot', ['summer']], ['mild', 'Mild', ['spring', 'autumn']], ['cold', 'Cold', ['winter']]];
  const MAX_ACCESSORIES = 3, MAX_LAYERS = 3;

  const type = id => TYPES.find(t => t.id === id);
  const colour = id => COLOURS.find(c => c.id === id) || COLOURS[2];
  const suits = (tags, wanted) => !wanted.length || !tags.length || tags.some(t => wanted.includes(t));

  const filter = (items, f) => items.filter(i =>
    (!f.type || i.type === f.type) &&
    (!f.colour || i.colour === f.colour) &&
    (!f.season || suits(i.seasons, [f.season])));

  /* Puts a piece on (outermost) or takes it off. Clothes can go over each other; the order is the order of the layers. */
  function toggle(outfit, item) {
    if (outfit.some(i => i.id === item.id)) return outfit.filter(i => i.id !== item.id);
    const worn = outfit.filter(i => i.type === item.type), limit = item.type === 'shoes' ? 1 : item.type === 'accessory' ? MAX_ACCESSORIES : MAX_LAYERS;
    return [...(worn.length >= limit ? outfit.filter(i => i !== worn[0]) : outfit), item];
  }
  /* Moves a piece one layer out (+1) or in (-1). */
  function shift(outfit, id, by) {
    const o = [...outfit], a = o.findIndex(i => i.id === id), b = a + by;
    if (a < 0 || b < 0 || b >= o.length) return outfit;
    [o[a], o[b]] = [o[b], o[a]];
    return o;
  }

  function pairScore(a, b) {
    const x = colour(a.colour), y = colour(b.colour);
    if (x.pattern && y.pattern) return -3;
    if (x.pattern || y.pattern) return (x.neutral || y.neutral) ? 2 : -1;
    if (x.neutral && y.neutral) return 1;
    if (x.neutral || y.neutral) return 2;
    const d = Math.abs(x.hue - y.hue), gap = Math.min(d, 360 - d);
    return gap <= 35 ? 1 : gap >= 140 ? 1 : -1;
  }
  const key = outfit => outfit.map(i => i.id).sort().join('|');

  /* Returns {outfit, relaxed} or {missing}. relaxed: something didn't match the request. */
  function suggest(items, { occasion = '', weather = 'any', avoid = [], random = Math.random } = {}) {
    const seasons = (WEATHER.find(w => w[0] === weather) || WEATHER[0])[2];
    const fits = i => suits(i.seasons, seasons) && suits(i.occasions, occasion ? [occasion] : []);
    const of = t => items.filter(i => i.type === t);
    const good = t => of(t).filter(fits);
    const pick = list => list[Math.floor(random() * list.length)];
    const can = get => ({ dress: get('dress').length > 0, set: get('top').length > 0 && get('bottom').length > 0 });
    let base = can(good), get = good;
    if (!base.dress && !base.set) { base = can(of); get = t => good(t).length ? good(t) : of(t); }
    if (!base.dress && !base.set) return { missing: true };

    let best = null;
    for (let n = 0; n < 60; n++) {
      let o = base.dress && (!base.set || random() < 0.35) ? [pick(get('dress'))] : [pick(get('top')), pick(get('bottom'))];
      const shoes = good('shoes').length ? good('shoes') : of('shoes');
      if (shoes.length) o.push(pick(shoes));
      const coats = good('outerwear');
      if (coats.length && (weather === 'cold' || (weather !== 'hot' && random() < 0.35))) o.push(pick(coats));
      const extras = good('accessory');
      if (extras.length && random() < 0.75) o.push(pick(extras));
      let score = random() * 1.5, pairs = 0, sum = 0;
      o.forEach((a, i) => o.slice(i + 1).forEach(b => { pairs++; sum += pairScore(a, b); }));
      if (pairs) score += sum / pairs * 2;
      if (avoid.includes(key(o))) score -= 20;
      if (!best || score > best.score) best = { score, outfit: o };
    }
    return { outfit: best.outfit, relaxed: best.outfit.some(i => !fits(i)) };
  }

  /* Clothes that come with the site and that this browser hasn't been given yet. */
  const unseen = (closet, items, seen) => closet.filter(c => !seen.includes(c.id) && !items.some(i => i.id === c.id));

  /* Reads a backup file's text. Throws an Error with a message fit to show. */
  function readBackup(text) {
    let d;
    try { d = JSON.parse(text); } catch { throw new Error('That file isn’t a wardrobe backup. Choose the .json file you saved from this page.'); }
    if (!d || d.app !== 'magical-wardrobe' || !Array.isArray(d.items) || !Array.isArray(d.looks))
      throw new Error('That file isn’t a wardrobe backup. Choose the .json file you saved from this page.');
    const str = (v, n) => typeof v === 'string' ? v.slice(0, n) : '';
    const tags = (v, all) => Array.isArray(v) ? all.map(a => a[0]).filter(a => v.includes(a)) : [];
    const id = v => typeof v === 'string' && v.length > 0 && v.length < 100;
    const items = d.items.filter(i => i && id(i.id) && type(i.type)).map(i => ({
      id: i.id, name: str(i.name, 60) || type(i.type).one, type: i.type,
      colour: COLOURS.some(c => c.id === i.colour) ? i.colour : 'grey',
      seasons: tags(i.seasons, SEASONS), occasions: tags(i.occasions, OCCASIONS),
      photo: typeof i.photo === 'string' && /^(data:image\/(jpeg|png|webp);base64,[A-Za-z0-9+/=]+|photos\/[a-z0-9_-]+\.jpg)$/.test(i.photo) ? i.photo : null,
      created: Number(i.created) || 0
    }));
    const looks = d.looks.filter(l => l && id(l.id) && Array.isArray(l.pieces)).map(l => ({
      id: l.id, name: str(l.name, 60) || 'Outfit', pieces: l.pieces.filter(id).slice(0, 12), created: Number(l.created) || 0
    }));
    return { items, looks };
  }
  const makeBackup = (items, looks) => JSON.stringify({ app: 'magical-wardrobe', version: 1, items, looks });

  return { TYPES, COLOURS, SEASONS, OCCASIONS, WEATHER, MAX_ACCESSORIES, type, colour, filter, toggle, shift, suggest, key, unseen, readBackup, makeBackup };
})();
if (typeof module !== 'undefined') module.exports = Logic;
