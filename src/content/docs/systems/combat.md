---
title: "Damage formula"
description: "A hit in Chaos Zero Nightmare deals Attack × card % × a constant × bonuses × enemy defense × Critical Damage."
appliesTo: "Chaos Zero Nightmare, global service: player tests of 2025-10 to 2026-11, client data build 166"
caveat: "The enemy's defense multiplier is not shown in the game and falls in harder stages, so the damage of the same hit differs from stage to stage."
lastVerified: 2026-12-23
aliases:
  - "Damage calculation"
  - "Combat formulas"
  - "傷害計算公式"
  - "伤害计算公式"
  - "데미지 공식"
  - "데미지 계산식"
  - "傷害公式"
  - "伤害公式"
  - "ダメージ計算式"
  - "피해량 공식"
sources:
  - title: "Prydwen: Damage, Shielding & Healing Formula (11/04/2026)"
    url: https://www.prydwen.gg/chaos-zero-nightmare/guides/damage-formula
  - title: "TapTap: 游戏基础数值及机制（文本类），九江浪人 (2026-11-16)"
    url: https://www.taptap.cn/moment/871230710680127821
  - title: "GameWith: Latest Maintenance and Patch Updates (2026-04-16)"
    url: https://gamewith.net/chaoszeronightmare/71119
  - title: "カオスゼロナイトメアwiki: 各種計算式 (2026-04-26)"
    url: https://nightmare.aosns.com/%E5%90%84%E7%A8%AE%E8%A8%88%E7%AE%97%E5%BC%8F
  - title: "カオスゼロナイトメアwiki: 苦痛ダメージのダメージ計算式の検証 (2025-12-01)"
    url: https://nightmare.aosns.com/%E8%8B%A6%E7%97%9B%E3%83%80%E3%83%A1%E3%83%BC%E3%82%B8%E3%81%AE%E3%83%80%E3%83%A1%E3%83%BC%E3%82%B8%E8%A8%88%E7%AE%97%E5%BC%8F_%E3%81%AE%E6%A4%9C%E8%A8%BC
  - title: "カオスゼロナイトメアwiki: 苦痛ダメージのダメージ計算式の検証その2 (2025-12-10)"
    url: https://nightmare.aosns.com/%E8%8B%A6%E7%97%9B%E3%83%80%E3%83%A1%E3%83%BC%E3%82%B8%E3%81%AE%E3%83%80%E3%83%A1%E3%83%BC%E3%82%B8%E8%A8%88%E7%AE%97%E5%BC%8F_%E3%81%AE%E6%A4%9C%E8%A8%BC%E3%81%9D%E3%81%AE2
  - title: "カオスゼロナイトメアwiki: ベロニカのバリスタに情熱属性ダメージ量はかからない？の検証 (2025-12-01)"
    url: https://nightmare.aosns.com/%E3%83%99%E3%83%AD%E3%83%8B%E3%82%AB%E3%81%AE%E3%83%90%E3%83%AA%E3%82%B9%E3%82%BF%E3%81%AB%E6%83%85%E7%86%B1%E5%B1%9E%E6%80%A7%E3%83%80%E3%83%A1%E3%83%BC%E3%82%B8%E9%87%8F%E3%81%AF%E3%81%8B%E3%81%8B%E3%82%89%E3%81%AA%E3%81%84_%E3%81%AE%E6%A4%9C%E8%A8%BC
  - title: "カオスゼロナイトメアwiki: ベロニカのバリスタに弱点補正はかからない？の検証 (2026-02-05)"
    url: https://nightmare.aosns.com/%E3%83%99%E3%83%AD%E3%83%8B%E3%82%AB%E3%81%AE%E3%83%90%E3%83%AA%E3%82%B9%E3%82%BF%E3%81%AB%E5%BC%B1%E7%82%B9%E8%A3%9C%E6%AD%A3%E3%81%AF%E3%81%8B%E3%81%8B%E3%82%89%E3%81%AA%E3%81%84_%E3%81%AE%E6%A4%9C%E8%A8%BC
  - title: "カオスゼロナイトメアwiki: 異なる種類の乗算バフが重なった時のダメージ計算式の検証 (2025-12-05)"
    url: https://nightmare.aosns.com/%E7%95%B0%E3%81%AA%E3%82%8B%E7%A8%AE%E9%A1%9E%E3%81%AE%E4%B9%97%E7%AE%97%E3%83%90%E3%83%95%E3%81%8C%E9%87%8D%E3%81%AA%E3%81%A3%E3%81%9F%E6%99%82%E3%81%AE%E3%83%80%E3%83%A1%E3%83%BC%E3%82%B8%E8%A8%88%E7%AE%97%E5%BC%8F%E3%81%AB%E3%81%A4%E3%81%84%E3%81%A6_%E3%81%AE%E6%A4%9C%E8%A8%BC
  - title: "カオスゼロナイトメアwiki: ダメージ増加効果についての検証 (2026-11-09)"
    url: https://nightmare.aosns.com/%E3%83%80%E3%83%A1%E3%83%BC%E3%82%B8%E5%A2%97%E5%8A%A0%E5%8A%B9%E6%9E%9C%E3%81%AB%E3%81%A4%E3%81%84%E3%81%A6_%E3%81%AE%E6%A4%9C%E8%A8%BC
  - title: "syoyougame: バフとダメージ計算式 (2025-10-28)"
    url: https://syoyougame.jp/chaoszero/5712810450
  - title: "syoyougame: 属性セットと会心ダメージ(2点)の比較 (2025-11-03)"
    url: https://syoyougame.jp/chaoszero/5410311410
  - title: "Client data build 166: char_combatant, stat_list, cs, text"
    url: https://czn-live-down.game.playstove.com/patch/1.0.85302/5P340UKEBKQV/pack-166-a248701680af/main/manifest.ssra.zst
---

## Formula

Damage = Attack × card % × 0.35 or 0.36 × (1 + attribute damage %) × (1 + Extra Damage % or DoT damage %) × enemy defense × Critical Damage % on a critical hit.

"Game data" is a value in the client's tables, "player test" a relation worked out from numbers on the screen, and "player analysis" a published formula without a measurement.

| Factor | Calculation | Evidence |
| --- | --- | --- |
| Attack | (combatant + partner Attack) × (1 + Attack % of [Memory Fragments](/systems/memory-fragments/), sets and potentials) + flat Attack of Memory Fragments and Affinity; the result × (1 + Attack % of partner effects and equipment) + flat Attack of equipment | Player analysis[^pryd]; the partner's Attack takes part in the first step since the 2026-04-08 update[^gw] |
| Defense-Based Damage | Attack × 0.3 + Defense × 2.1 in place of Attack | Player analysis[^pryd][^taptap] |
| Card % | The card's Damage % after the increases below | Player test |
| Constant | 0.35 in early client data, 0.36 later[^taptap] | Game data, read by players |
| Attribute bonus | 1 + damage % of the card's attribute, such as Increase Passion Damage by % | Player test[^element] |
| Extra Damage bonus | 1 + Extra Damage %, only for Extra Attacks | Player analysis[^pryd][^taptap] |
| DoT bonus | 1 + DoT damage %, only for damage over time | Player test[^agony2] |
| Enemy defense | A multiplier between 0 and 1, lower in harder stages | Player test, only as a product with the constant[^agony] |
| Critical Damage | Critical Damage % ÷ 100 on a critical hit: the base 125% is ×1.25 | Base value: game data; multiplication: player test[^crit] |

- Every combatant starts with 3% Critical Chance, 125% Critical Damage and 125% Weakness Damage (game data).
- A hit of 313 became 453 as a critical hit, ×1.45.[^crit] The Critical Damage % is therefore the whole multiplier: added to 100%, even the base 125% would give ×2.25.
- The average over many hits is multiplied by 1 + Critical Chance × (Critical Damage − 100%): 50% chance with 150% damage gives ×1.25.
- One analysis multiplies the Attack % of potentials separately from that of Memory Fragments instead of adding the two.[^taptap]

## Card %

Each step works on the result of the step before.

| Step | Effect | Calculation | Example, with the % shown on the card |
| --- | --- | --- | --- |
| 1 | "+X% base Damage Amount"; the "+X% Damage Amount" that [potentials](/systems/roster-potential/) give to one card | Added to the card's base % | 100% + 10% = 110% for Rossweisse's Sword Slash |
| 2 | Card upgrades of potentials, "Increase Damage, Shield Gain, and Heal Amounts by X%" | Multiplied separately from step 3[^pryd][^taptap] | 110% × 1.2 = 132%, shown 132%[^taken] |
| 3 | "Increase Damage Amount by X%" | All added together, then multiplied | 110% with 12% and 10%, then +25%: 159.2%, shown 159%[^sum] |
| 4 | "+X% Damage Amount", such as [Morale](/systems/gear-battle/), and "+X% Damage Amount taken" on the target | Added; step 3 does not raise it | (132% + 100%) × 1.25 × 1.5 × 1.2 = 522%, shown 522%[^taken] |
| 5 | Final damage increase, such as the 20% of [Rossweisse](/combatants/rossweisse/) at Ego Manifestation stage 2 | Multiplied | 132% with 3 Morale: (132% + 60%) × 1.2 = 230.4%, shown 231%[^taken] |
| 6 | Weakness: the enemy is weak to the card's attribute | × Weakness Damage % | 102% × 1.25 = 127.5%, shown 128%[^weak] |
| 7 | Vulnerable (+50%) and other effects that increase damage taken by X% | All added together, then multiplied | 605% × (1 + 50% + 20% + 10%) = 1,089%, shown 1,089%[^taken] |
| 8 | Weaken on the attacker, damage reduction on the target | × 0.75; × (1 − reduction) | Player analysis[^pryd] |

- With a 30% increase from step 3 and the 20% final damage of step 5, the same Sword Slash gives 132% × 1.3 × 1.2 = 205.9%, shown 207%.[^taken] If potentials joined the sum of step 3, it would be 110% × (1 + 20% + 30%) × 1.2 = 198%.
- An older test fits that sum instead: in 2025-11, with 16% from potentials, a hit of 268 became 303 under a 15% set effect; 231 × (1 + 16% + 15%) = 302.6, separate multiplication gives 308.[^set]
- On a card with a base of 278%, "+20%" gives 298% and "increase by 20%" gives 333.6%. The two are equal at a base of 100%; below it "+20%" adds more.

## Enemy defense

| Stage (late 2025) | Enemies hit | Constant × enemy defense | Enemy defense with 0.35 | Enemy defense with 0.36 |
| --- | --- | --- | --- | --- |
| [The Foretold Ruin](/enemies/the-foretold-ruin/), difficulty 1 | Steeler, Saint Hound | 0.180 | 0.513 | 0.499 |
| [The Blue Pot](/enemies/the-blue-pot/), difficulty 6 | Hunchback, Saint Hound | 0.134 | 0.383 | 0.372 |

- Both enemies of a stage had the same multiplier.[^agony] One analysis has it differ from monster to monster.[^taptap]
- Damage on the screen gives only the product of the constant and enemy defense. 0.35 × 0.383 and 0.36 × 0.372 are both 0.134 and lead to the same damage.
- One hit gives the product for that enemy in that stage: damage ÷ (Attack × card %), with no critical hit and no attribute bonus. For the second stage, 97 ÷ (658 × 110%) = 0.134.
- The 2026-04-08 update changed the stats of monsters at every level;[^gw] both values are from before it.

## Worked example

[Veronica](/combatants/veronica/) with 669 Attack hits a Hunchback, which is weak to Passion, with Rapid Fire (102%) in The Blue Pot at difficulty 6. Constant × enemy defense comes from the hit of 97 that Tressa dealt there with 658 Attack and a card of 110%.

| Step | Calculation | Result |
| --- | --- | --- |
| Card % | 102% × 1.25 | 127.5% |
| Attack × card % | 669 × 127.5% | 852.98 |
| Constant × enemy defense | 97 ÷ (658 × 110%) | 0.13402 |
| Damage | 852.98 × 0.13402 | 114.31, shown 114[^weak] |
| Damage with 16% Passion damage | 114.31 × 1.16 | 132.60, shown 132[^element] |

The same 0.13402 fits other hits on that enemy:

| Hit | Calculation | Shown |
| --- | --- | --- |
| [Tressa](/combatants/tressa/), Dagger Throw 110%, 1,163 Attack | 1,163 × 110% × 0.13402 = 171.45 | 171[^agony2] |
| Tressa, Dagger Throw 110%, 1,044 Attack, 16% Void damage | 1,044 × 110% × 0.13402 × 1.16 = 178.53 | 178[^agony2] |
| Agony 50%, 1,163 Attack, 31.5% DoT damage | 1,163 × 50% × 0.13402 × 1.315 = 102.48 | 102[^agony2] |
| Agony 50%, 1,044 Attack, 24.8% DoT and 16% Void damage | 1,044 × 50% × 0.13402 × 1.248 × 1.16 = 101.27 | 101[^agony2] |

The last hit shows that DoT and attribute damage multiply: added together, 1 + 24.8% + 16% would give 98.

## Damage that skips a step

| Damage | Rule | Evidence |
| --- | --- | --- |
| Agony | No effect from damage increases, Morale, weakness, Vulnerable, Critical Damage or Extra Damage % | Player test[^agony2]; Critical Damage and Extra Damage %: player analysis[^taptap] |
| Extra Attack | Veronica's Ballista ignored weakness in a test of late 2025 and has counted it since the 2026-02-04 update;[^weak] one analysis denies it for Extra Attacks[^pryd] | Before the update: player test; since: player report |
| Fixed Damage | Not changed by any step under Card %, unless the effect says so | Player analysis[^pryd] |

[^pryd]: [Prydwen: Damage, Shielding & Healing Formula (11/04/2026)](https://www.prydwen.gg/chaos-zero-nightmare/guides/damage-formula)
[^taptap]: [TapTap: 游戏基础数值及机制（文本类），九江浪人 (2026-11-16)](https://www.taptap.cn/moment/871230710680127821)
[^gw]: [GameWith: Latest Maintenance and Patch Updates (2026-04-16)](https://gamewith.net/chaoszeronightmare/71119)
[^agony]: [カオスゼロナイトメアwiki: 苦痛ダメージのダメージ計算式の検証 (2025-12-01)](https://nightmare.aosns.com/%E8%8B%A6%E7%97%9B%E3%83%80%E3%83%A1%E3%83%BC%E3%82%B8%E3%81%AE%E3%83%80%E3%83%A1%E3%83%BC%E3%82%B8%E8%A8%88%E7%AE%97%E5%BC%8F_%E3%81%AE%E6%A4%9C%E8%A8%BC)
[^agony2]: [カオスゼロナイトメアwiki: 苦痛ダメージのダメージ計算式の検証その2 (2025-12-10)](https://nightmare.aosns.com/%E8%8B%A6%E7%97%9B%E3%83%80%E3%83%A1%E3%83%BC%E3%82%B8%E3%81%AE%E3%83%80%E3%83%A1%E3%83%BC%E3%82%B8%E8%A8%88%E7%AE%97%E5%BC%8F_%E3%81%AE%E6%A4%9C%E8%A8%BC%E3%81%9D%E3%81%AE2)
[^element]: [カオスゼロナイトメアwiki: ベロニカのバリスタに情熱属性ダメージ量はかからない？の検証 (2025-12-01)](https://nightmare.aosns.com/%E3%83%99%E3%83%AD%E3%83%8B%E3%82%AB%E3%81%AE%E3%83%90%E3%83%AA%E3%82%B9%E3%82%BF%E3%81%AB%E6%83%85%E7%86%B1%E5%B1%9E%E6%80%A7%E3%83%80%E3%83%A1%E3%83%BC%E3%82%B8%E9%87%8F%E3%81%AF%E3%81%8B%E3%81%8B%E3%82%89%E3%81%AA%E3%81%84_%E3%81%AE%E6%A4%9C%E8%A8%BC)
[^weak]: [カオスゼロナイトメアwiki: ベロニカのバリスタに弱点補正はかからない？の検証 (2026-02-05)](https://nightmare.aosns.com/%E3%83%99%E3%83%AD%E3%83%8B%E3%82%AB%E3%81%AE%E3%83%90%E3%83%AA%E3%82%B9%E3%82%BF%E3%81%AB%E5%BC%B1%E7%82%B9%E8%A3%9C%E6%AD%A3%E3%81%AF%E3%81%8B%E3%81%8B%E3%82%89%E3%81%AA%E3%81%84_%E3%81%AE%E6%A4%9C%E8%A8%BC)
[^sum]: [カオスゼロナイトメアwiki: 異なる種類の乗算バフが重なった時のダメージ計算式の検証 (2025-12-05)](https://nightmare.aosns.com/%E7%95%B0%E3%81%AA%E3%82%8B%E7%A8%AE%E9%A1%9E%E3%81%AE%E4%B9%97%E7%AE%97%E3%83%90%E3%83%95%E3%81%8C%E9%87%8D%E3%81%AA%E3%81%A3%E3%81%9F%E6%99%82%E3%81%AE%E3%83%80%E3%83%A1%E3%83%BC%E3%82%B8%E8%A8%88%E7%AE%97%E5%BC%8F%E3%81%AB%E3%81%A4%E3%81%84%E3%81%A6_%E3%81%AE%E6%A4%9C%E8%A8%BC)
[^taken]: [カオスゼロナイトメアwiki: ダメージ増加効果についての検証 (2026-11-09)](https://nightmare.aosns.com/%E3%83%80%E3%83%A1%E3%83%BC%E3%82%B8%E5%A2%97%E5%8A%A0%E5%8A%B9%E6%9E%9C%E3%81%AB%E3%81%A4%E3%81%84%E3%81%A6_%E3%81%AE%E6%A4%9C%E8%A8%BC)
[^crit]: [syoyougame: バフとダメージ計算式 (2025-10-28)](https://syoyougame.jp/chaoszero/5712810450)
[^set]: [syoyougame: 属性セットと会心ダメージ(2点)の比較 (2025-11-03)](https://syoyougame.jp/chaoszero/5410311410)
