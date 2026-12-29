// Run with node --test tests/community-index.test.mjs after generating the community pages.
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import test from 'node:test';
import { parse } from 'yaml';

const read = (path) => readFileSync(new URL('../src/' + path, import.meta.url), 'utf8');
const guides = JSON.parse(read('community-guides.json'));

for (const prefix of ['', 'zh-tw/', 'zh-cn/', 'ja/', 'ko/']) {
	test(`/${prefix}community/ counts shared videos once and links every subject`, () => {
		function page(slug) {
			const [, header, body] = read(`content/docs/${prefix}community/${slug}.md`).split(/^---$/m);
			return { ...parse(header), body };
		}

		const index = page('index');
		const rows = index.body.split('\n').filter((line) => line.startsWith('|'));
		const videos = new Set();
		const citations = new Map();
		for (const slug of guides) {
			for (const source of page(slug).sources) {
				videos.add(source.url);
				citations.set(JSON.stringify(source), source);
				assert.ok(rows.some((row) => row.includes(`](${source.url})`) && row.includes(`](/${prefix}community/${slug}/)`)),
					`missing ${slug} row for ${source.url}`);
			}
		}
		const counts = index.description.match(/\d+/g).map(Number);
		assert.deepEqual(counts, prefix ? [videos.size, guides.length] : [guides.length, videos.size]);
		assert.deepEqual(index.sources, [...citations.values()]);
	});
}
