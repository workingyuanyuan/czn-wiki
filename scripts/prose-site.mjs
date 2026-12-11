// Site settings for scripts/prose-review.mjs (the prose ledger).
//
// - derived: locales a script writes from another. None here: each language's pages are written
//   from that language's own game text and templates.
// - skip(path, lang): text a page shows as its source gives it. This site shows the game client's
//   own text: card texts (blockquotes), passive texts (rows of level tables), card and passive
//   names (h3) and the names that link to pages. They are read from the page's own Markdown, so that the ledger
//   reads only the sentences and labels the site writes around them.

import { readFileSync, existsSync } from 'node:fs';

const docs = new URL('../src/content/docs/', import.meta.url);

/** The game's own strings on one page, from its Markdown source. */
function gameText(path) {
	const bare = path.replace(/^\/+|\/+$/g, '');
	const file = [`${bare}.md`, `${bare ? bare + '/' : ''}index.md`].map((f) => new URL(f, docs)).find((u) => existsSync(u));
	if (!file) return [];
	const body = readFileSync(file, 'utf8').replace(/^---\n[\s\S]*?\n---\n/, '');
	const plain = (s) => s.replace(/\\([\[\]*_`])/g, '$1').replace(/\[([^\]]*)\]\([^)]*\)/g, '$1').trim();
	const out = new Set();
	for (const line of body.split('\n')) {
		if (line.startsWith('> ')) out.add(plain(line.slice(2)));
		else if (line.startsWith('### ')) out.add(plain(line.slice(4)));
		else if (/^\| \d+ \| .* \|$/.test(line)) out.add(plain(line.replace(/^\| \d+ \| | \|$/g, '')));
		for (const m of line.matchAll(/\[([^\]]+)\]\([^)]*\)/g)) out.add(m[1]);
	}
	return [...out].filter((s) => s.length > 1);
}

export default {
	derived: [],
	skip(path) {
		return gameText(path);
	},
};
