// @ts-check
import { defineConfig } from 'astro/config';
import starlight from '@astrojs/starlight';
import sitemap from '@astrojs/sitemap';
import starlightLinksValidator from 'starlight-links-validator';
import { sitemapOptions } from './src/lib/sitemap.mjs';
import { ORIGIN, BASE, TITLE, DESCRIPTION } from './src/lib/site.mjs';
import { satteri } from '@astrojs/markdown-satteri';
import { hastBase, hastFootnotes } from './src/lib/hast-base.mjs';
import { existsSync, readFileSync } from 'node:fs';
import { anchorLabel } from './src/lib/anchor-label.mjs';

const has = (slug) =>
	[`${slug}.md`, `${slug}/index.md`].some((f) => existsSync(new URL(`./src/content/docs/${f}`, import.meta.url)));
const json = (file, fallback) => {
	const url = new URL(file, import.meta.url);
	return existsSync(url) ? JSON.parse(readFileSync(url, 'utf-8')) : fallback;
};
// Written by pipeline/build_pages.py: combatant slugs in release order.
const lists = json('./src/sidebar.json', { combatants: [] });
const trauma = json('./src/trauma-code.json', []);
// Written by pipeline/build_community.py: the combatants with a community guide page, in records/released.json order.
const guides = json('./src/community-guides.json', []);
// Each section generator writes its pages in sidebar order.
const enemies = json('./src/enemies.json', { areas: [], enemies: [] });
const systems = json('./src/systems.json', []);
const updates = json('./src/updates.json', []);
const story = json('./src/story.json', []);
/** Sidebar items for the slugs whose page exists; a group without pages is left out. */
const items = (slugs) => slugs.filter(has).map((slug) => ({ slug }));
const group = (label, translations, slugs, collapsed = false) => {
	const list = items(slugs);
	return list.length ? [{ label, translations, collapsed, items: list }] : [];
};

export default defineConfig({
	site: ORIGIN,
	base: BASE || undefined,
	trailingSlash: 'always',
	// Content links are written without the sub-path; this adds it in the HTML.
	// No smart quotes: story pages show the game's text with its own quote marks.
	markdown: { smartypants: false, processor: satteri({ hastPlugins: [hastBase, hastFootnotes] }) },
	integrations: [
		// Added here so that it takes options; Starlight then leaves its own copy out.
		sitemap(sitemapOptions()),
		starlight({
			tableOfContents: { minHeadingLevel: 2, maxHeadingLevel: 2 },
			title: TITLE,
			description: DESCRIPTION,
			defaultLocale: 'root',
			locales: {
				root: { label: 'English', lang: 'en' },
				'zh-tw': { label: '繁體中文', lang: 'zh-TW' },
				'zh-cn': { label: '简体中文', lang: 'zh-CN' },
				ja: { label: '日本語', lang: 'ja' },
				ko: { label: '한국어', lang: 'ko' },
			},
			sidebar: [
				...group(
					'Combatants',
					{ 'zh-TW': '戰鬥員', 'zh-CN': '战斗员', ja: '戦闘員', ko: '전투원' },
					['combatants', 'trauma-code', ...lists.combatants.map((s) => `combatants/${s}`),
						...trauma.map((s) => `trauma-code/${s}`)],
				),
				...group(
					'Partners',
					{ 'zh-TW': '夥伴', 'zh-CN': '伙伴', ja: 'パートナー', ko: '파트너' },
					['partners', ...(lists.partners ?? []).map((s) => `partners/${s}`)],
					true,
				),
				...group(
					'Enemies',
					{ 'zh-TW': '敵人', 'zh-CN': '敌人', ja: '敵', ko: '적' },
					['enemies', ...[...enemies.areas, ...enemies.enemies].map((s) => `enemies/${s}`)],
					true,
				),
				...group(
					'Systems',
					{ 'zh-TW': '系統', 'zh-CN': '系统', ja: 'システム', ko: '시스템' },
					['systems', ...systems.map((s) => `systems/${s}`)],
					true,
				),
				...group(
					'Update history',
					{ 'zh-TW': '更新紀錄', 'zh-CN': '更新记录', ja: 'アップデート履歴', ko: '업데이트 기록' },
					['updates', ...updates.map((s) => `updates/${s}`)],
					true,
				),
				...group(
					'Story',
					{ 'zh-TW': '劇情', 'zh-CN': '剧情', ja: 'ストーリー', ko: '스토리' },
					['story', ...story.map((s) => `story/${s}`)],
					true,
				),
				...group(
					'Community guides',
					{ 'zh-TW': '社群攻略', 'zh-CN': '社群攻略', ja: 'コミュニティ攻略', ko: '커뮤니티 공략' },
					['community', ...guides.map((s) => `community/${s}`)],
					true,
				),
			],
			customCss: [
				'@fontsource-variable/saira/standard.css',
				'@fontsource-variable/noto-sans/standard.css',
				'@fontsource/noto-sans-tc/400.css',
				'@fontsource/noto-sans-tc/700.css',
				'@fontsource/noto-sans-sc/400.css',
				'@fontsource/noto-sans-sc/700.css',
				'@fontsource/noto-sans-jp/400.css',
				'@fontsource/noto-sans-jp/700.css',
				'@fontsource/noto-sans-kr/400.css',
				'@fontsource/noto-sans-kr/700.css',
				'./src/styles/czn.css',
			],
			components: {
				// Three overrides: the site name with its links, the answer above the body with the page notes after it, and the theme buttons.
				SiteTitle: './src/components/SiteTitle.astro',
				MarkdownContent: './src/components/MarkdownContent.astro',
				ThemeSelect: './src/components/ThemeSelect.astro',
			},
			routeMiddleware: './src/routeData.ts',
			credits: false,
			pagination: false,
			expressiveCode: {
				themes: ['night-owl', 'github-light'],
				// `patch` gets diff colours but keeps the literal +/- in the page text.
				// The `diff` language is not used: Expressive Code draws its +/- with CSS,
				// so an agent reading the HTML would not see which lines were added or removed.
				shiki: { langAlias: { patch: 'diff' } },
				styleOverrides: { borderRadius: '0', borderWidth: '1px', frames: { shadowColor: 'transparent' } },
			},
			plugins: [
				starlightLinksValidator({
					exclude: ['/**/*.md', '/*.md', '/llms.txt', '/**/llms.txt', '/index.json', '/**/index.json', '/**/art/**'],
				}),
			],
		}),
		// After Starlight: moves the heading anchor's hidden label to aria-label.
		anchorLabel(),
	],
});
