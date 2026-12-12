// Compares the sources of this site with what its pages were written from.
// upstream/README.md says what is watched, what each line of the report means and how to
// update the pages.
//
//   pnpm upstream            report. Exit 0: no difference. 1: differences. 2: the check could not be made
//   pnpm upstream --write    also record the notices seen that no page cites in upstream/manifest.json (exit 0 whatever it reports)
//
// A line whose `kind: id` is a key of upstream/held.json is printed as `held: <line> — <reason>`,
// does not count as a difference, and --write does not record its notice. A key whose line is no
// longer reported prints as `note: held, not reported: <key>`.
//
// upstream/manifest.json maps each post seen to its board (`update` or `rescue`), in the form the
// daily watch reads (`notices` keyed by id; ../site-watch-classify.mjs, manifestIds).
//
// A line names only a notice id, a slug or a file: never a title, which can name a combatant
// that is not released (AGENTS.md, Decisions).
//
// Watched:
//   1. The English Update Notice board of the official STOVE community (board 142421): a notice
//      that no page cites and the manifest does not know (`notice`). A new update can add
//      combatants and partners or change cards.
//   2. The English event board (139241), where each rate-up rescue is announced: a post the
//      manifest does not know is a note (`note: rescue`).
//   3. Every notice a page cites still answers (`gone`).
//   4. The pinned client build's manifest still answers (`build`).
//   5. Every image of records/art.json still answers (`art`).
//   6. The community section has a guide for each combatant released after its newest guide (`community`).
//   7. An update notice whose additions the pinned build lacks (records/updates.json `unlinked`):
//      `unpinned`, until a build that has them is pinned and the pages link them.

import { readFileSync, writeFileSync, readdirSync, existsSync, mkdirSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const ROOT = fileURLToPath(new URL('..', import.meta.url));
const DOCS = join(ROOT, 'src/content/docs');
const MANIFEST = join(ROOT, 'upstream/manifest.json');
const HELD = join(ROOT, 'upstream/held.json');
const write = process.argv.includes('--write');

const API = 'https://api.onstove.com/cwms/v3.0';
const UPDATE_BOARD = '142421';
const RESCUE_BOARD = '139241';
const VIEW = /^https:\/\/page\.onstove\.com\/chaoszeronightmare\/en\/view\/(\d+)$/;

const json = (path, fallback) => (existsSync(path) ? JSON.parse(readFileSync(path, 'utf8')) : fallback);

class NotMade extends Error {}

async function fetchOk(url, init = {}) {
	let last;
	for (let attempt = 0; attempt < 2; attempt++) {
		try {
			const res = await fetch(url, { ...init, headers: { 'User-Agent': 'docs-site-upstream-check', ...(init.headers || {}) }, signal: AbortSignal.timeout(60_000) });
			return res;
		} catch (e) {
			last = e;
		}
	}
	throw new NotMade(`${url}: ${last?.message}`);
}

async function getJson(url) {
	const res = await fetchOk(url);
	if (!res.ok) throw new NotMade(`${url} answered ${res.status}`);
	return res.json();
}

async function board(id) {
	const data = await getJson(`${API}/article_group/BOARD/${id}/article/list?content_yn=N&summary_yn=N&sort_type_code=LATEST&translation_yn=N&page=1&size=30`);
	if (data.code !== 0 || !Array.isArray(data.value?.list)) throw new NotMade(`board ${id}: unexpected answer`);
	return data.value.list.map((a) => String(a.article_id));
}

/** Every URL the pages cite, from their frontmatter. */
function citedUrls() {
	const out = new Set();
	const walk = (dir) => {
		for (const e of readdirSync(dir, { withFileTypes: true })) {
			const p = join(dir, e.name);
			if (e.isDirectory()) walk(p);
			else if (e.name.endsWith('.md')) for (const m of readFileSync(p, 'utf8').matchAll(/^\s+url: (\S+)$/gm)) out.add(m[1]);
		}
	};
	walk(DOCS);
	return out;
}

async function main() {
	const manifest = json(MANIFEST, { notices: {} });
	const known = (id) => Object.hasOwn(manifest.notices, id);
	const held = json(HELD, {});
	const cited = citedUrls();
	const citedNotices = new Set([...cited].map((u) => VIEW.exec(u)?.[1]).filter(Boolean));
	const lines = [];

	// 1, 2. New posts.
	const updates = await board(UPDATE_BOARD);
	for (const id of updates) if (!citedNotices.has(id) && !known(id)) lines.push({ kind: 'notice', id, diff: true });
	const rescue = await board(RESCUE_BOARD);
	for (const id of rescue) if (!citedNotices.has(id) && !known(id)) lines.push({ kind: 'note: rescue', id, diff: false });

	// 3. Cited notices still answer.
	for (const id of citedNotices) {
		const data = await getJson(`${API}/article?article_id=${id}&translation_yn=N&request_id=CM`);
		if (data.code !== 0 || !data.value?.content) lines.push({ kind: 'gone', id, diff: true });
	}

	// 4. The pinned build.
	const pins = json(join(ROOT, 'records/pins.json'));
	const head = await fetchOk(`${pins.host}${pins.build}/main/manifest.ssra.zst`, { method: 'HEAD', headers: { 'User-Agent': 'Yuna WebSocket/0.1 Supercreative inc.' } });
	if (!head.ok) lines.push({ kind: 'build', id: String(pins.build_number), diff: true });

	// 5. Art.
	const art = json(join(ROOT, 'records/art.json'));
	const released = json(join(ROOT, 'records/released.json')).combatants;
	for (const [id, url] of Object.entries(art.combatants)) {
		const res = await fetchOk(url, { method: 'HEAD' });
		if (!res.ok) lines.push({ kind: 'art', id: released[id]?.slug ?? id, diff: true });
	}

	// 6. The community section (../COMMUNITY.md): a combatant released after the newest guide taken
	// means a new season landed; its guides are looked for where the players publish.
	const sources = json(join(ROOT, 'records/community/sources.json'), { sources: [] }).sources;
	const newest = sources.map((x) => x.published).sort().at(-1);
	const covered = new Set(sources.map((x) => String(x.subject)));
	if (newest) {
		for (const [id, r] of Object.entries(released)) {
			if (r.date && r.date > newest && !covered.has(id)) lines.push({ kind: 'community', id: r.slug, diff: true });
		}
	}

	// 7. Additions the pinned build lacks.
	for (const u of json(join(ROOT, 'records/updates.json')).updates) {
		const id = VIEW.exec(u.notice?.url ?? '')?.[1];
		if (id && u.unlinked?.length) lines.push({ kind: 'unpinned', id, diff: true });
	}

	let diffs = 0;
	for (const l of lines) {
		const key = `${l.kind}: ${l.id}`;
		if (held[key]) console.log(`held: ${key} — ${held[key]}`);
		else {
			console.log(key);
			if (l.diff) diffs++;
		}
	}
	const reported = new Set(lines.map((l) => `${l.kind}: ${l.id}`));
	for (const key of Object.keys(held)) if (!reported.has(key)) console.log(`note: held, not reported: ${key}`);
	if (write) {
		// A cited post is not recorded: it prints no line, so the watch would take it for a post that
		// arrived during the run (site-watch-classify.mjs, manifestNew).
		for (const id of updates) if (!citedNotices.has(id) && !held[`notice: ${id}`]) manifest.notices[id] ??= 'update';
		for (const id of rescue) if (!citedNotices.has(id)) manifest.notices[id] ??= 'rescue';
		mkdirSync(dirname(MANIFEST), { recursive: true });
		writeFileSync(MANIFEST, JSON.stringify(manifest, null, '\t') + '\n');
		process.exit(0);
	}
	process.exit(diffs ? 1 : 0);
}

main().catch((e) => {
	console.error(`upstream: the comparison could not be made: ${e.message}`);
	process.exit(2);
});
