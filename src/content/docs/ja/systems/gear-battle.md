---
title: "戦闘のルール"
description: "精神崩壊で戦闘員のカードが崩壊カードに替わり、エゴスキルが使えなくなる。"
appliesTo: "『カオスゼロナイトメア』グローバル版、クライアントデータ build 166"
caveat: "崩壊が続くたびに、必要な崩壊カードは前回より 1 枚増える。"
lastVerified: 2026-12-20
aliases:
  - "Battle rules"
  - "戰鬥規則"
  - "战斗规则"
  - "전투 규칙"
  - "Mental Breakdown"
  - "崩潰"
  - "崩壊"
  - "붕괴"
sources:
  - title: "Client data build 166: constant_metagame, cs, skill_eff"
    url: https://czn-live-down.game.playstove.com/patch/1.0.85302/5P340UKEBKQV/pack-166-a248701680af/main/manifest.ssra.zst
  - title: "Client data build 166: text/ja/text.db"
    url: https://czn-live-down.game.playstove.com/patch/1.0.85302/5P340UKEBKQV/pack-166-a248701680af/main/manifest.ssra.zst
---

## ターンと崩壊

| 項目 | 内容 |
| --- | --- |
| ターン開始時の基本ドロー | 5 |
| 初回の崩壊からの回復に必要な崩壊カード | 5 |
| 崩壊を繰り返すごとに増える崩壊カード | 1 |

## 状態効果

| 状態 | 効果 |
| --- | --- |
| 士気 | 1 スタックごとにダメージ量 +20% |
| 決意 | 1 スタックごとにシールド獲得量 +20% |
| 不屈 | 1 スタックごとに被ダメージ −20% |
| 脆弱 | 被ダメージ +50%、発動時に 1 スタック減少 |
| 弱体化 | ダメージ量 −25%、発動時に 1 スタック減少 |
| 損傷 | シールド獲得量 −50%、発動時に 1 スタック減少 |
| ダメージ減少 | 被ダメージ −15%、発動時に 1 スタック減少 |
| 苦痛 | 最大 20 スタック、ターン終了時の発動で半減 |
