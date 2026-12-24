/* Keeps clothes and outfits in this browser (IndexedDB). Falls back to memory when storage is blocked. */
const Store = (() => {
  let db = null;
  const done = r => new Promise((ok, no) => { r.onsuccess = () => ok(r.result); r.onerror = () => no(r.error); });
  async function open() {
    try {
      const r = indexedDB.open('magical-wardrobe', 1);
      r.onupgradeneeded = () => { r.result.createObjectStore('items', { keyPath: 'id' }); r.result.createObjectStore('looks', { keyPath: 'id' }); };
      db = await done(r);
      try { navigator.storage?.persist?.().catch(() => {}); } catch {}
      return true;
    } catch { db = null; return false; }
  }
  const all = async name => db ? done(db.transaction(name).objectStore(name).getAll()) : [];
  /* Writes everything in one go, so a failure leaves nothing half saved. */
  function write(change) {
    if (!db) return Promise.resolve();
    return new Promise((ok, no) => {
      const t = db.transaction(['items', 'looks'], 'readwrite');
      t.oncomplete = () => ok(); t.onerror = t.onabort = () => no(t.error);
      change({ items: t.objectStore('items'), looks: t.objectStore('looks') });
    });
  }
  return {
    open, all,
    put: (name, ...rows) => write(s => rows.forEach(r => s[name].put(r))),
    remove: (name, ...ids) => write(s => ids.forEach(i => s[name].delete(i))),
    restore: d => write(s => { d.items.forEach(i => s.items.put(i)); d.looks.forEach(l => s.looks.put(l)); })
  };
})();
