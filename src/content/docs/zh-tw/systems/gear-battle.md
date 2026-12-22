---
title: "戰鬥規則"
description: "精神崩潰會將戰鬥員的卡牌替換為崩潰卡牌，並使其無法使用自我意識技能。"
appliesTo: "《卡厄思夢境》國際服；客戶端資料 build 166"
caveat: "每次連續崩潰，所需崩潰卡牌比前一次多 1 張。"
lastVerified: 2026-12-20
aliases:
  - "Battle rules"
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
  - title: "Client data build 166: text/zht/text.db"
    url: https://czn-live-down.game.playstove.com/patch/1.0.85302/5P340UKEBKQV/pack-166-a248701680af/main/manifest.ssra.zst
---

## 回合與崩潰

| 項目 | 內容 |
| --- | --- |
| 回合開始時的基礎抽牌數 | 5 |
| 解除第一次崩潰所需的崩潰卡牌 | 5 |
| 每次再崩潰增加的崩潰卡牌 | 1 |

## 狀態效果

| 狀態 | 效果 |
| --- | --- |
| 士氣 | 每層傷害量 +20% |
| 決心 | 每層護盾獲得量 +20% |
| 不屈 | 每層受到傷害 −20% |
| 脆弱 | 受到傷害 +50%，觸發時減少 1 層 |
| 削弱 | 傷害量 −25%，觸發時減少 1 層 |
| 損傷 | 護盾獲得量 −50%，觸發時減少 1 層 |
| 傷害減少 | 受到傷害 −15%，觸發時減少 1 層 |
| 痛苦 | 最多 20 層，回合結束觸發時層數減半 |
