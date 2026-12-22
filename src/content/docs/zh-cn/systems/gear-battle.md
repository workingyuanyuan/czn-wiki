---
title: "战斗规则"
description: "精神崩溃会将战斗员的卡牌替换为崩溃卡牌，并使其无法使用自我意识技能。"
appliesTo: "《卡厄思梦境》国际服；客户端数据 build 166"
caveat: "每次连续崩溃，所需崩溃卡牌比前一次多 1 张。"
lastVerified: 2026-12-20
aliases:
  - "Battle rules"
  - "戰鬥規則"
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

## 回合与崩溃

| 项目 | 内容 |
| --- | --- |
| 回合开始时的基础抽牌数 | 5 |
| 解除第一次崩溃所需的Breakdown Cards | 5 |
| 每次再崩溃增加的Breakdown Cards | 1 |

## 状态效果

| 状态 | 效果 |
| --- | --- |
| Morale | 每层伤害量 +20% |
| Resolve | 每层护盾获得量 +20% |
| Fortitude | 每层受到伤害 −20% |
| Vulnerable | 受到伤害 +50%，触发时减少 1 层 |
| Weaken | 伤害量 −25%，触发时减少 1 层 |
| Impair | 护盾获得量 −50%，触发时减少 1 层 |
| Damage Reduction | 受到伤害 −15%，触发时减少 1 层 |
| Agony | 最多 20 层，回合结束触发时层数减半 |
