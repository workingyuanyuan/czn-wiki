# Pipeline

Steps, in order:

1. `python3 -I pipeline/cdn.py <build> manifest` reads the build's manifest into `cache/cdn/<build>/files.txt`.
2. `python3 -I pipeline/cdn.py <build> get <file> ...` writes each named table as JSON rows into the same folder. The tables the pages use: `db/char_base@char_base.db`, `db/char_base@char_combatant.db`, `db/ego_type@ego_type.db`, `db/base_class_define@base_class_define.db`, `db/partner_base@char_base.db`, `db/partner_base@char_partner.db`, every `db/partner_passive(*)@partner_passive.db`, every `db/card(*)@card.db`, `@card_r_spark.db` and `@skill_eff.db`, every `db/cs(*)@cs.db`, `@tooltip.db` and `@skill_eff.db`, and `text/{en,zht,ja,ko}/text.db`.
3. `python3 -I pipeline/bwiki.py` reads BWIKI's mainland Simplified Chinese names, card and passive text and its Memory Fragment sets (`模块:Piece/data`) into `cache/bwiki/pages.json` (about 35 requests, 12 s apart; `--refresh` reads everything again).
4. `python3 -I pipeline/build_systems.py` writes `systems/` (Memory Fragments, sets, rescue rates, Save Data points) from `db/piece_option@piece_option.db`, `db/piece_reinforce@piece_reinforce.db`, `db/piece_set_option@piece_set_option.db`, `db/gacha_pity@gacha_pity.db`, `db/gacha_list@gacha_list.db`, `db/gacha_type@gacha_type.db` and `db/savedata_point_define@savedata_point_define.db`; it checks the help texts' numbers against these tables and stops on a difference. `python3 -I pipeline/build_updates.py` writes `updates/` from `records/updates.json`. Both write the sidebar order (`src/systems.json`, `src/updates.json`); run them before `build_pages.py`, whose home page links them.
5. `python3 -I pipeline/build_pages.py` writes the combatant and partner pages, their indexes, the home page in every language, `src/sidebar.json` (newest first) and `cache/candidates.json` (every named combatant of the client, for the unreleased-name check).

## Records

- `records/pins.json`: the build folder every page cites.
- `records/released.json`: released combatants, each with its slug and the official notice that dates it; `kind` is `rate-up`, `seasonal` or `launch` (`_doc` says how launch combatants are dated).
- `records/partners.json`: released partners: those an official notice names. `date` and `kind` only where an update notice adds the partner; the others cite the first notice that names them.
- `records/updates.json`: the Galactic Disaster seasons and, per update notice, what it adds for good (story chapters, Memory Fragment sets, modes opening for the first time, names of things the pinned build lacks); combatants and partners come from the two records above by the notice they cite. `build_updates.py` stops for a notice that dates a combatant or partner but is missing here.
- `records/sets.json`: the general Memory Fragment sets on the global service, each with its evidence (an update notice, Prydwen, BWIKI); `build_systems.py` lists no other set.
- `records/names-zh-cn.json`: mainland Simplified Chinese names that BWIKI's pages lack, each with its source.

## Exploration and permanent modes



Run `python3 -I pipeline/build_systems.py` before `build_pages.py`. Each `system_*.py` module supplies its landing page, detail pages and index facts. The sidebar includes all pages. The home page links topic indexes, which link their own detail pages.

Table inputs for exploration and permanent modes at build 166, fetched by `cdn.py get` as in step 2 above (quote names containing parentheses in the shell).

`db/account_title@account_title.db`, `db/assault_constant_meta@assault_constant_meta.db`, `db/assault_tactical_skill_upgrade@assault_tactical_skill.db`, `db/assault_tactical_skill_upgrade@assault_tactical_skill_bundle.db`, `db/assault_tactical_skill_upgrade@assault_tactical_skill_tab.db`, `db/chaos@chaos.db`, `db/chaos_assault_list@chaos_assault_list.db`, `db/chaos_assault_reward@chaos_assault_reward.db`, `db/chaos_collection@chaos_collection.db`, `db/chaos_collection_boss@chaos_collection_boss.db`, `db/chaos_collection_card@chaos_collection_card.db`, `db/chaos_collection_encounter@chaos_collection_encounter.db`, `db/chaos_collection_fate@chaos_collection_fate.db`, `db/chaos_collection_monster@chaos_collection_monster.db`, `db/chaos_collection_relic@chaos_collection_relic.db`, `db/chaos_collection_reward@chaos_collection_reward.db`, `db/chaos_exploration@chaos_exploration.db`, `db/chaos_exploration@discovery.db`, `db/currency_item_recharge@currency_item_recharge.db`, `db/embody_chaos_define@embody_chaos_define.db`, `db/embody_chaos_list@embody_chaos_list.db`, `db/embody_chaos_reward@embody_chaos_reward.db`, `db/encounter(*)@encounter.db`, `db/encounter(*)@encounter_option.db`, `db/encounter(*)@encounter_option_eff.db`, `db/encounter_reward(*)@encounter_reward.db`, `db/fate*@fate.db`, `db/item_*@item.db`, `db/monster(*)@monster.db`, `db/relic*@relic.db`, `db/savedata_edit_currency@savedata_edit_category.db`, `db/savedata_edit_currency@savedata_edit_currency.db`, `db/savedata_edit_currency@savedata_edit_god_spark.db`, `db/savedata_entity@savedata_entity.db`, `db/savedata_entity@savedata_mission.db`, `db/story_map(battle)@story_map_chapter.db`, `db/story_map(battle)@story_map_node.db`, `db/story_map(story)@story_map_node.db`, `db/story_map(story)@unlock_condition_state.db`, `db/story_map_collect_star_reward@story_map_collect_star_reward.db`, `db/story_map_condition@story_map_condition.db`, `db/story_map_reward@story_map_reward.db`, `db/story_map_simulation@story_map_simulation.db`, `db/tier_monster_stat@tier_monster_stat.db`, `db/tower_constant_meta@tower_constant_meta.db`, `db/tower_define@tower_define.db`, `db/tower_stage_list@tower_stage_list.db`, `db/unlock_condition_state@unlock_condition_state.db`, `db/zero_orb_chaos_level@zero_orb_chaos_level.db`, `db/zero_orb_codex@zero_orb_codex.db`, `db/zero_orb_codex@zero_orb_difficulty_level.db`, `db/zero_orb_constant_meta@zero_orb_constant_meta.db`, `db/zero_orb_skill_update@zero_orb_skill.db`, `db/zero_orb_skill_update@zero_orb_skill_bundle.db`, `db/zero_orb_skill_update@zero_orb_skill_tab.db`, `db/zero_orb_synthesis@zero_orb_synthesis.db`

## Simplified Chinese text

BWIKI keys its pages by the client's ids, so a mainland card text belongs to the global card of the same id. `pipeline/wikitext.py` turns its markup into lines and refuses markup it does not know. `build_pages.py` shows a mainland card or passive text only where its percentages (and a card's cost) equal the global text's; the mainland service runs other values for some cards.

## Card text

`pipeline/gametext.py` fills a card's placeholders from its skill effects; its header lists what each placeholder means. Run `cd pipeline && python3 probe.py` to count the cards it renders and the placeholders it cannot fill. An Epiphany whose `desc` is `none` shows the text of the card it varies, with its own values.

## Partner text

A partner's Ego skill is its card (`link_card_id`), rendered like a combatant's. Its passive (`partner_passive`, group `link_partner_passive_group`) has class 1, the passive under its own name, and class 2, the game's "{class} Additional Effect" for the support class (`passive_condition_link_base_class_define_id`); levels 1 to 5 carry their values in the text. A text with a `#` or `{` placeholder is left out.

## Community section

The section 社群攻略 (`/community/`, `../../COMMUNITY.md`) is written from `records/community/` only.

1. `python3 -I pipeline/community_terms.py` writes `cache/community/terms.json` and `terms.tsv`: every name a claim may use, as a placeholder (`{com:id}`, `{par:id}`, `{card:id}`, `{ep:id}`, `{relic:id}`, `{set:id}`), in each language.
2. `python3 -I pipeline/check_claims.py <guide.json>` and `python3 -I pipeline/build_community.py --check <guide.json>` check one guide's claims before they join the records; the second also resolves every sentence in every language.
3. `python3 -I pipeline/build_community.py` writes one page per combatant that a guide is about, and the index, in every language, and `src/community-guides.json` (the sidebar). It needs OpenCC for zh-cn and runs itself under `uv run --with opencc-python-reimplemented` when the module is missing. `--records DIR` reads another folder (a test fixture). With no guide it writes no page.
4. `build_pages.py` links the section from the home page once `community/index.md` exists: run it after `build_community.py` when the first guide arrives.

Records: `sources.json` (one per guide video: creator, platform, title, address, dates, server, season `S1`..`S5`, the combatant), `claims.json` (one per piece of advice: kind, topic, sentences in en, zh-tw, ja, ko with placeholders), `names.json` (mainland names BWIKI lacks, with the guide frame that shows them), `watch.json` and `seen.json` (`pnpm scout`). Each record file's `_about` gives its fields. A page shows only the newest season that has a guide for the combatant; zh-cn sentences are the zh-tw ones converted by OpenCC tw2s, and a term without a mainland name shows its English name.
