# Rules for agents maintaining this site

An unofficial wiki for the game Chaos Zero Nightmare (卡厄思夢境 / 卡厄思梦境 / カオスゼロナイトメア / 카오스 제로 나이트메어; developer Super Creative, publisher Smilegate on STOVE; mainland China service run by Tencent), at `https://yuanaruru.com/czn-wiki/`. The rules in `../AGENTS.md` apply; this file holds what is specific to this site.

Read before the work: `SOURCES.md` before fetching a source or writing from one (what each allows, how to read it, what was checked); `pipeline/README.md` before running a pipeline script or changing a record. Who wrote and checked what goes in `reviews/work-log.md`; questions and test results in `tests/agent-eval/`.

## Decisions

By the owner (2026-12-10) unless marked `agent`; the owner may change an agent's default.

- Languages: English at the root, Traditional Chinese (`/zh-tw/`), Simplified Chinese (`/zh-cn/`), Japanese (`/ja/`) and Korean (`/ko/`). Names and game text in English, Traditional Chinese, Japanese and Korean come from the global client's text of that language (`text/en`, `zht`, `ja`, `ko`). The official Traditional Chinese name is 卡厄思夢境; 卡厄斯夢境 is an alias.
- Game text: card, Epiphany, potential and Memory Fragment set effect texts are shown as the client gives them in each language, filled with the card's own values by `pipeline/gametext.py`; a text it cannot fill is left out, never guessed. Help texts are not shown; their numbers go into our own tables, each checked against the table that holds it (owner, 2026-12-11). Simplified Chinese takes names, profile words, card and passive text from BWIKI, the mainland service's text as BWIKI gives it (owner, 2026-12-11). A mainland text is shown only where its percentages and cost match the global client's, since the pages state the global service (agent); otherwise none. Names BWIKI lacks come from `records/names-zh-cn.json`, each with its source.
- Sources: the global client's data tables, downloaded from the game's download server (`czn-live-down.game.playstove.com`) with the client's User-Agent at the build in `records/pins.json` (`pipeline/cdn.py`); files cited at that build, no copy committed, removed when Smilegate asks. Dates come only from official STOVE notices. Prydwen and Game8 are second witnesses, read one named page at a time; BWIKI gives the Simplified Chinese names and card text.
- Unreleased content stays out (agent). `records/released.json` holds every released combatant with the notice that dates it; the pipeline writes nothing for an id that is not there (fail closed).
- Service (agent): the global service. What differs on the mainland service (names, the order of releases) is stated where a reader needs it, never as a prediction.
- Community section 社群攻略 (owner, 2026-12-11): the combatant guides of two Bilibili series, 松鼠年糕鱼's 保姆级一图流 and 是Nathan鸭's 角色简评, the newest of each creator per combatant (agent). Names in claims are placeholders resolved from the client and BWIKI (`pipeline/community_terms.py`); the build keeps the names it used in `records/community-terms.json`, from which a clone without `cache/` builds the same pages (agent).
- Release dates (agent): a combatant's date is the update notice that adds it (title date, UTC); a combatant in the client that no update notice from 2025-11-12 adds is dated by the launch notice, 2025-10-22, kind `launch`. A combatant missing from the pinned build gets no page until a build that has it is pinned.
- A Simplified Chinese name with no mainland source stays as the English page writes it (`../AGENTS.md`, Languages).
- Time-limited content stays out (owner, 2026-12-11): events, check-ins, limited shops and packages, the season pass, compensation, collaborations, the rotations of Basin of Hyperspace and Full-Scale Offensive, rate-up reruns and the end of a rate-up. An update page lists only what an update notice adds for good: combatants, partners, Memory Fragment sets, Galactic Disaster story chapters, a season's Chaos and a mode's first opening.
- Seasons (agent): a season is a Galactic Disaster season, from the update notice that opens it (Chapter 0 included, so Season 5 opens 2026-09-30) to the next one; an update between two seasons belongs to the season that ended last. Season and chapter names come from the client (`chaos@title@disaster_s0N`, `story_map_chapter`).
- Something an update notice adds that the pinned build lacks is listed under the notice's English name, without a link, until a build that has it is pinned (owner, 2026-12-11).

## Look (approved 2026-12-10)

Restates the game's combatant Details screen and battle tooltips; the header comment of `src/styles/czn.css` lists the traits and holds the values. Read it before you change the skin, the header, the sidebar or motion.

- Deep blue starry header; pale grey-white panels; the current sidebar item a charcoal pill (white in the dark theme); orange rarity triangles before h2 and in the mark; card text in a dark translucent box under an orange rule in both themes; charcoal table heads over alternating rows. Light theme is the menu's grey-white, dark theme the violet night of battle.
- Fonts: Saira for display, Noto Sans with Noto Sans TC, SC, JP and KR for text (SIL OFL); every language's rule lists all four CJK cuts so mixed-script text never falls back to missing glyphs.
- Motion: stars drifting and twinkling, and a ring turning once every 20 s at constant speed (the official site's planet), masked to the sidebars only; off under reduced motion.
- Character art: the official site's portrait, trimmed, without overlay; the bottom fifth fades out where the canvas cuts the figure. A combatant the official site has no portrait for has no image.

## Commands

```
python3 -I pipeline/cdn.py <build> manifest | get <file> ...   # tables of a build into cache/cdn/
python3 -I pipeline/build_systems.py   # systems pages; this and the next two run before build_pages.py
python3 -I pipeline/build_updates.py   # update history by season from records/updates.json
python3 -I pipeline/build_enemies.py   # enemies by area
python3 -I pipeline/build_pages.py   # combatant and partner pages, indexes, home page, sidebar, in every language
python3 -I pipeline/build_story.py   # story chapters; what to run again after it: pipeline/README.md
python3 -I pipeline/build_trauma.py   # Trauma Code; what to run again after it: pipeline/README.md
python3 -I pipeline/build_community.py   # community section from records/community/ (pipeline/README.md)
pnpm build; pnpm preview             # build; serve dist/ with charset=utf-8
pnpm verify                          # the checks; must pass before a change is done
pnpm upstream                        # sources against the pages; upstream/README.md
node scripts/prose-review.mjs run    # after pnpm build: a reader (PROSE_READER) reads prose not yet in the ledger
```

## Content rules

- Pages live in `src/content/docs/` and its language folders. Addresses use the client's English name in lower case with hyphens: `combatants/renoa`.
- Written by script, never by hand: `combatants/`, `partners/`, `community/`, `updates/`, `systems/`, `enemies/`, `story/`, `trauma-code/` and the home page in every language.
- Partners (agent): a partner gets a page once an official notice names it (`records/partners.json`); its date is shown only where an update notice adds it.
- Every page has `aliases`; title and aliases are the same set in every language.
- Description limits: English 110, Chinese 70, Japanese 70, Korean 90 characters.
- No tier lists, team builds or ratings on fact pages.
- Screenshots go in `../preview/czn-wiki/`.
