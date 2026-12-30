# Work log

Who wrote and checked what. Newest first.

## 2026-12-29: guide watch, one news video declined

- Claude Opus 5.6 read the title, tags and comments of BV1shy6zJEdQ (Veacle今天喝咖啡了吗), a reading of the 11/25 developer note; it has no description and no pinned comment. It is declined in `records/community/seen.json`. No claim was written, no page changed, and the video was not watched.

## 2026-12-25: guide watch, two Ethea guides held

- Claude Opus 5.6 read the descriptions, the creators' comments and the pinned charts of BV1rUUDzpEkt (是Nathan鸭) and BV1jLUUzTEFZ (松鼠年糕鱼). Both are guides to Ethea, whom the 12/23 notice adds. The English text of build 166 has no Ethea and no Tonya, so both guides are held in `records/community/seen.json`, as the Dahlia guide is. No claim was written, no page changed, and the videos were not watched.

## 2026-12-23: Damage formula

- Written by a cloud session (Claude): `pipeline/combat.py`, `systems/combat` in five languages, its row in the system index and link on the home page, a line in `llms.txt`. The rows and links were put in by a one-off script in the form `build_systems.py` and `build_pages.py` write, since the download server was not reachable.
- Sources: a player wiki's published tests with numbers from the screen, two guides, a post that reads the client's constants, GameWith's copy of an update notice. What each gives, what disagrees and what was left out is in `SOURCES.md` ("Damage formula").
- Recomputed: ten hits on one enemy fit one multiplier (constant × enemy defense) with decimals cut; the five sums of card percentages come within 1 point of the screen. `pipeline/combat.py` stops when one no longer fits.
- Prose: the session that wrote the page read its new units itself by the rubric.
- A second Claude session opened every source again (through a fetch tool) and recomputed every number with its own script. Corrected: potentials' card upgrades are their own factor, not part of the sum (two cards of the 2026-11 test, build 166); the worked example uses only the measured product, not 0.35 × 0.383; the product is per enemy; the evidence for Ballista and Agony.
- That session read the changed prose itself; no hit after the 2026-04-08 update and no official formula was found.
- Not checked: the client's `stat_formula` table at build 166, a hit in the game after the 2026-04-08 update, the official notices of 2026-02-04 and 2026-04-08 (their pages did not load).

## 2026-12-23: Controls

- Written by a cloud session: `pipeline/controls.py`, `systems/controls` in five languages, its row in the system index and link on the home page, the pointer in `llms.txt`. The page scripts could not run there (no cache, the download server not reachable), so the rows and links were put in by a one-off script in the form `build_systems.py` and `build_pages.py` write; the next full run should change nothing but dates.
- Sources: update notices read in a browser, whole passages on keys only; a player's screens of the Keybinds tab and of a battle; four guide sites. What each gives, what disagrees and what was left out is in `SOURCES.md` ("Controls").
- Every key cell was compared once more with its notice or screen by the same session. No second reader has checked the page.
- Prose: the session that wrote the page read the 264 new units itself by the rubric; one Japanese sentence was reworded before the pass, none flagged.
- Community pages are unchanged: their guides advise on decks and equipment and give no order of keys. `tests/agent-eval/questions.json` does not exist, so no questions were added.
- Not checked: the client's `keyboard_list` table, a screen of the PC client after 2026-09-30, the keys on the mainland service.
- Second reading by a second Claude session, which wrote none of the page: every key cell, condition and footnote against its notice, screen or guide, opened again. No key was wrong. Nothing after 2026-09-30 confirms or contradicts E, K, A, S or F1 to F3.
- Changed after it: each key has the date it was seen, in the tables, the description, the system index and `llms.txt`; an Ego Skill takes Enter after F1 to F3, and the number keys do not pick in a choice of cards (both as of 2026-05-28); an Ego Skill can be used again after a Breakdown; the mobile client lacks the Keybinds tab, not every shortcut; three phrases in Simplified Chinese.
## 2026-12-23: daily watch, the Season 6 notice held

- Claude Opus 5.6 read the 12/23 update notice (14690654) and held it: build 166 lacks the names of Season 6 in all four client languages, and `pipeline/build_updates.py` stops on a trial record of the season. No page changed. `SOURCES.md` lists what the notice adds and which pages to recheck once a build with Season 6 is pinned.
- `build_systems.py`, `build_updates.py` and `build_pages.py` on a scratch copy, with the tables of build 166 and BWIKI read again, gave the committed pages and sidebar files (2,017 files compared) apart from `lastVerified`.
- Second reader, attended (Claude Opus 5.6, which wrote none of the above): read the whole notice again through the STOVE API (updated 12/23 02:41) and compared every name, count and date of the summary: all correct. The hold stands: the four client texts of build 166 lack the Season 6 keys and names, and a trial record stops `build_updates.py`. Added to `SOURCES.md` what the summary left out that touches existing pages.
- Season 5's end date, 2026-12-23, added by the same reader: `ended` in `records/updates.json`, then `build_updates.py`; the Season 5 page and the update index changed in five languages. The 10/21 notice that both pages cite ends the season's Supply Store on 12/23/2026 before maintenance, and the 12/23 notice confirms the end of the season. Of the other update pages only `lastVerified` would have moved, so they stay as they were.

## 2026-12-22: Level EXP and Promotion costs, second review

- Claude Opus 5.6, which wrote none of the section, recomputed every table of the page in five languages from build 166 with a script of its own: EXP bands, awakening levels, items, five promotion gates with their mission entry conditions, and the prices and materials of all 40 combatants and 42 partners. The Simplified Chinese item names match BWIKI Item/data revision 24262 by ID and icon, fetched again.
- Changed after the merge: `roster-levels` (stats per level) and `captain-promotion-rewards` cover other parts of the same subject, so the page has a title of its own and the three link each other. The former titles stay as aliases. The answer line gives the totals.
- A second Claude Opus 5.6, which wrote none of the changes, recomputed the totals of the answer line and compared the page with the Captain and growth pages; no fact differs.
- Not checked: an awakening rank in the game, and the Units that leveling itself takes.

## 2026-12-22: Trauma Code, second review

- Claude Opus 5.6, which wrote none of the section, recomputed the six chapters in five languages from build 166 with a script of its own: 500 episode, ending and battle rows with their entry conditions, 87 battle objectives and 330 reward cells. No difference. The hints that contradict the choices (Luke #03, Narja #05 and #06) were confirmed in the tables, and the unlock terms in the notices of January 14, April 29 and October 21.
- Changed: the Simplified Chinese item names come from BWIKI, 18 of 19 matched by item ID and icon; the page text already said 水晶 where its table said Crystals.
- A second Claude Opus 5.6, which wrote none of the changes, matched the item names with IDs and icons again; no name was wrong.
- Not checked: a campaign played in the game.

## 2026-12-22: story chapters, second review

- Claude Opus 5.6, which wrote none of the section, recomputed the 21 chapters in five languages from build 166 with a script of its own: 1,385 episode rows, 2,980 combatant links, 65 Chaos missions, titles, dates and notices. No difference. The prerequisites of the 21 chapters were compared with the tables by eye, in English.
- Changed after the merge with the enemy pages: the Chaos mission tables link the area pages and use their names, so that Simplified Chinese has one name for an area. The merge keeps `AGENTS.md` as it is on main.
- With Enemies and Story the header has seven section links, and the language menu left the window by up to 22 px in English and 8 px in Japanese. Narrowed the links below 98rem and measured the header in Chromium in five languages at every eighth pixel from 1,152 to 1,936.
- A second Claude Opus 5.6, which wrote none of the changes, reviewed them: the 65 mission links are right by table ID. It found the header overflow.
- Not checked: the chapters in the game itself.

## 2026-12-22: Chaos enemies, second review

- Claude Opus 5.6, which wrote none of the section, recomputed all 925 pages from build 166 tables with a script of its own that imports nothing from `pipeline/`: 2,060 area rows, 1,790 phase rows with 3,330 actions, 145 monster card and cost pairs, 4,350 name cells, grades, Tenacity and the file set. No difference. The tables were downloaded again from the content server. Four log entries that the client hides (Via twice, Hunger of Loss, Suppressed Servant) stay out. All 701 Simplified Chinese names match the 46 cited BWIKI revisions, fetched again.
- Changed after the merge with the exploration, equipment and Captain pages: `pipeline/enemy_names.py` gives the enemy, system and update pages the same Simplified Chinese name for an area, an enemy and a Monster Card (the community pages still show area names in English, except in a creator's own words); the monster and boss tables of the ten Star Memory pages link the enemy pages and the area pages link back. The sidebar lists the ten areas and, on an enemy's page, that enemy, because the whole roster with the longer Systems group pushed the answer past 5,000 characters.
- A second Claude Opus 5.6, which wrote none of the changes, reviewed them: 2,065 links by table ID and 692 names by ID had no error. It found the area name in the Captain pages, a wrong comment and an undated source, now corrected.
- Not checked: the game itself, and names BWIKI has no page for, which stay in English.

## 2026-12-20: leveling and promotions

Codex wrote the systems generator extension and five localized growth pages, checked the April 29 STOVE notice, and reviewed 189 prose units across the initial build and revisions. Independent GPT-6.2 Sol readers checked all 40 combatants and 42 partners, the EXP rows by rarity, every promotion cost, all 25 localized mission entries, and the 43 BWIKI item names against the rendered catalog. Prydwen provided a second check on one combatant promotion and the partner cap. The final tables separate mission entry from promotion requirements and distinguish leveling EXP from Sortie score. The local Firefox check covered all five pages at 390, 1440, 1920 and 2560 pixels. No live deployment.

## 2026-12-20: Trauma Code

- Codex generated one index and six campaign pages in each of five languages. Added links from home and combatant profiles and checked phone and desktop layouts locally in Chromium and Firefox. The narrow header uses the same spacing as the enemy and story changes.
- Independent readers checked the English STOVE update notices, BWIKI name coverage and the build 166 tables. Compared 500 localized episode, ending and battle rows, all 87 battle objectives and 240 localized item rows. Verified each combatant link and all five home pages. Luke's token choice and Narja's two reversed map hints are qualified in the page notes. Synchronization requires collecting all battle mission rewards.
- Codex read 221 prose units, with zero remaining after the last build. The unreleased-name scan also matches a shopkeeper in the shop name, so the purchase location uses the city and a link to the notice. `pnpm verify` passed on 690 pages. `pnpm upstream` reported the existing rescue note and held update 14659038.

## 2026-12-20: story chapters

- Codex generated the story index and 21 chapters per language from build 166 and the existing update records. Independent readers checked the July revision against STOVE, searched BWIKI for title mappings, and compared the five languages with the cached tables. No story dialogue or synopsis was published.
- The independent comparison covered 105 chapter titles, dates and index entries, 1,385 episode rows, 115 prerequisites, 65 Chaos mission entries and 80 links from season pages. It found Korean particle errors and 12 extra speaker matches in three replay variants. The generator now uses the Korean topic helper and both scene groups. A second raw-table comparison checked the final 277 named episodes and 596 speaker links in each language. Build 166 leaves the Season 5 Chapter 3 episode names unresolved.
- Codex read 189 prose units across four passes. Local Chromium and Firefox layout checks covered five languages at phone and desktop widths. `pnpm verify` passed for 765 pages and `pnpm upstream` reported the existing rescue note and held update 14659038.

## 2026-12-19 — Chaos enemies

- Codex wrote the enemy generator, integrated the section, and generated 174 enemy profiles, ten area lists and the index in each of five languages. An independent Sol reader checked the area releases against five STOVE notices and compared all 925 pages with build 166 by script (2,060 area rows, 3,330 phase/action pairs and 145 monster card/cost pairs across the languages). The check separates the two variants of each shared name.
- A second Sol reader matched BWIKI names. Codex independently checked all 701 names against the 46 cited revisions and rechecked the five languages including the final Simplified Chinese area names. No new story text, descriptions of moves, weakness attributes or encounter probabilities were used.
- A third Sol reader reviewed the code. Codex and the three readers reviewed 693 prose units including existing sentences whose masked names changed. Six flags concerned two community claims. Removed the clauses about what the Rei and Tressa guides skipped, keeping the advice and its attribution in all five languages. All 11 revised units passed the second read.
- Checked the local build in Chromium and Firefox, including 390, 1,152, 1,920 and 2,560 px in each language. Adjusted header spacing to keep the language control and unofficial label visible. Outside the enemy section the sidebar links its areas, keeping the answers to the English Blazebell and Rossweisse guides within 5,000 characters.

## 2026-12-20: Review of the five system changes

- Five independent reviewers each checked one change against build 166. Corrections included diner modes, purchased Potential limits, Prayer prerequisites, Divine Epiphany weights, crafting currency and reward filters. Two flags on the Rei guide were checked against the attributed farming recommendation.
- The exploration review checked 1,220 localized equipment and card-copy filter occurrences. A missing label for one equipment filter leaves the outcome generic in all five languages. A rendering check compared the range markers in 85 detail pages with their Markdown twins and checked for strikethrough and joined choice numbers.

## 2026-12-20: Exploration and permanent modes

- Claude Opus drafted the exploration generators. GPT-6.2 Sol checked all 360 event names and point values and 1,518 result branches against raw tables, including 77 explicit battle starts, 320 fixed credit outcomes and 93 fixed HP outcomes, then checked selected gates for Battle Missions, Manifestation, Codex merges, Tower and Save Data. Codex integrated the generators and checked index reachability.
- Three GPT-6.2 Sol readers read 2,561 units. The three flags describe the Heidemarie player's reason for recommending the builds in the original video and were accepted after checking the full sentences. The five localized landing pages passed local Firefox layout checks from 390 to 2560 pixels.

## 2026-12-20: Equipment, battle and fragment crafting

- Claude Opus drafted eight generators. GPT-6.2 Sol checked the two equipment logs, all 83 cards, Divine Epiphany eligibility, battle values and 40 preset groups and revised the joins and qualifiers. Codex integrated the generators and verified the output against the system index. Local Firefox layout checks cover the five landing pages at widths from 390 to 2560 pixels.
- Three GPT-6.2 Sol readers read 2,026 units. Two flags on the Rei community guide describe the original creator’s recommendation and were accepted after checking the surrounding table.

## 2026-12-20: Captain levels, missions and rewards

- Claude Opus drafted the Captain generators. GPT-6.2 Sol checked build 166 and revised Simulation costs, Prayer research, contradictory gates, Aether Cells and recruitment timing. Codex integrated the five editions and checked the generated indexes. Neither unlock conflict was tested in a live game.
- GPT-6.2 Sol reviewed 1,581 units across three readers. Codex reviewed eight edited units, checked the 72-hour reassignment warning in all four client languages and split long level tables after extraction tests. Local Firefox checks cover the five landing pages at 390, 1440, 1920 and 2560 pixels.

## 2026-12-20: Affinity, Ark City and the Archive

- Claude Opus drafted seven Affinity and Ark City page generators. Codex integrated them, wrote the Archive, matched 33 item names, added the set rewards, café amounts and story gates and fixed research and Excursion conditions.
- GPT-6.2 Sol independently reviewed the Archive and the 35 Affinity and city pages against build 166. The city review checked the original 29 Chinese item names. The ID and icon match also ran for the four added shop names. The generator checks all 40 counseling sets and the four localized dish effects per dish.
- GPT-6.2 Sol read 713 units for the Archive change and 917 on the second pass. Codex reviewed the follow-up edits. Two flags on the Rei community guide referred to the player's original chart. Local Firefox layout checks cover the two landing pages in all five languages.

## 2026-12-20: Combatant and partner growth

- Claude Opus drafted the roster generators and compared the previous output with new profiles and card text. Codex reviewed the changes, removed unconfirmed substitutions and duplicate promotion cost tables, checked percentages across the four client languages and added the Tenebria discrepancy. The new indexes cover classes, factions, attributes, birthdays, Mental Breakdown names, Team Talents, levels, potentials, Ego Manifestation and partner growth.
- Three GPT-6.2 Sol readers reviewed 1,800 prose units. Codex revised the flagged text and read the 30 follow-up units. Checks used the local build and the pinned client tables.

## 2026-12-12: the daily watch for this site

- Written by a cloud session (Claude Opus 5.5): `upstream/unattended.json`, so that the daily watch (`../WATCH.md`) runs the upstream stage here. `upstream/manifest.json` now maps each post id to its board (`update`, `rescue`), the form `site-watch-classify.mjs` reads: with the two string lists, its check for posts recorded during a run read every notice as one id and would have stopped each run. The rescue note is now `note: rescue: <id>`, so the classifier reads its id.
- `scripts/upstream.mjs`: a new line `unpinned: <id>` for an update notice whose additions the pinned build lacks (`unlinked` in `records/updates.json`), and `note: held, not reported` for a stale held entry. The held entry `notice: 14659038` was stale (the update pages cite that notice since 2026-12-11, so it was no longer reported); it is now held as `unpinned: 14659038`.
- Left out: `autoKinds` is empty, since whether `page.onstove.com` answers 404 for a gone notice could not be checked from the cloud session (the host is not reachable there); nor could the STOVE API or the download server be read, so no later build was looked for and Dahlia and Edelyn stay unlinked.
- Checked with a mocked fetch (new, held and stale lines; `--write`) and against `site-watch-classify.mjs` (`manifestIds`, `manifestNew`, `manifestDrop`, `parseReport` and `pinViolations` on a build bump and a host change). No page changed.
- Checked by a separate cloud session (Claude Opus 5.5): a code review against `../WATCH.md` and the unattended files of zzz, nte, endfield, wuwa and azur-promilia. The manifest holds the same 49 ids as before (19 `update`, 30 `rescue`). `scripts/upstream.mjs` ran with a stubbed fetch through ten cases (clean, new notice, new rescue post, gone notice, missing build, failed fetch with and without `--write`, stale and removed held entry): exits 0, 1 and 2 as the root rule says, `--write` byte-stable. `parseReport`, `manifestIds`, `manifestNew`, `manifestDrop`, `pinViolations` and `classify` (a note flush merges) read the new files correctly. Fixed: `--write` recorded cited posts (three older cited notices and 14659038, if the board still lists them), which `manifestNew` would have taken for posts that arrived during each agent run; it now records only posts that no page cites. The STOVE API is not reachable here, so the board's real contents were not read.

## 2026-12-11: update history and systems

- Written by Claude Opus 5.5: `records/updates.json` (from all 20 update notices, read whole), `records/sets.json`, `pipeline/build_updates.py`, `pipeline/build_systems.py`; 12 pages in five languages. Season 5's start moved to 2026-09-30, the community section's ordering with it.
- Second source: Prydwen, 4 pages, 11 s apart; 22 sets, 33 substat lists, enhancement levels and the rescue numbers agree; none disagrees (SOURCES.md).
- Prose reader (Claude Sonnet via `claude -p`): 892 units (874, then 18 rewritten); 12 flagged, 11 rewritten (index table headers, the update index caveat, three Korean community cells), 1 accepted (the reader's own note called it acceptable).
- `pnpm verify` passes (655 pages).

## 2026-12-11: community section (社群攻略)

- Guides: 60 Bilibili videos (61 records; one video covers two combatants) of two series, 松鼠年糕鱼's 保姆级一图流 and 是Nathan鸭's 角色简评; 2,890 claims on 33 combatant pages in five languages. Pages show each combatant's newest season, so 52 guide records appear.
- Correction (2026-12-29, Codex). The 52 records cover 51 distinct videos. BV1RFad6aEaY covers both Anika and Sereniel. Codex updated `pipeline/build_community.py` and regenerated the five indexes from the checked-in records. In all five languages `node --test tests/community-index.test.mjs` failed before the fix and passed afterwards. The built tables retain both links and all 52 rows.
- Each video: speech recognition, frames and the creator's pinned comment and replies read by one Claude Opus subagent (effort high), whose claims file a second Claude Opus subagent (effort high) checked against the frames, subtitles and client text and corrected in place. Checkers changed 2 to 15 claims a video, removed mainland names taken from creators' own charts (only names a mainland-client frame shows are kept) and links to partners no frame shows.
- Nicknames resolved from client text or frames: 市长 Hedemarie, 天使 Sereniel, 鼠兔 Veronica, 狼哥 Hugo, 小丑 Cassius, 吉他 Nia, 修女 Orlea, 百合 Yuri, 亚文 Arwen. Left in the creator's words where nothing fixes them (e.g. 炎拳, 章鱼枪).
- 49 claims with "as of now" words (目前, まだ, 아직) reworded by a Claude Opus subagent; `check_claims.py` now rejects the page check's disclaimer and time-limited words. One login-reward clause removed by hand.
- Prose reader (Claude Sonnet via `claude -p`): about 13,000 units. The first run flagged 1,255 cells for not naming the creator, because `prose-review.mjs` sent a cell without its table's header row, which names the creator; the script now sends it (`table_head`), the rubric is unchanged, those flags were cleared and read again: 2 flagged. Of all flags, 8 accepted (index descriptions with a count; cells about another card than the cell before), the rest rewritten.
- `pnpm verify` passes (595 pages). `scripts/prose-review.mjs` now differs from the shared copy by the `table_head` field; the other sites need the same change.

## 2026-12-10: all combatants, partners, checks

- Written by Claude Opus 5.5 (pipeline, records, checks). Card-text placeholders extended by a Claude Opus subagent (unresolved cards 205 → 63 of 1,555 in each language; three existing errors fixed: a wrong effect index in `during_*`, a percent sign on coefficients, `desc_outgame` first). Checked by script against Prydwen's English card list: no card that agreed before disagrees after; 984 of 1,065 matched cards agree (SOURCES.md).
- Release dates: read from all 21 English update notices and the launch posts by Claude Opus 5.5; 18 combatants and 18 partners dated by the notice that adds them, 22 combatants by the launch notice (none adds them). 9 partners that no notice names are left out.
- Prose reader (Claude Sonnet via `claude -p`): 505 units; 18 flagged. 12 rewritten (index descriptions that listed columns, the home section table, a zh-CN caveat about the page); 6 accepted (zh-TW partner caveat judged a restatement, which the same sentence in en, ja and ko passed).
- `pnpm verify` passes (425 pages). `pnpm upstream` exits 0 with one held line: the 2026-12-02 notice adds Dahlia and Edelyn, which build 166 lacks.
