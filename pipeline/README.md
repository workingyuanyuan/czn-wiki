# Pipeline

Steps, in order:

1. `python3 -I pipeline/cdn.py <build> manifest` reads the build's manifest into `cache/cdn/<build>/files.txt`.
2. `python3 -I pipeline/cdn.py <build> get <file> ...` writes each named table as JSON rows into the same folder. The tables the pages use: `db/char_base@char_base.db`, `db/char_base@char_combatant.db`, `db/ego_type@ego_type.db`, `db/base_class_define@base_class_define.db`, `db/partner_base@char_base.db`, `db/partner_base@char_partner.db`, every `db/partner_passive(*)@partner_passive.db`, every `db/card(*)@card.db`, `@card_r_spark.db` and `@skill_eff.db`, every `db/cs(*)@cs.db`, `@tooltip.db` and `@skill_eff.db`, and `text/{en,zht,ja,ko}/text.db`.
3. `python3 -I pipeline/bwiki.py` reads BWIKI's mainland Simplified Chinese names, card and passive text and its Memory Fragment sets (`模块:Piece/data`) into `cache/bwiki/pages.json` (about 35 requests, 12 s apart; `--refresh` reads everything again).
4. `python3 -I pipeline/build_systems.py` writes `systems/` (leveling and promotions as detailed below, Memory Fragments, sets, rescue rates, Save Data points) from `db/piece_option@piece_option.db`, `db/piece_reinforce@piece_reinforce.db`, `db/piece_set_option@piece_set_option.db`, `db/gacha_pity@gacha_pity.db`, `db/gacha_list@gacha_list.db`, `db/gacha_type@gacha_type.db` and `db/savedata_point_define@savedata_point_define.db`; it checks the help texts' numbers against these tables and stops on a difference. `python3 -I pipeline/build_updates.py` writes `updates/` from `records/updates.json`. Both write the sidebar order (`src/systems.json`, `src/updates.json`); run them before `build_pages.py`, whose home page links them.
5. `python3 -I pipeline/build_pages.py` writes the combatant and partner pages, their indexes, the home page in every language, `src/sidebar.json` (newest first) and `cache/candidates.json` (every named combatant of the client, for the unreleased-name check).

## Story chapters

Run `python3 -I pipeline/build_story.py` after the combatant pages and BWIKI cache are in sync. It writes `story/` in all languages, `src/story.json` in chapter order, and `records/story-names.json` with the two episode names whose words also occur in editorial hedges. Regenerate the home pages with `build_pages.py` and the season links with `build_updates.py`.

In addition to the base and text tables above, use `cdn.py get` with these names from the build 166 manifest (Bash brace expansion). On a build change, check the dated suffixes again.

```bash
python3 -I pipeline/cdn.py "$(node -p 'require("./records/pins.json").build')" get \
  db/story_map{,'(story)'}@{story_map_chapter,story_map_node,unlock_condition_state}.db \
  db/story_map_contents{,'(story)'}@story_map_contents.db \
  db/story_map_chaos_mission@story_map_chaos_mission.db \
  db/story_main_part{1new_261111,2_260708,3_260729,4_260930,5_260909,6_261111}@story.db \
  db/story_sub_part{1_260114,1new_261111,2_260708,3_260708,4_260729,5_260909,6_261111}@story.db \
  db/story_etc_261111@story.db
```

The July revision still links some original Act 1 side scenes. For each chapter the chapter key selects the nodes, `main_episode` separates main from side episodes and the printed episode number sets the order. S5 Ch1 #10 has a lower map sort key than #01. Follow the unlock condition's target even when its key refers to an older episode. A new build with S5 Ch3 episode names must also have the corresponding scene groups before regeneration.

## Records

- `records/pins.json`: the build folder every page cites.
- `records/released.json`: released combatants, each with its slug and the official notice that dates it; `kind` is `rate-up`, `seasonal` or `launch` (`_doc` says how launch combatants are dated).
- `records/partners.json`: released partners: those an official notice names. `date` and `kind` only where an update notice adds the partner; the others cite the first notice that names them.
- `records/updates.json`: the Galactic Disaster seasons and, per update notice, what it adds for good (story chapters, Memory Fragment sets, modes opening for the first time, names of things the pinned build lacks); combatants and partners come from the two records above by the notice they cite. `build_updates.py` stops for a notice that dates a combatant or partner but is missing here.
- `records/sets.json`: the general Memory Fragment sets on the global service, each with its evidence (an update notice, Prydwen, BWIKI); `build_systems.py` lists no other set.
- `records/names-zh-cn.json`: mainland Simplified Chinese names that BWIKI's pages lack, each with its source.

## Trauma Code

After the base, BWIKI and text tables above, fetch the following named files from the pinned build (Bash brace expansion).

```bash
python3 -I pipeline/cdn.py "$(node -p 'require("./records/pins.json").build')" get \
  db/trauma_code@trauma_code.db db/unlock@unlock.db \
  db/story_map@unlock_condition_state.db 'db/story_map(story)@story_map_node.db' \
  db/'story_map(trauma)'@{story_map_chapter,story_map_node,story_map_ui_line}.db \
  db/unlock_condition_state@unlock_condition_state.db \
  db/'encounter(trauma)'@{encounter_option,encounter_option_eff}.db \
  db/story_map_condition@story_map_condition.db db/story_map_reward@story_map_reward.db
python3 -I pipeline/build_trauma.py
```

The generator checks each name against the combatant page, writes `trauma-code/` in each language and orders the chapters in `src/trauma-code.json`. Run `build_pages.py` again for links from the combatant profiles and home pages. On a build change, check the Luke and Narja hints again, including whether the repeat-choice messages still agree with the choice effects. Keep the access and branch conditions in sync with the update notices. `records/trauma-zh-cn.json` holds the Simplified Chinese item names from BWIKI Item/data, matched by item ID and icon.

## Controls

`python3 -I pipeline/controls.py` writes `systems/controls.md` in every language without a cache; its facts, sentences and sources are in the script. `build_systems.py` runs it too and takes its row of the system index. When an update notice changes the keybinds, change the script, `VERIFIED` and `SOURCES.md` ("Controls").

## Damage formula

`python3 -I pipeline/combat.py` writes `systems/combat.md` in every language without a cache; its facts, sentences and sources are in the script, and `check()` works out again the numbers that a test showed in the game. `build_systems.py` runs it too and takes its row of the system index. With the download server in reach, read `db/constant_meta(stat_formula)@constant_meta.db` of the pinned build (`dmg_revise_rate`) and change the row on the constant.

## Systems and character data

Run `python3 -I pipeline/build_systems.py` before `python3 -I pipeline/build_pages.py`. The former writes topic pages and the system index, the latter reads that index for the home pages. For the inputs below, match each pattern containing an asterisk against the pinned manifest in `files.txt`. Give `cdn.py get` the exact matching paths, quoted separately. It does not expand patterns.

### Combatant and partner growth

`db/base_class_define@base_class_define.db`, `db/card(*)@card.db`, `db/card(*)@card_r_spark.db`, `db/card(*)@skill_eff.db`, `db/char_base@char_base.db`, `db/char_base@char_combatant.db`, `db/char_base@combatant_ascend.db`, `db/char_base@combatant_level.db`, `db/char_growth@char_ascend.db`, `db/char_growth@char_exp.db`, `db/char_growth@char_growth_material.db`, `db/char_limit_break_material@char_limit_break_material.db`, `db/collapse_passive@collapse_passive.db`, `db/combatant_info@combatant_info.db`, `db/combatant_limit_break@combatant_limit_break.db`, `db/cs(*)@cs.db`, `db/cs(*)@skill_eff.db`, `db/cs(*)@tooltip.db`, `db/dice_technique@dice_technique.db`, `db/ego_type@ego_type.db`, `db/faction@faction.db`, `db/partner_base@char_base.db`, `db/partner_base@char_partner.db`, `db/partner_base@partner_ascend.db`, `db/partner_base@partner_level.db`, `db/partner_ego_passive@partner_ego_passive.db`, `db/partner_ego_passive@partner_ego_passive_eff.db`, `db/partner_passive*@partner_passive.db`, `db/potential_node@potential_node.db`, `db/potential_node@potential_node_effect.db`, `db/potential_node_require@potential_node_require.db`, `db/potential_node_type_define@potential_node_type_define.db`, `db/stat_list@stat_list.db`, `db/supporter_info@supporter_info.db`

### Affinity, Ark City and the Archive

Run `python3 -I pipeline/system_bonds.py` first to refresh `records/bonds-names.json` for the prose checker. For `records/bonds-zh-cn.json`, match BWIKI Item/data revision 24262 by both numeric item ID and icon in the global item tables. Keep only the names for matching items used here. The Archive uses the track title in `records/archive-names.json` for the same prose check.

`db/account_skill@account_skill.db`, `db/archive_illust@archive_illust.db`, `db/archive_illust@archive_illust_sub_category.db`, `db/archive_universe@archive_universe.db`, `db/archive_universe@archive_universe_category.db`, `db/cafe@cafe_cat.db`, `db/combatant_friendship_bonus@combatant_friendship_bonus.db`, `db/constant_metagame@constant_meta.db`, `db/counseling_archive@counseling_archive.db`, `db/counseling_archive_set@counseling_archive_set.db`, `db/counseling_result@counseling_result.db`, `db/currency_item_recharge@currency_item_recharge.db`, `db/favorite_gift_collection@favorite_gift_collection.db`, `db/favorite_gift_collection@favorite_gift_collection_set.db`, `db/friendship_level@friendship_level.db`, `db/item_amount_limit@item_amount_limit.db`, `db/item_material@item.db`, `db/item_material@item_gift_material.db`, `db/item_music_box@item.db`, `db/music_box@music_box.db`, `db/music_box@music_box_album.db`, `db/restaurant@restaurant.db`, `db/stagecs@stagecs.db`, `db/story_map(story)@story_map_chapter.db`, `db/story_map(story)@story_map_node.db`, `db/story_map(story)@unlock_condition_state.db`, `db/story_map(trauma)@story_map_node.db`, `db/story_map(trauma)@unlock_condition_state.db`, `db/story_map@story_map_chapter.db`, `db/story_map@story_map_node.db`, `db/story_map@unlock_condition_state.db`, `db/town_area_reward@town_area_reward.db`, `db/town_constant_meta@town_constant_meta.db`, `db/town_facilities_define@town_facilities_define.db`, `db/town_indicator@town_indicator.db`, `db/town_indicator@town_indicator_minmax.db`, `db/town_map_bone@town_area.db`, `db/town_map_bone@town_place.db`, `db/town_policy@town_policy.db`, `db/town_policy@town_policy_option_balance.db`, `db/town_policy_calamity@town_policy_calamity.db`, `db/town_research@town_research.db`, `db/town_research_node_level@town_research_node_level.db`, `db/town_shop_product@shop_product.db`, `db/town_visit@town_guidebook_reward.db`, `db/town_visit@town_normal_visit.db`, `db/unlock@unlock.db`, `db/unlock_condition_state@unlock_condition_state.db`

### Captain levels, missions and rewards

`db/account_level@account_level.db`, `db/account_level_reward@account_level_reward.db`, `db/account_skill@account_skill.db`, `db/account_title@account_title.db`, `db/achievement@achievement.db`, `db/chaos@chaos.db`, `db/char_level_reward@char_level_reward.db`, `db/combatant_preset@combatant_preset.db`, `db/constant_metagame@constant_meta.db`, `db/currency_define@currency_define.db`, `db/currency_item_recharge@currency_item_recharge.db`, `db/daily_achievement@daily_achievement.db`, `db/gacha_list@gacha_list.db`, `db/gacha_pool@gacha_pool.db`, `db/gacha_type@gacha_type.db`, `db/guide_chapter@guide_chapter.db`, `db/guide_daily@guide_daily.db`, `db/guide_level_reward@guide_level_reward.db`, `db/guide_weekly@guide_weekly.db`, `db/guide_weekly@weekly_achievement.db`, `db/item_amount_limit@item_amount_limit.db`, `db/simulation_content_define@simulation_content_category.db`, `db/simulation_content_define@simulation_content_define.db`, `db/simulation_content_define@simulation_content_list.db`, `db/simulation_display_reward@simulation_display_reward.db`, `db/story_map(battle)@story_map_node.db`, `db/story_map(story)@story_map_node.db`, `db/story_map(story)@unlock_condition_state.db`, `db/story_map@story_map_node.db`, `db/story_map@unlock_condition_state.db`, `db/supporter_disassemble@supporter_disassemble.db`, `db/synchro@synchro.db`, `db/town_research@town_research.db`, `db/town_research_node_level@town_research_node_level.db`, `db/unlock@unlock.db`, `db/unlock_condition_state@unlock_condition_state.db`, `db/world_level@world_level.db`

### Equipment, battle and fragment crafting

`db/archive_card(monster)@archive_card.db`, `db/archive_card(public)@archive_card.db`, `db/assault_collection_fate@assault_collection_fate.db`, `db/assault_collection_relic@assault_collection_relic.db`, `db/base_class_define@base_class_define.db`, `db/chaos@chaos.db`, `db/chaos_collection_relic@chaos_collection_relic.db`, `db/constant_metagame@constant_meta.db`, `db/cs(card1)@cs.db`, `db/cs(card1)@skill_eff.db`, `db/fate(assault)@fate.db`, `db/fate@fate.db`, `db/item_piece@item_piece.db`, `db/item_piece_preset@item_piece_preset.db`, `db/item_piece_preset@item_piece_preset_list.db`, `db/piece_craft@piece_craft.db`, `db/piece_valid_setting@piece_valid_setting.db`, `db/r_spark@r_spark.db`, `db/relic@relic.db`, `db/relic(disaster)@relic.db`, `db/relic(assault)@relic.db`

### Exploration and permanent modes

`db/account_title@account_title.db`, `db/assault_constant_meta@assault_constant_meta.db`, `db/assault_tactical_skill_upgrade@assault_tactical_skill.db`, `db/assault_tactical_skill_upgrade@assault_tactical_skill_bundle.db`, `db/assault_tactical_skill_upgrade@assault_tactical_skill_tab.db`, `db/chaos@chaos.db`, `db/chaos_assault_list@chaos_assault_list.db`, `db/chaos_assault_reward@chaos_assault_reward.db`, `db/chaos_collection@chaos_collection.db`, `db/chaos_collection_boss@chaos_collection_boss.db`, `db/chaos_collection_card@chaos_collection_card.db`, `db/chaos_collection_encounter@chaos_collection_encounter.db`, `db/chaos_collection_fate@chaos_collection_fate.db`, `db/chaos_collection_monster@chaos_collection_monster.db`, `db/chaos_collection_relic@chaos_collection_relic.db`, `db/chaos_collection_reward@chaos_collection_reward.db`, `db/chaos_exploration@chaos_exploration.db`, `db/chaos_exploration@discovery.db`, `db/currency_item_recharge@currency_item_recharge.db`, `db/embody_chaos_define@embody_chaos_define.db`, `db/embody_chaos_list@embody_chaos_list.db`, `db/embody_chaos_reward@embody_chaos_reward.db`, `db/encounter(*)@encounter.db`, `db/encounter(*)@encounter_option.db`, `db/encounter(*)@encounter_option_eff.db`, `db/encounter_reward(*)@encounter_reward.db`, `db/fate*@fate.db`, `db/item_*@item.db`, `db/monster(*)@monster.db`, `db/relic*@relic.db`, `db/savedata_edit_currency@savedata_edit_category.db`, `db/savedata_edit_currency@savedata_edit_currency.db`, `db/savedata_edit_currency@savedata_edit_god_spark.db`, `db/savedata_entity@savedata_entity.db`, `db/savedata_entity@savedata_mission.db`, `db/story_map(battle)@story_map_chapter.db`, `db/story_map(battle)@story_map_node.db`, `db/story_map(story)@story_map_node.db`, `db/story_map(story)@unlock_condition_state.db`, `db/story_map_collect_star_reward@story_map_collect_star_reward.db`, `db/story_map_condition@story_map_condition.db`, `db/story_map_reward@story_map_reward.db`, `db/story_map_simulation@story_map_simulation.db`, `db/tier_monster_stat@tier_monster_stat.db`, `db/tower_constant_meta@tower_constant_meta.db`, `db/tower_define@tower_define.db`, `db/tower_stage_list@tower_stage_list.db`, `db/unlock_condition_state@unlock_condition_state.db`, `db/zero_orb_chaos_level@zero_orb_chaos_level.db`, `db/zero_orb_codex@zero_orb_codex.db`, `db/zero_orb_codex@zero_orb_difficulty_level.db`, `db/zero_orb_constant_meta@zero_orb_constant_meta.db`, `db/zero_orb_skill_update@zero_orb_skill.db`, `db/zero_orb_skill_update@zero_orb_skill_bundle.db`, `db/zero_orb_skill_update@zero_orb_skill_tab.db`, `db/zero_orb_synthesis@zero_orb_synthesis.db`

## Simplified Chinese text

BWIKI keys its pages by the client's ids, so a mainland card text belongs to the global card of the same id. `pipeline/wikitext.py` turns its markup into lines and refuses markup it does not know. `build_pages.py` shows a mainland card or passive text only where its percentages (and a card's cost) equal the global text's; the mainland service runs other values for some cards.

## Leveling and promotions

For `pipeline/growth.py`, add these names to the step 2 download before running `build_systems.py` (Bash brace expansion).

```sh
python3 -I pipeline/cdn.py "$(node -p 'require("./records/pins.json").build')" get \
  db/char_growth@{char_ascend,char_exp,char_growth_material}.db \
  db/char_base@combatant_ascend.db db/partner_base@partner_ascend.db \
  db/{account_title@account_title,unlock_condition_state@unlock_condition_state,proficiency@proficiency}.db \
  'db/story_map(battle)@story_map_node.db' 'db/story_map(story)@'{story_map_node,unlock_condition_state}.db \
  db/constant_metagame@constant_meta.db db/currency_define@currency_define.db db/item_{currency,material}@item.db
```

The generator checks the promotion groups and class materials of every released combatant and partner. It checks EXP at each level across rarities and the cap changes against the four global editions. Recheck the stage count and the April 29 notice before extending the level range. For Simplified Chinese, match item IDs and icons against BWIKI's `模块:Item/data` and the rendered 物品图鉴, then update the names and permanent revision link in `records/growth-zh-cn.json`.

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

## Enemies

Run `python3 -I pipeline/build_enemies.py` before `build_pages.py`. It writes `enemies/` in all five languages and the area and enemy order in `src/enemies.json`. The home page links each area, and each area links its enemies.

Fetch these additional named tables with step 2 (the four text tables and `db/card(monster)@card.db` are already in step 2):

```bash
build=$(node -p 'require("./records/pins.json").build')
python3 -I pipeline/cdn.py "$build" get \
  db/chaos@chaos.db db/chaos_collection@chaos_collection.db \
  db/chaos_collection_monster@chaos_collection_monster.db \
  db/chaos_collection_boss@chaos_collection_boss.db \
  db/monster\({chaos_religion,diallos,encounter,invader,mode,nihilum,secred,story,variant}\)@{monster,monster_pattern_set,monster_pattern,monster_pattern_card,monster_card}.db
```

- `records/enemies.json` pins each area to a STOVE notice in `records/updates.json` and the reviewed archive count before merging same-name entries. On a build change, recheck the archive membership and area notices before updating the build and counts. Review any stale page reported by the generator. The four localized action names there let the prose check recognize the game’s own terms, including “Unknown”.
- `records/enemy-names-zh-cn.json` stores the Simplified Chinese names used by these pages and their BWIKI revisions. `pipeline/enemy_names.py` reads it for the enemy, system and update pages, so that an area, an enemy or a Monster Card has one name there. The community pages take area names from `community_terms.py`, in English on the Simplified Chinese ones unless a creator's own words are quoted. Match monster and model IDs, action card IDs, monster reward card IDs and area encounter IDs as described in `SOURCES.md`. Keep the global stats and English fallback for missing names.
- Follow the monster’s pattern set through each phase to the pattern and its slots. Include named opening, regular, extra and passive actions. Group identical display names within a phase and action type. Variant numbers follow the ascending monster IDs for each shared name.
