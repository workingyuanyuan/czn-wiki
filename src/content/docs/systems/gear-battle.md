---
title: "Battle rules"
description: "A Mental Breakdown replaces a combatant’s cards with Breakdown Cards and disables their Ego Skill."
appliesTo: "Chaos Zero Nightmare, global service; global client data build 166"
caveat: "Each consecutive Breakdown needs 1 more Breakdown Card than the one before."
lastVerified: 2026-12-20
aliases:
  - "戰鬥規則"
  - "战斗规则"
  - "戦闘のルール"
  - "전투 규칙"
  - "Mental Breakdown"
  - "崩潰"
  - "崩壊"
  - "붕괴"
sources:
  - title: "Client data build 166: constant_metagame, cs, skill_eff"
    url: https://czn-live-down.game.playstove.com/patch/1.0.85302/5P340UKEBKQV/pack-166-a248701680af/main/manifest.ssra.zst
  - title: "Client data build 166: text/en/text.db"
    url: https://czn-live-down.game.playstove.com/patch/1.0.85302/5P340UKEBKQV/pack-166-a248701680af/main/manifest.ssra.zst
---

## Turn and Breakdown

| Item | Value |
| --- | --- |
| Base draw at turn start | 5 |
| Breakdown Cards needed for the first Breakdown | 5 |
| More Breakdown Cards for each further Breakdown | 1 |

## Status effects

| Status | Effect |
| --- | --- |
| Morale | Damage Amount +20% per stack |
| Resolve | Shield gained +20% per stack |
| Fortitude | Damage taken −20% per stack |
| Vulnerable | Damage taken +50% · Lose 1 stack on activation |
| Weaken | Damage Amount −25% · Lose 1 stack on activation |
| Impair | Shield gained −50% · Lose 1 stack on activation |
| Damage Reduction | Damage taken −15% · Lose 1 stack on activation |
| Agony | At most 20 stacks · Halved on activation at turn end |
