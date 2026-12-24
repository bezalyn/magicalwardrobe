# Magical Wardrobe

A digital closet for your own clothes. Add your pieces, put outfits together, or let the wardrobe surprise you.

The clothes in `photos/` and `js/closet.js` come with the site and are public. Pieces you add in the app, edits and saved outfits stay in your browser on the device you use. Use **Backup** in the app to save a copy or move to another device.

## Previews and going live
Hosted on Cloudflare Workers, with no build command. `wrangler.jsonc` holds the settings and `.assetsignore` lists files that stay off the site.

- `main` is the live site: https://magicalwardrobe.bezalynart.workers.dev
- Every other branch gets its own preview address, usually `https://<branch>-magicalwardrobe.bezalynart.workers.dev`.
- Changes go to a branch first and are merged into `main` only when the owner asks. `CLAUDE.md` tells Claude to work this way.

## Work on it
There is nothing to install or build. Open `index.html` in a browser. Run the tests with `node --test tests/logic.test.js`.

Font: IBM Plex Mono, under the SIL Open Font License.
