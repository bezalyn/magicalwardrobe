(() => {
  const $ = id => document.getElementById(id);
  const esc = s => String(s).replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[c]);
  const uid = () => Date.now().toString(36) + Math.random().toString(36).slice(2, 10);
  const wait = ms => new Promise(r => setTimeout(r, ms));
  const calm = matchMedia('(prefers-reduced-motion: reduce)');
  const cabinet = $('cabinet'), inside = $('inside');

  let items = [], looks = [], view = 'clothes', saving = true;
  let filters = { type: '', colour: '', season: '' };
  let outfit = [], editingLook = null, lookName = '';
  let ask = { occasion: '', weather: 'any' }, idea = null, recent = [], busy = false;

  /* ---------- shared pieces of screen ---------- */
  const pic = i => i.photo ? `<img src="${esc(i.photo)}" alt="" loading="lazy" decoding="async">` : Art.garment(i.type, i.colour);
  const chips = (name, options, on, kind = 'radio') => options.map(([v, label]) =>
    `<label class="chip"><input type="${kind}" name="${name}" value="${v}" ${(Array.isArray(on) ? on.includes(v) : on === v) ? 'checked' : ''}><span>${label}</span></label>`).join('');
  const names = o => { const n = o.map(i => i.name); return n.length < 2 ? n.join('') : n.slice(0, -1).join(', ') + ' and ' + n.at(-1); };
  /* The avatar wears the pieces in order, innermost first. The flat view is the fallback where 3D isn't available. */
  const flat = o => `<div class="worn" role="img" aria-label="${esc(names(o))}">${Logic.TYPES.map(t => {
    const on = o.filter(i => i.type === t.id);
    return on.length ? `<div class="w-${t.id}">${on.map(pic).join('')}</div>` : '';
  }).join('')}</div>`;
  const still = (o, id) => `<div class="mirror"><canvas data-look="${esc(id)}" role="img" aria-label="Avatar wearing ${esc(names(o))}"></canvas></div>`;
  const stage = '<div class="stage" id="stage"></div>';
  const pieces = look => look.pieces.map(id => items.find(i => i.id === id)).filter(Boolean);
  const isSample = x => x.id.startsWith('sample-');

  let toastTimer;
  function toast(text, undo) {
    const t = $('toast'), b = t.querySelector('button');
    t.querySelector('span').textContent = text;
    b.hidden = !undo; b.onclick = () => { t.hidden = true; undo(); };
    t.hidden = false; clearTimeout(toastTimer);
    toastTimer = setTimeout(() => { t.hidden = true; }, undo ? 8000 : 4500);
  }
  /* Saves first, then updates the screen, so the screen never shows something that wasn't kept. */
  async function keep(work) {
    try { await work(); return true; }
    catch (e) {
      toast(e?.name === 'QuotaExceededError' ? 'This browser is out of storage, so that wasn’t saved. Remove some photos and try again.' : 'That couldn’t be saved. Reload the page and try again.');
      return false;
    }
  }

  /* ---------- screens ---------- */
  const emptyHanger = '<svg class="bare" viewBox="0 0 80 34" aria-hidden="true"><path d="M40 18V13Q47 11 46 6Q44 1 39 2Q35 3 35 7M40 18L6 32H74Z"/></svg>';
  const starter = '<div class="actions"><button type="button" class="gold" data-do="add">Add a piece</button><button type="button" class="plain" data-do="samples">Try it with sample clothes</button></div>';

  const screens = {
    clothes() {
      if (!items.length) return `<div class="empty">${emptyHanger}<h2>Nothing on the rail yet</h2><p>Start with something you wear often. Take a photo of it, or just pick a colour and let a drawing stand in.</p>${starter}</div>`;
      const list = Logic.filter(items, filters).sort((a, b) => b.created - a.created);
      const hang = list.filter(i => !['shoes', 'accessory'].includes(i.type)), stand = list.filter(i => ['shoes', 'accessory'].includes(i.type));
      const card = (i, h) => `<li>${h ? Art.hanger : ''}<button type="button" class="garment" data-edit="${esc(i.id)}" aria-label="Edit ${esc(i.name)}"><span class="pic">${pic(i)}</span><b>${esc(i.name)}</b></button></li>`;
      const used = Logic.COLOURS.filter(c => items.some(i => i.colour === c.id) || filters.colour === c.id);
      return `<div class="bar"><div class="chips" role="radiogroup" aria-label="Type">${chips('type', [['', 'All'], ...Logic.TYPES.map(t => [t.id, t.many])], filters.type)}</div>
        <select id="colour" aria-label="Colour"><option value="">Any colour</option>${used.map(c => `<option value="${c.id}" ${filters.colour === c.id ? 'selected' : ''}>${c.name}</option>`).join('')}</select>
        <select id="season" aria-label="Season"><option value="">Any season</option>${Logic.SEASONS.map(([v, l]) => `<option value="${v}" ${filters.season === v ? 'selected' : ''}>${l}</option>`).join('')}</select></div>
        ${items.some(isSample) ? '<p class="note">These include sample clothes. <button type="button" class="link" data-do="clear-samples">Remove the samples</button></p>' : ''}
        ${hang.length ? `<ul class="rail">${hang.map(i => card(i, true)).join('')}</ul>` : ''}
        ${stand.length ? `<ul class="shelf">${stand.map(i => card(i, false)).join('')}</ul>` : ''}
        ${list.length ? '' : '<div class="empty"><h2>No pieces match</h2><p>Try another colour or season.</p><button type="button" class="plain" data-do="clear-filters">Show everything</button></div>'}`;
    },
    mirror() {
      if (!items.length) return `<div class="empty">${emptyHanger}<h2>Add some clothes first</h2><p>Once you have a few pieces, you can try them on together here.</p>${starter}</div>`;
      return `<div class="dressing"><div class="stand">${stage}
        <form class="save" id="save-look"><label class="field">Outfit name<input type="text" id="look-name" maxlength="60" autocomplete="off" value="${esc(lookName)}"></label>
        <button class="gold" type="submit" ${outfit.length ? '' : 'disabled hidden'}>${editingLook ? 'Save changes' : 'Save outfit'}</button>${outfit.length ? '<button type="button" class="link" data-do="take-off">Take it all off</button>' : ''}</form></div>
        <div class="picker">${outfit.length ? `<h3 id="layers-title">Layers, outermost first</h3><ol class="layers" aria-labelledby="layers-title">${[...outfit].reverse().map((i, n) => `<li><span>${esc(i.name)}</span>
          <button type="button" class="link" data-out="${esc(i.id)}" aria-label="Move ${esc(i.name)} out" ${n ? '' : 'disabled'}>Out</button><button type="button" class="link" data-in="${esc(i.id)}" aria-label="Move ${esc(i.name)} in" ${n < outfit.length - 1 ? '' : 'disabled'}>In</button><button type="button" class="link" data-wear="${esc(i.id)}" aria-label="Take off ${esc(i.name)}">Take off</button></li>`).join('')}</ol>` : '<p class="hint">Tap pieces to dress her. Anything you add goes on top. Drag her to turn her around.</p>'}${Logic.TYPES.map(t => {
          const list = items.filter(i => i.type === t.id);
          return list.length ? `<h3>${t.many}</h3><div class="strip" data-strip="${t.id}">${list.map(i => `<button type="button" data-wear="${esc(i.id)}" aria-pressed="${outfit.some(o => o.id === i.id)}"><span class="pic">${pic(i)}</span><b>${esc(i.name)}</b></button>`).join('')}</div>` : '';
        }).join('')}</div></div>`;
    },
    looks() {
      if (!looks.length) return `<div class="empty">${emptyHanger}<h2>No saved outfits yet</h2><p>Put pieces together in the mirror, or let the wardrobe surprise you, then save the ones you like.</p><div class="actions"><button type="button" class="gold" data-go="mirror">Go to the mirror</button><button type="button" class="plain" data-go="surprise">Surprise me</button></div></div>`;
      return `<h2>Saved outfits</h2><ul class="looks">${[...looks].sort((a, b) => b.created - a.created).map(l => {
        const on = pieces(l), gone = l.pieces.length - on.length;
        return `<li>${on.length ? still(on, l.id) : '<div class="mirror"><p>All the pieces in this outfit have been removed.</p></div>'}<h3>${esc(l.name)}</h3>${gone && on.length ? `<p>${gone === 1 ? '1 piece has' : gone + ' pieces have'} been removed.</p>` : ''}
          <div class="actions">${on.length ? `<button type="button" class="link" data-change="${esc(l.id)}" aria-label="Change ${esc(l.name)}">Change</button>` : ''}<button type="button" class="link" data-drop="${esc(l.id)}" aria-label="Remove ${esc(l.name)}">Remove</button></div></li>`;
      }).join('')}</ul>`;
    },
    surprise() {
      const asks = `<div class="asks"><fieldset><legend>What’s it for?</legend><div class="chips">${chips('occasion', [['', 'Anything'], ...Logic.OCCASIONS], ask.occasion)}</div></fieldset>
        <fieldset><legend>What’s the weather?</legend><div class="chips">${chips('weather', Logic.WEATHER, ask.weather)}</div></fieldset></div>`;
      if (idea?.missing) return `<div class="empty"><h2>The wardrobe needs a little more</h2><p>Add at least one dress, or a top and a bottom, and it can put an outfit together for you.</p>${starter}</div>`;
      if (idea) return `<div class="surprise"><h2>How about this?</h2>${stage}<p class="worn-list">${esc(names(idea.outfit))}.${idea.relaxed ? ' Not everything here matches what you asked for, but it’s the closest you have.' : ''}</p>
        <div class="actions" style="justify-content:center"><button type="button" class="gold big" data-do="surprise">Another one</button><button type="button" class="plain" data-do="keep-idea">Save outfit</button><button type="button" class="plain" data-do="adjust">Change it in the mirror</button></div>${asks}</div>`;
      return `<div class="surprise" style="align-content:center;min-height:90%"><h2>Let the wardrobe choose</h2><p>Close the doors, and something you own will be waiting when they open.</p>${asks}<button type="button" class="gold big" data-do="surprise">Surprise me</button></div>`;
    }
  };
  /* ---------- the 3D stage: one canvas that stays put while the screen around it is redrawn ---------- */
  const doll = document.createElement('canvas'), turner = document.createElement('div');
  doll.id = 'doll'; doll.tabIndex = 0; doll.setAttribute('role', 'img');
  turner.className = 'turn'; turner.innerHTML = '<button type="button" data-turn="-1" aria-label="Turn left">←</button><button type="button" data-turn="1" aria-label="Turn right">→</button>';
  let angle = 0.35, paintDoll = null, job = 0, spin = 0, glide = 0;
  const turnTo = a => { angle = a; if (paintDoll) paintDoll(a); };
  function coast() { cancelAnimationFrame(glide); if (calm.matches) return; const step = () => { spin *= 0.94; if (Math.abs(spin) < 0.001) return; turnTo(angle + spin); glide = requestAnimationFrame(step); }; step(); }
  function swing(by) { cancelAnimationFrame(glide); if (calm.matches) { turnTo(angle + by); return; } const from = angle, t0 = performance.now(); const step = t => { const k = Math.min(1, (t - t0) / 350); turnTo(from + by * (1 - (1 - k) ** 3)); if (k < 1) glide = requestAnimationFrame(step); }; glide = requestAnimationFrame(step); }
  doll.addEventListener('pointerdown', e => {
    cancelAnimationFrame(glide); doll.setPointerCapture(e.pointerId); let x = e.clientX; spin = 0;
    const move = m => { spin = (m.clientX - x) * 0.011; x = m.clientX; turnTo(angle + spin); };
    const end = () => { doll.removeEventListener('pointermove', move); doll.removeEventListener('pointerup', end); doll.removeEventListener('pointercancel', end); coast(); };
    doll.addEventListener('pointermove', move); doll.addEventListener('pointerup', end); doll.addEventListener('pointercancel', end);
  });
  doll.addEventListener('keydown', e => { const d = { ArrowLeft: -1, ArrowRight: 1 }[e.key]; if (d) { e.preventDefault(); swing(d * Math.PI / 6); } });
  turner.addEventListener('click', e => { const b = e.target.closest('button'); if (b) { e.stopPropagation(); swing(b.dataset.turn * Math.PI / 4); } });
  async function dress(on) {
    const mine = ++job, box = $('stage'); if (!box) return;
    box.append(doll, turner); doll.setAttribute('aria-label', (on.length ? `Avatar wearing ${names(on)}.` : 'Avatar.') + ' Use the left and right arrow keys to turn.');
    box.classList.add('loading');
    try { const p = await Avatar.show(doll, on, () => angle); if (mine === job) { paintDoll = p; p(angle); } }
    catch { if (mine === job) box.innerHTML = on.length ? flat(on) : '<p>This browser can’t show the 3D avatar. Pieces you pick will appear here as pictures.</p>'; }
    if (mine === job) box.classList.remove('loading');
  }
  async function dressLooks() {
    for (const c of inside.querySelectorAll('canvas[data-look]')) {
      const l = looks.find(x => x.id === c.dataset.look); if (!l || !c.isConnected) return;
      try { await Avatar.show(c, pieces(l), 0.35); } catch { c.parentNode.innerHTML = flat(pieces(l)); }
    }
  }
  addEventListener('resize', () => { clearTimeout(dress.timer); dress.timer = setTimeout(() => { if ($('stage') && doll.isConnected) dress(view === 'mirror' ? outfit : idea.outfit); else dressLooks(); }, 150); });

  function draw(top) {
    const y = inside.scrollTop, strips = {}, a = document.activeElement;
    inside.querySelectorAll('[data-strip]').forEach(s => { strips[s.dataset.strip] = s.scrollLeft; });
    const f = inside.contains(a) && (a === doll ? '#doll' : a.dataset.wear ? `[data-wear="${CSS.escape(a.dataset.wear)}"]` : a.dataset.out ? `[data-out="${CSS.escape(a.dataset.out)}"]` : a.dataset.in ? `[data-in="${CSS.escape(a.dataset.in)}"]` : a.id ? '#' + a.id : a.name ? `[name="${a.name}"][value="${a.value}"]` : null);
    inside.innerHTML = screens[view]();
    inside.querySelectorAll('[data-strip]').forEach(s => { s.scrollLeft = strips[s.dataset.strip] || 0; });
    inside.scrollTop = top ? 0 : y;
    if ($('stage')) dress(view === 'mirror' ? outfit : idea.outfit); else if (view === 'looks') dressLooks();
    if (f) inside.querySelector(f)?.focus({ preventScroll: true });
    document.querySelectorAll('nav button').forEach(b => b.dataset.view === view ? b.setAttribute('aria-current', 'page') : b.removeAttribute('aria-current'));
  }
  const openDoors = () => cabinet.classList.remove('shut');
  function go(v) { if (busy) return; if ($('toast').querySelector('button').hidden) $('toast').hidden = true; view = v; openDoors(); draw(true); }

  async function surprise() {
    if (busy) return;
    const next = Logic.suggest(items, { ...ask, avoid: recent });
    if (next.missing) { idea = next; draw(true); return; }
    busy = true; recent = [...recent, Logic.key(next.outfit)].slice(-6);
    cabinet.classList.add('shut', 'busy');
    await wait(calm.matches ? 0 : 1000);
    idea = next; view = 'surprise'; angle = 0.35; draw(true);
    cabinet.classList.remove('shut', 'busy'); busy = false;
    inside.focus({ preventScroll: true });
  }

  /* ---------- outfits ---------- */
  async function saveLook(name, on, old) {
    const look = { id: old?.id || uid(), name: name.trim() || 'Outfit ' + (looks.length + 1), pieces: on.map(i => i.id), created: old?.created || Date.now() };
    if (!await keep(() => Store.put('looks', look))) return false;
    looks = [...looks.filter(l => l.id !== look.id), look];
    toast(`Saved “${look.name}” to Outfits.`);
    return true;
  }

  /* ---------- samples ---------- */
  const SAMPLES = [
    ['top', 'white', 'White T-shirt', [], ['everyday']], ['top', 'pink', 'Pink blouse', ['spring', 'summer'], ['work', 'dressy']],
    ['bottom', 'navy', 'Navy trousers', [], ['work', 'everyday']], ['bottom', 'cream', 'Cream linen trousers', ['spring', 'summer'], []],
    ['dress', 'green', 'Green dress', [], ['dressy', 'work']], ['dress', 'multi', 'Dotty dress', ['spring', 'summer'], ['everyday', 'dressy']],
    ['outerwear', 'brown', 'Brown coat', ['autumn', 'winter'], []], ['top', 'yellow', 'Yellow jumper', ['autumn', 'winter'], ['everyday']],
    ['shoes', 'black', 'Black shoes', [], []], ['shoes', 'red', 'Red shoes', [], ['dressy', 'everyday']], ['accessory', 'purple', 'Purple bag', [], []]
  ];
  async function addSamples() {
    const rows = SAMPLES.map(([type, colour, name, seasons, occasions], n) => ({ id: 'sample-' + n, type, colour, name, seasons, occasions, photo: null, created: SAMPLES.length - n }));
    if (await keep(() => Store.put('items', ...rows))) { items = [...items.filter(i => !isSample(i)), ...rows]; draw(true); }
  }
  async function removeItems(gone, text) {
    if (!await keep(() => Store.remove('items', ...gone.map(i => i.id)))) return;
    const out = i => !gone.some(g => g.id === i.id);
    items = items.filter(out); outfit = outfit.filter(out); idea = null; draw();
    toast(text, async () => { if (await keep(() => Store.put('items', ...gone))) { items = [...items.filter(out), ...gone]; draw(); } });
  }

  /* ---------- add or edit a piece ---------- */
  const dlg = $('piece'), form = $('piece-form');
  let editing = null, photo = null, reading = 0;
  $('f-type').innerHTML = chips('p-type', Logic.TYPES.map(t => [t.id, t.one]), 'top');
  $('f-seasons').innerHTML = chips('p-season', Logic.SEASONS, [], 'checkbox');
  $('f-occasions').innerHTML = chips('p-occasion', Logic.OCCASIONS, [], 'checkbox');
  $('f-colour').innerHTML = Logic.COLOURS.map(c => `<label class="swatch"><input type="radio" name="p-colour" value="${c.id}"><span style="--c:${c.pattern ? 'conic-gradient(#b92c3c,#e8bd3f,#3f8560,#4c88c6,#7c549c,#b92c3c)' : c.hex}"></span><em>${c.name}</em></label>`).join('');
  const val = n => form.querySelector(`[name=${n}]:checked`)?.value;
  const vals = n => [...form.querySelectorAll(`[name=${n}]:checked`)].map(e => e.value);
  const setVals = (n, on) => form.querySelectorAll(`[name=${n}]`).forEach(e => { e.checked = on.includes(e.value); });
  const defaultName = () => `${Logic.colour(val('p-colour')).name} ${Logic.type(val('p-type')).one.toLowerCase()}`;
  function preview() {
    $('preview').innerHTML = pic({ photo, type: val('p-type'), colour: val('p-colour') });
    $('photo-clear').hidden = !photo; $('photo-hint').hidden = !!photo;
    $('f-name').placeholder = defaultName();
  }
  function openPiece(item) {
    editing = item || null; photo = item?.photo || null; reading++;
    $('piece-title').textContent = item ? 'Edit this piece' : 'Add a piece';
    $('piece-save').textContent = item ? 'Save changes' : 'Save piece'; $('piece-save').disabled = false;
    $('piece-remove').hidden = !item; $('photo-error').textContent = ''; $('photo').value = '';
    setVals('p-type', [item?.type || filters.type || 'top']); setVals('p-colour', [item?.colour || filters.colour || 'blue']);
    setVals('p-season', item?.seasons || []); setVals('p-occasion', item?.occasions || []);
    $('f-name').value = item?.name || '';
    preview(); dlg.showModal(); dlg.scrollTop = 0;
  }
  async function shrink(file) {
    const url = URL.createObjectURL(file);
    try {
      const img = new Image(); img.src = url; await img.decode();
      const k = Math.min(1, 900 / Math.max(img.naturalWidth, img.naturalHeight)), c = document.createElement('canvas');
      c.width = Math.max(1, Math.round(img.naturalWidth * k)); c.height = Math.max(1, Math.round(img.naturalHeight * k));
      const x = c.getContext('2d'); x.fillStyle = '#ffffff'; x.fillRect(0, 0, c.width, c.height); x.drawImage(img, 0, 0, c.width, c.height);
      return c.toDataURL('image/jpeg', 0.84);
    } finally { URL.revokeObjectURL(url); }
  }
  $('photo').addEventListener('change', async e => {
    const file = e.target.files[0]; if (!file) return;
    const mine = ++reading; $('photo-error').textContent = ''; $('piece-save').disabled = true;
    try { const p = await shrink(file); if (mine === reading) { photo = p; preview(); } }
    catch { if (mine === reading) $('photo-error').textContent = 'This browser can’t open that file. Choose a JPEG or PNG photo.'; }
    if (mine === reading) $('piece-save').disabled = false;
    e.target.value = '';
  });
  $('photo-clear').addEventListener('click', () => { photo = null; preview(); });
  form.addEventListener('change', e => { if (/^p-(type|colour)$/.test(e.target.name)) preview(); });
  form.addEventListener('submit', async e => {
    e.preventDefault(); if ($('piece-save').disabled) return;
    const item = { id: editing?.id || uid(), type: val('p-type'), colour: val('p-colour'), name: $('f-name').value.trim() || defaultName(), seasons: vals('p-season'), occasions: vals('p-occasion'), photo, created: editing?.created || Date.now() };
    $('piece-save').disabled = true;
    const ok = await keep(() => Store.put('items', item));
    $('piece-save').disabled = false;
    dlg.close(); if (!ok) return;
    const was = editing; items = [...items.filter(i => i.id !== item.id), item];
    if (outfit.some(i => i.id === item.id)) outfit = outfit.reduce((o, i) => Logic.toggle(o, i.id === item.id ? item : i), []);
    if (idea) idea = null;
    if (!was) { filters = { type: '', colour: '', season: '' }; if (view !== 'mirror') view = 'clothes'; }
    openDoors(); draw(!was); toast(was ? 'Changes saved.' : `Added “${item.name}”.`);
  });
  $('piece-remove').addEventListener('click', () => { const i = editing; dlg.close(); removeItems([i], `Removed “${i.name}”.`); });

  /* ---------- backup ---------- */
  const bdlg = $('backup');
  const count = () => { $('backup-count').textContent = `You have ${items.length} ${items.length === 1 ? 'piece' : 'pieces'} and ${looks.length} saved ${looks.length === 1 ? 'outfit' : 'outfits'}.`; };
  $('backup-open').addEventListener('click', () => { count(); $('backup-error').textContent = ''; bdlg.showModal(); });
  $('backup-save').addEventListener('click', () => {
    if (window.claude) { $('backup-error').textContent = 'This preview can’t save files. Backups work once the site is on its own address.'; return; }
    const d = new Date(), day = [d.getFullYear(), d.getMonth() + 1, d.getDate()].map(n => String(n).padStart(2, '0')).join('-');
    const a = document.createElement('a'), url = URL.createObjectURL(new Blob([Logic.makeBackup(items, looks)], { type: 'application/json' }));
    a.href = url; a.download = `wardrobe-backup-${day}.json`; document.body.append(a); a.click(); a.remove();
    setTimeout(() => URL.revokeObjectURL(url), 30000);
  });
  $('backup-file').addEventListener('change', async e => {
    const file = e.target.files[0]; e.target.value = ''; if (!file) return;
    $('backup-error').textContent = '';
    try {
      const d = Logic.readBackup(await file.text());
      if (!await keep(() => Store.restore(d))) { bdlg.close(); return; }
      const merge = (a, b) => [...a.filter(x => !b.some(y => y.id === x.id)), ...b];
      items = merge(items, d.items); looks = merge(looks, d.looks); outfit = []; editingLook = null; idea = null;
      bdlg.close(); openDoors(); draw(true); toast(`Restored ${d.items.length} ${d.items.length === 1 ? 'piece' : 'pieces'} and ${d.looks.length} ${d.looks.length === 1 ? 'outfit' : 'outfits'}.`);
    } catch (err) { $('backup-error').textContent = err.message; }
  });

  /* ---------- clicks ---------- */
  const actions = {
    add: () => openPiece(), samples: addSamples, surprise,
    'clear-samples': () => removeItems(items.filter(isSample), 'Removed the sample clothes.'),
    'clear-filters': () => { filters = { type: '', colour: '', season: '' }; draw(true); },
    'take-off': () => { outfit = []; editingLook = null; lookName = ''; draw(); },
    'keep-idea': async e => { if (await saveLook('', idea.outfit)) { e.disabled = true; e.textContent = 'Saved'; } },
    adjust: () => { outfit = idea.outfit; editingLook = null; lookName = ''; go('mirror'); }
  };
  inside.addEventListener('click', async e => {
    const b = e.target.closest('button'); if (!b) return;
    const d = b.dataset;
    if (d.do) actions[d.do](b);
    else if (d.go) go(d.go);
    else if (d.edit) openPiece(items.find(i => i.id === d.edit));
    else if (d.wear) { outfit = Logic.toggle(outfit, items.find(i => i.id === d.wear)); draw(); }
    else if (d.out || d.in) { outfit = Logic.shift(outfit, d.out || d.in, d.out ? 1 : -1); draw(); }
    else if (d.change) { const l = looks.find(x => x.id === d.change); editingLook = l; lookName = l.name; outfit = pieces(l); go('mirror'); }
    else if (d.drop) {
      const l = looks.find(x => x.id === d.drop);
      if (!await keep(() => Store.remove('looks', l.id))) return;
      looks = looks.filter(x => x !== l); if (editingLook?.id === l.id) editingLook = null; draw();
      toast(`Removed “${l.name}”.`, async () => { if (await keep(() => Store.put('looks', l))) { looks = [...looks, l]; draw(); } });
    }
  });
  inside.addEventListener('change', e => {
    const t = e.target;
    if (t.name === 'type' || t.id === 'colour' || t.id === 'season') { filters[t.name || t.id] = t.value; draw(); }
    if (t.name === 'occasion' || t.name === 'weather') ask[t.name] = t.value;
  });
  inside.addEventListener('input', e => { if (e.target.id === 'look-name') lookName = e.target.value; });
  inside.addEventListener('submit', async e => {
    e.preventDefault(); if (!outfit.length) return;
    if (await saveLook(lookName, outfit, editingLook)) { const t = $('toast').querySelector('span').textContent; outfit = []; editingLook = null; lookName = ''; go('looks'); toast(t); }
  });
  document.querySelectorAll('nav button').forEach(b => b.addEventListener('click', () => go(b.dataset.view)));
  $('open-doors').addEventListener('click', () => { openDoors(); inside.focus({ preventScroll: true }); });
  $('add').addEventListener('click', () => openPiece());
  document.querySelectorAll('[data-close]').forEach(b => b.addEventListener('click', () => b.closest('dialog').close()));

  /* A photo that fails to load (a dropped connection) gets two more tries. */
  document.addEventListener('error', e => {
    const t = e.target, n = Number(t.dataset?.tries || 0);
    if (t.tagName !== 'IMG' || n >= 2 || t.src.startsWith('data:')) return;
    t.dataset.tries = n + 1;
    const src = t.src.split('?')[0];
    setTimeout(() => { t.src = `${src}?try=${n + 1}`; }, 600 * (n + 1));
  }, true);

  /* ---------- start ---------- */
  (async () => {
    saving = await Store.open();
    try { [items, looks] = await Promise.all([Store.all('items'), Store.all('looks')]); } catch { saving = false; }
    let seen = [];
    try { seen = JSON.parse(localStorage.getItem('closet-seen')) || []; } catch {}
    const fresh = Logic.unseen(CLOSET, items, seen);
    if (fresh.length && await keep(() => Store.put('items', ...fresh))) items = [...items, ...fresh];
    try { localStorage.setItem('closet-seen', JSON.stringify([...new Set([...seen, ...CLOSET.map(c => c.id)])])); } catch {}
    draw(true);
    if (!saving) toast('This browser is blocking storage, so your clothes will be gone when you close the page.');
  })();
})();
