# Working on Magical Wardrobe

## Preview first. Never go live without being asked.
The site is hosted on Cloudflare Pages. `main` is the live site. Every other branch gets its own preview address.

1. Never commit to, push to or merge into `main` unless the owner asks for it to go live in their latest message ("make it live", "publish it", "push to main"). Approval covers only the change they have just been shown.
2. For every change, start a new branch from the latest `main`, named after the change (such as `night-mode`). Use lowercase letters, digits and hyphens, and keep it under 28 characters. If the owner is still adjusting a change that isn't live yet, stay on its branch.
3. Run `node --test tests/logic.test.js`, then push the branch.
4. Give the owner the preview link, `https://<branch>.<project>.pages.dev`, and say what changed. Say clearly that it is not live yet. If the push fails, say so and don't give a link.
5. When they ask for it to go live, merge that branch into `main`, push, and say it is live.

"Looks good" or "nice" is not a request to go live. Ask if unsure.

## The project
- Plain HTML, CSS and JavaScript with no build step. See `docs/design.md` for how it fits together.
- Clothes are saved in each visitor's browser (IndexedDB `magical-wardrobe`, stores `items` and `looks`). Pieces already saved must still load after any change, so keep the ids and field names, or convert the old data.
- Each preview address has its own empty wardrobe. Real clothes appear only at the live address.
- Never commit photos of the owner's clothes or a backup file: the repo is public.
