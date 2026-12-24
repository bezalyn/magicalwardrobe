# Working on Magical Wardrobe

## Preview first. Never go live without being asked.
The site is hosted on Cloudflare Workers (project `magicalwardrobe`, settings in `wrangler.jsonc`). `main` is the live site, https://magicalwardrobe.bezalynart.workers.dev. Every other branch gets its own preview address.

1. Never commit to, push to or merge into `main` unless the owner asks for it to go live in their latest message ("make it live", "publish it", "push to main"). Approval covers only the change they have just been shown.
2. For every change, start a new branch from the latest `main`, named after the change (such as `night-mode`). Use lowercase letters, digits and hyphens, and keep it under 28 characters. If the owner is still adjusting a change that isn't live yet, stay on its branch.
3. Run `node --test tests/logic.test.js`, then push the branch.
4. Wait for Cloudflare to finish, get the preview link from its check or comment on GitHub (usually `https://<branch>-magicalwardrobe.bezalynart.workers.dev`), and confirm it opens. Give the owner that link and say what changed. Say clearly that it is not live yet. If the push or the preview fails, say so and don't give a link.
5. When they ask for it to go live, merge that branch into `main`, push, and say it is live.

"Looks good" or "nice" is not a request to go live. Ask if unsure.

## The project
- Plain HTML, CSS and JavaScript with no build step. See `docs/design.md` for how it fits together.
- Clothes are saved in each visitor's browser (IndexedDB `magical-wardrobe`, stores `items` and `looks`). Pieces already saved must still load after any change, so keep the ids and field names, or convert the old data.
- The owner asked for her clothes to be part of the site: pictures in `photos/`, details in `js/closet.js`. Each piece is copied into a browser once, by id, so never reuse or rename an id.
- Edits, added pieces and saved outfits stay in that browser, separately for each address.
- The repo and site are public. Commit only photos the owner has asked to have on the site, with their metadata removed. Never commit a backup file.
