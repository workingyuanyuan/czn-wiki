# Work log

Who wrote and checked what. Newest first.

## 2026-12-11: update history and systems

- Written by Claude Opus 5.5: `records/updates.json` (from all 20 update notices, read whole), `records/sets.json`, `pipeline/build_updates.py`, `pipeline/build_systems.py`; 12 pages in five languages. Season 5's start moved to 2026-09-30, the community section's ordering with it.
- Second source: Prydwen, 4 pages, 11 s apart; 22 sets, 33 substat lists, enhancement levels and the rescue numbers agree; none disagrees (SOURCES.md).
- Prose reader (Claude Sonnet via `claude -p`): 892 units (874, then 18 rewritten); 12 flagged, 11 rewritten (index table headers, the update index caveat, three Korean community cells), 1 accepted (the reader's own note called it acceptable).
- `pnpm verify` passes (655 pages).

## 2026-12-11: community section (社群攻略)

- Guides: 60 Bilibili videos (61 records; one video covers two combatants) of two series, 松鼠年糕鱼's 保姆级一图流 and 是Nathan鸭's 角色简评; 2,890 claims on 33 combatant pages in five languages. Pages show each combatant's newest season, so 52 videos appear.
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
