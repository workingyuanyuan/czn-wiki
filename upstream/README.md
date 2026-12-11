# Following the sources

`pnpm upstream` (`scripts/upstream.mjs`) compares the sources with what the pages were written from and changes no page. Exit 0: no difference; 1: differences, one line each; 2: the comparison could not be made. `pnpm upstream --write` records the posts seen in `upstream/manifest.json`.

## What each line means and what to do

- `notice: <id>`: an update notice on the English Update Notice board (`https://page.onstove.com/chaoszeronightmare/en/view/<id>`) that no page cites and the manifest does not know. Read it. For each new combatant or partner ("New Combatant [Name]", "New Partner [Name]", "New Seasonal …"), find the build that holds it (a new build folder can only be read from a device's `patch-meta.json`; see `SOURCES.md`), pin it in `records/pins.json`, fetch the tables (`pipeline/README.md`) and add the id to `records/released.json` or `records/partners.json` with the notice, its title date and its kind. Card changes in the notice ("improved", "adjusted") need the new build too. Then `pnpm upstream --write`.
- `note: <id>`: a post on the event board (rescue announcements). It changes nothing by itself; `--write` records it.
- `gone: <id>`: a cited notice no longer answers. Find the same notice under its new id on the same board and replace the URL in every language.
- `build: <n>`: the pinned build's manifest no longer answers. Pin the build that replaced it and rebuild every page.
- `community: <slug>`: a combatant released after the newest guide of the community section, and no guide is about it: a new season landed. Look for its guides where the players publish (`pnpm scout watch`, `pnpm scout search`, `../COMMUNITY.md`) and add those found as records in `records/community/`; where none exists yet, hold the line in `upstream/held.json` with the reason.
- `art: <slug>`: an official portrait no longer answers. Find its new address on the official site or remove the entry from `records/art.json` and the image.

## After updating

`python3 -I pipeline/build_pages.py`, `pnpm build`, `node scripts/prose-review.mjs run`, `pnpm verify`, then `pnpm upstream` exits 0.
