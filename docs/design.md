# Magical Wardrobe: design

**Why:** a digital closet for your own clothes, so you can see what you own and get help deciding what to wear.

**Goals:** add pieces with a photo, filter by type, colour and season; build and save outfits; "Surprise me" suggestions by occasion and weather; works well on a phone.
**Not in this version:** accounts, syncing between devices, shopping, live weather.
**Must not happen:** photos added in the app ending up in the public repo; losing clothes without a way back (undo, backup file).

## Approaches considered
- **Plain HTML, CSS and JS (chosen):** no build step, Cloudflare serves the repo as it is.
- Framework (React/Vite): needs a build pipeline for a small app.
- Backend with accounts: gives syncing, but costs money and holds private photos.

## Parts
- `js/logic.js`: pure rules (filtering, suggestions, backup checks). Tested by `node --test`.
- `js/closet.js`, `photos/`: the clothes that come with the site, added once to each browser.
- `js/store.js`: saves to IndexedDB, falls back to memory with a warning.
- `js/art.js`: drawn garments and hangers.
- `js/avatar.js`, `js/models.js`, `models/`: the 3D avatar and clothes. See `docs/avatar.md`.
- `js/app.js`: the screens.

## Rules
- Clothes types: top, bottom, dress, outerwear, shoes, accessory. Clothes can be layered in any order: up to 3 of each type, 1 pair of shoes, 3 accessories. The order of an outfit's pieces is the order of its layers, innermost first.
- No season or occasion ticked means "any".
- Suggestions prefer matching pieces, and say so when they had to use something else.
- Photos are shrunk to 900px before saving. A photo is optional: a drawing in the chosen colour stands in.
- Deleting a piece keeps saved outfits, minus that piece. Deletes can be undone.
- Restoring a backup adds to what is there and never deletes.

## Look
Clean and minimal, related to the owner's portfolio: white page, near-black IBM Plex Mono, hairlines, one blue (#1f3fd6) for what's selected or focused. The clothes are the only colour. The opening doors are the one bit of magic.
