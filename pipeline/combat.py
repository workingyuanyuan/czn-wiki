"""Write `systems/combat.md` in every language: how the damage of a hit is calculated.

  python3 -I pipeline/combat.py

The facts and sentences are here, not in a table of the client: the formula comes from players' tests
and published analyses (SOURCES.md, "Damage formula"). Needs no cache. `build_systems.py` writes the
page too and takes TITLE and FACT for the system index. `check()` works out every number again that the
page sets beside one shown in the game, and stops when one no longer fits.
"""

import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DOCS = ROOT / "src" / "content" / "docs"
PINS = json.loads((ROOT / "records" / "pins.json").read_text())
VERIFIED = "2026-12-23"  # the day the page was last read against its sources
FOLDERS = {"en": "", "zh-TW": "zh-tw", "zh-CN": "zh-cn", "ja": "ja", "ko": "ko"}
ORDER = list(FOLDERS)
AOSNS = "https://nightmare.aosns.com/"

TITLE = dict(zip(ORDER, ("Damage formula", "傷害公式", "伤害公式", "ダメージ計算式", "피해량 공식")))
FACT = dict(zip(ORDER, (
    "Attack × card % × constant × bonuses × enemy defense × Critical Damage",
    "攻擊力 × 卡牌% × 常數 × 加成 × 敵人防禦係數 × 暴擊傷害",
    "攻击力 × 卡牌% × 常数 × 加成 × 敌人防御系数 × 暴击伤害",
    "攻撃力 × カード% × 定数 × 補正 × 敵の防御係数 × 会心ダメージ",
    "공격력 × 카드 % × 상수 × 보너스 × 적 방어 계수 × 치명피해")))
# Whole names only: a page alias is taken out of other pages' prose before the ledger reads it.
ALIASES = ["Damage calculation", "Combat formulas", "傷害計算公式", "伤害计算公式", "데미지 공식", "데미지 계산식"]
DESC = dict(zip(ORDER, (
    "A hit in Chaos Zero Nightmare deals Attack × card % × a constant × bonuses × enemy defense × Critical Damage.",
    "《卡厄思夢境》的傷害是攻擊力 × 卡牌% × 常數 × 屬性等加成 × 敵人防禦係數 × 暴擊傷害。",
    "《卡厄思梦境》的伤害是攻击力 × 卡牌% × 常数 × 属性等加成 × 敌人防御系数 × 暴击伤害。",
    "『カオスゼロナイトメア』のダメージは攻撃力 × カード% × 定数 × 属性などの補正 × 敵の防御係数 × 会心ダメージ。",
    "《카오스 제로 나이트메어》의 피해량은 공격력 × 카드 % × 상수 × 속성 등 보너스 × 적 방어 계수 × 치명피해다.")))
APPLIES = dict(zip(ORDER, (
    "Chaos Zero Nightmare, global service: player tests of 2025-10 to 2026-11, client data build {b}",
    "《卡厄思夢境》國際服：2025-10 至 2026-11 的玩家實測、客戶端資料 build {b}",
    "《卡厄思梦境》国际服：2025-10 至 2026-11 的玩家实测、客户端数据 build {b}",
    "『カオスゼロナイトメア』グローバル版：2025-10〜2026-11 のプレイヤーの検証、クライアントデータ build {b}",
    "《카오스 제로 나이트메어》 글로벌 서비스: 2025-10~2026-11의 플레이어 실측, 클라이언트 데이터 build {b}")))
CAVEAT = dict(zip(ORDER, (
    "The enemy's defense multiplier is not shown in the game and falls in harder stages, so the damage of the same hit differs from stage to stage.",
    "敵人的防禦係數不會顯示在遊戲中，關卡越難就越低，所以同一次攻擊在不同關卡的傷害不同。",
    "敌人的防御系数不会显示在游戏中，关卡越难就越低，所以同一次攻击在不同关卡的伤害不同。",
    "敵の防御係数はゲーム画面に表示されず、難しいステージほど下がるため、同じ攻撃でもステージによってダメージが違う。",
    "적의 방어 계수는 게임 화면에 표시되지 않고 어려운 스테이지일수록 낮아지므로, 같은 공격도 스테이지마다 피해량이 다르다.")))

# (url, title); FOOT names the ones a footnote links.
SOURCES = {
    "pryd": ("https://www.prydwen.gg/chaos-zero-nightmare/guides/damage-formula", "Prydwen: Damage, Shielding & Healing Formula (11/04/2026)"),
    "taptap": ("https://www.taptap.cn/moment/871230710680127821", "TapTap: 游戏基础数值及机制（文本类），九江浪人 (2026-11-16)"),
    "gw": ("https://gamewith.net/chaoszeronightmare/71119", "GameWith: Latest Maintenance and Patch Updates (2026-04-16)"),
    "wiki": (AOSNS + "%E5%90%84%E7%A8%AE%E8%A8%88%E7%AE%97%E5%BC%8F", "カオスゼロナイトメアwiki: 各種計算式 (2026-04-26)"),
    "agony": (AOSNS + "%E8%8B%A6%E7%97%9B%E3%83%80%E3%83%A1%E3%83%BC%E3%82%B8%E3%81%AE%E3%83%80%E3%83%A1%E3%83%BC%E3%82%B8%E8%A8%88%E7%AE%97%E5%BC%8F_%E3%81%AE%E6%A4%9C%E8%A8%BC", "カオスゼロナイトメアwiki: 苦痛ダメージのダメージ計算式の検証 (2025-12-01)"),
    "agony2": (AOSNS + "%E8%8B%A6%E7%97%9B%E3%83%80%E3%83%A1%E3%83%BC%E3%82%B8%E3%81%AE%E3%83%80%E3%83%A1%E3%83%BC%E3%82%B8%E8%A8%88%E7%AE%97%E5%BC%8F_%E3%81%AE%E6%A4%9C%E8%A8%BC%E3%81%9D%E3%81%AE2", "カオスゼロナイトメアwiki: 苦痛ダメージのダメージ計算式の検証その2 (2025-12-10)"),
    "element": (AOSNS + "%E3%83%99%E3%83%AD%E3%83%8B%E3%82%AB%E3%81%AE%E3%83%90%E3%83%AA%E3%82%B9%E3%82%BF%E3%81%AB%E6%83%85%E7%86%B1%E5%B1%9E%E6%80%A7%E3%83%80%E3%83%A1%E3%83%BC%E3%82%B8%E9%87%8F%E3%81%AF%E3%81%8B%E3%81%8B%E3%82%89%E3%81%AA%E3%81%84_%E3%81%AE%E6%A4%9C%E8%A8%BC", "カオスゼロナイトメアwiki: ベロニカのバリスタに情熱属性ダメージ量はかからない？の検証 (2025-12-01)"),
    "weak": (AOSNS + "%E3%83%99%E3%83%AD%E3%83%8B%E3%82%AB%E3%81%AE%E3%83%90%E3%83%AA%E3%82%B9%E3%82%BF%E3%81%AB%E5%BC%B1%E7%82%B9%E8%A3%9C%E6%AD%A3%E3%81%AF%E3%81%8B%E3%81%8B%E3%82%89%E3%81%AA%E3%81%84_%E3%81%AE%E6%A4%9C%E8%A8%BC", "カオスゼロナイトメアwiki: ベロニカのバリスタに弱点補正はかからない？の検証 (2026-02-05)"),
    "sum": (AOSNS + "%E7%95%B0%E3%81%AA%E3%82%8B%E7%A8%AE%E9%A1%9E%E3%81%AE%E4%B9%97%E7%AE%97%E3%83%90%E3%83%95%E3%81%8C%E9%87%8D%E3%81%AA%E3%81%A3%E3%81%9F%E6%99%82%E3%81%AE%E3%83%80%E3%83%A1%E3%83%BC%E3%82%B8%E8%A8%88%E7%AE%97%E5%BC%8F%E3%81%AB%E3%81%A4%E3%81%84%E3%81%A6_%E3%81%AE%E6%A4%9C%E8%A8%BC", "カオスゼロナイトメアwiki: 異なる種類の乗算バフが重なった時のダメージ計算式の検証 (2025-12-05)"),
    "taken": (AOSNS + "%E3%83%80%E3%83%A1%E3%83%BC%E3%82%B8%E5%A2%97%E5%8A%A0%E5%8A%B9%E6%9E%9C%E3%81%AB%E3%81%A4%E3%81%84%E3%81%A6_%E3%81%AE%E6%A4%9C%E8%A8%BC", "カオスゼロナイトメアwiki: ダメージ増加効果についての検証 (2026-11-09)"),
    "crit": ("https://syoyougame.jp/chaoszero/5712810450", "syoyougame: バフとダメージ計算式 (2025-10-28)"),
    "set": ("https://syoyougame.jp/chaoszero/5410311410", "syoyougame: 属性セットと会心ダメージ(2点)の比較 (2025-11-03)"),
    "client": (PINS["host"] + PINS["build"] + "/main/manifest.ssra.zst", f"Client data build {PINS['build_number']}: char_combatant, stat_list, cs, text"),
}
FOOT = [k for k in SOURCES if k not in ("wiki", "client")]

# The multiplier of the test stage (The Blue Pot, difficulty 6): constant × enemy defense.
K = 97 / (658 * 1.10)
# (attack × everything but K, number shown in the game)
HITS = [(658 * 1.10, 97), (658 * 0.5, 44), (669 * 1.02 * 1.25, 114), (669 * 1.02 * 1.25 * 1.16, 132), (1163 * 1.10, 171), (1044 * 1.10 * 1.16, 178),
        (1163 * 0.5 * 1.315, 102), (1044 * 0.5 * 1.248 * 1.16, 101), (669 * (1.65 * 1.1 + 0.2), 180), (669 * (1.65 * 1.1 + 0.2) * 1.16, 209)]


def check():
    for x, shown in HITS:
        assert math.floor(x * K + 1e-9) == shown, (x * K, shown)
    for x, shown in ((658 * 1.10 * 0.35 * 0.513, 130), (658 * 0.5 * 0.35 * 0.513, 59)):
        assert round(x) == shown, (x, shown)  # 129.96: the tester rounded the multiplier to three digits
    for x, shown in ((110 * 1.22 + 25, 159), ((132 + 100) * 1.25 * 1.5 * 1.2, 522), ((132 + 60) * 1.2, 231), (605 * 1.8, 1089), (102 * 1.25, 128), ((100 + 10) * 1.2, 132), ((100 + 10) * 1.2 * 1.3 * 1.2, 207)):
        assert abs(x - shown) < 1.1, (x, shown)  # the card shows whole percents, cut or raised at each step
    assert round(453 / 313, 2) == 1.45 and round(268 / 1.16 * 1.31, 1) in (302.6, 302.7)


BODY = {
    "en": """## Formula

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
""",
    "zh-TW": """## 公式

傷害 = 攻擊力 × 卡牌% × 0.35 或 0.36 ×（1 + 屬性傷害%）×（1 + 額外傷害% 或持續傷害%）× 敵人防禦係數，暴擊時再 × 暴擊傷害%。

「遊戲資料」是客戶端資料表中的數值，「玩家實測」是由畫面上的數字推得的關係，「玩家分析」是沒有附實測的公開公式。

| 項目 | 計算方式 | 依據 |
| --- | --- | --- |
| 攻擊力 | （戰鬥員 + 夥伴的攻擊力）×（1 + [記憶碎片](/zh-tw/systems/memory-fragments/)、套裝與潛力的攻擊力%）+ 記憶碎片與好感度的固定攻擊力；結果 ×（1 + 夥伴效果與裝備的攻擊力%）+ 裝備的固定攻擊力 | 玩家分析[^pryd]；2026-04-08 更新起，夥伴的攻擊力也計入第一步[^gw] |
| 基於防禦的傷害 | 以攻擊力 × 0.3 + 防禦力 × 2.1 取代攻擊力 | 玩家分析[^pryd][^taptap] |
| 卡牌% | 卡牌的傷害%，經過下方各項增減之後 | 玩家實測 |
| 常數 | 早期客戶端資料為 0.35，後來為 0.36[^taptap] | 遊戲資料，由玩家讀出 |
| 屬性傷害加成 | 1 + 該卡牌屬性的傷害%，例如熱情屬性傷害% | 玩家實測[^element] |
| 額外傷害加成 | 1 + 額外傷害%，只用於額外攻擊 | 玩家分析[^pryd][^taptap] |
| 持續傷害加成 | 1 + 持續傷害%，只用於持續傷害 | 玩家實測[^agony2] |
| 敵人防禦係數 | 介於 0 與 1 之間，關卡越難越低 | 玩家實測，只測得與常數的乘積[^agony] |
| 暴擊傷害 | 暴擊時乘以暴擊傷害% ÷ 100：基礎的 125% 即 ×1.25 | 基礎值為遊戲資料；相乘關係為玩家實測[^crit] |

- 每名戰鬥員的基礎暴擊率為 3%、暴擊傷害 125%、弱點傷害量 125%（遊戲資料）。
- 同一次攻擊未暴擊為 313，暴擊為 453，即 ×1.45。[^crit]因此暴擊傷害% 就是完整的倍數：若再加上 100%，連基礎的 125% 都會是 ×2.25。
- 多次攻擊的平均要乘以 1 + 暴擊率 ×（暴擊傷害 − 100%）：暴擊率 50%、暴擊傷害 150% 時為 ×1.25。
- 有一份分析把潛力的攻擊力% 與記憶碎片的攻擊力% 分開相乘，而不是相加。[^taptap]

## 卡牌%

每一步都以前一步的結果計算。

| 步驟 | 效果 | 計算方式 | 例子與卡牌上顯示的% |
| --- | --- | --- | --- |
| 1 | 「基本傷害量+X%」；[潛力](/zh-tw/systems/roster-potential/)給單張卡牌的「傷害量+X%」 | 加到卡牌的基礎% | 羅斯薇瑟的劍擊：100% + 10% = 110% |
| 2 | 潛力的卡牌強化（傷害量、護盾獲得量與治癒量增加X%） | 與第 3 步分開相乘[^pryd][^taptap] | 110% × 1.2 = 132%，顯示 132%[^taken] |
| 3 | 「傷害量增加X%」 | 全部相加後再相乘 | 110% 有 12% 與 10%，再 +25%：159.2%，顯示 159%[^sum] |
| 4 | 「傷害量+X%」，例如[士氣](/zh-tw/systems/gear-battle/)，以及目標身上的「受到的傷害量+X%」 | 直接加上，不會被第 3 步放大 | （132% + 100%）× 1.25 × 1.5 × 1.2 = 522%，顯示 522%[^taken] |
| 5 | 最終傷害增加，例如[羅斯薇瑟](/zh-tw/combatants/rossweisse/)顯現自我意識第 2 階段的 20% | 相乘 | 132% 加 3 層士氣：（132% + 60%）× 1.2 = 230.4%，顯示 231%[^taken] |
| 6 | 弱點：敵人的弱點屬性與卡牌屬性相同 | × 弱點傷害量% | 102% × 1.25 = 127.5%，顯示 128%[^weak] |
| 7 | 脆弱（+50%）與其他「受到的傷害量增加X%」的效果 | 全部相加後再相乘 | 605% ×（1 + 50% + 20% + 10%）= 1,089%，顯示 1,089%[^taken] |
| 8 | 攻擊者的削弱、目標的傷害減少 | × 0.75；×（1 − 減少%） | 玩家分析[^pryd] |

- 同一張劍擊有第 3 步的 30% 與最終傷害 20% 時，132% × 1.3 × 1.2 = 205.9%，顯示 207%。[^taken]若潛力計入第 3 步的總和，則為 110% ×（1 + 20% + 30%）× 1.2 = 198%。
- 較早的一次實測符合相加：2025-11，潛力有 16% 時，268 的傷害在 15% 的套裝效果下變成 303；231 ×（1 + 16% + 15%）= 302.6，分開相乘則為 308。[^set]
- 基礎 278% 的卡牌，「+20%」得到 298%，「增加20%」得到 333.6%。基礎為 100% 時兩者相同，低於 100% 時「+20%」加得較多。

## 敵人防禦係數

| 關卡（2025 年底） | 受擊的敵人 | 常數 × 防禦係數 | 常數取 0.35 時的防禦係數 | 常數取 0.36 時的防禦係數 |
| --- | --- | --- | --- | --- |
| [降臨的混沌](/zh-tw/enemies/the-foretold-ruin/)，難度 1 | 竊取者、聖犬 | 0.180 | 0.513 | 0.499 |
| [藍壺](/zh-tw/enemies/the-blue-pot/)，難度 6 | 駝背獸、聖犬 | 0.134 | 0.383 | 0.372 |

- 同一關卡的兩種敵人係數相同。[^agony]有一份分析認為係數因怪物而異。[^taptap]
- 由畫面上的傷害只能求出常數與防禦係數的乘積。0.35 × 0.383 與 0.36 × 0.372 都是 0.134，算出的傷害相同。
- 打一次就能求出該關卡中該敵人的乘積：傷害 ÷（攻擊力 × 卡牌%），前提是沒有暴擊與屬性傷害加成。以第二個關卡為例，97 ÷（658 × 110%）= 0.134。
- 2026-04-08 更新調整了各等級怪物的能力值，[^gw]上表兩個數值都是更新前的。

## 計算實例

攻擊力 669 的[維若妮卡](/zh-tw/combatants/veronica/)在難度 6 的藍壺，以速射彈（102%）攻擊弱點為熱情屬性的駝背獸。常數 × 防禦係數由德蕾莎以攻擊力 658、110% 的卡牌在同一關卡打出的 97 求得。

| 步驟 | 計算 | 結果 |
| --- | --- | --- |
| 卡牌% | 102% × 1.25 | 127.5% |
| 攻擊力 × 卡牌% | 669 × 127.5% | 852.98 |
| 常數 × 防禦係數 | 97 ÷（658 × 110%）| 0.13402 |
| 傷害 | 852.98 × 0.13402 | 114.31，顯示 114[^weak] |
| 有熱情屬性傷害 16% 時的傷害 | 114.31 × 1.16 | 132.60，顯示 132[^element] |

同一個 0.13402 也符合打在該敵人身上的其他攻擊：

| 攻擊 | 計算 | 顯示 |
| --- | --- | --- |
| [德蕾莎](/zh-tw/combatants/tressa/)的投擲匕首 110%，攻擊力 1,163 | 1,163 × 110% × 0.13402 = 171.45 | 171[^agony2] |
| 德蕾莎的投擲匕首 110%，攻擊力 1,044，虛無屬性傷害 16% | 1,044 × 110% × 0.13402 × 1.16 = 178.53 | 178[^agony2] |
| 痛苦 50%，攻擊力 1,163，持續傷害 31.5% | 1,163 × 50% × 0.13402 × 1.315 = 102.48 | 102[^agony2] |
| 痛苦 50%，攻擊力 1,044，持續傷害 24.8%、虛無屬性傷害 16% | 1,044 × 50% × 0.13402 × 1.248 × 1.16 = 101.27 | 101[^agony2] |

最後一次攻擊顯示持續傷害與屬性傷害是相乘：若相加，1 + 24.8% + 16% 只會得到 98。

## 不適用部分步驟的傷害

| 傷害 | 規則 | 依據 |
| --- | --- | --- |
| 痛苦 | 不受傷害量增加、士氣、弱點、脆弱、暴擊傷害與額外傷害% 影響 | 玩家實測[^agony2]；暴擊傷害與額外傷害% 為玩家分析[^taptap] |
| 額外攻擊 | 維若妮卡的投射機在 2025 年底的實測中不計弱點，自 2026-02-04 更新起計算弱點；[^weak]有一份分析認為額外攻擊不計弱點[^pryd] | 更新前為玩家實測，更新後為玩家回報 |
| 固定傷害 | 「卡牌%」各步驟都不改變它，效果另有說明者除外 | 玩家分析[^pryd] |
""",
    "zh-CN": """## 公式

伤害 = 攻击力 × 卡牌% × 0.35 或 0.36 ×（1 + 属性伤害%）×（1 + 额外伤害% 或持续伤害%）× 敌人防御系数，暴击时再 × 暴击伤害%。

“游戏数据”是客户端数据表中的数值，“玩家实测”是由画面上的数字推得的关系，“玩家分析”是没有附实测的公开公式。

| 项目 | 计算方式 | 依据 |
| --- | --- | --- |
| 攻击力 | （战斗员 + 伙伴的攻击力）×（1 + [记忆碎片](/zh-cn/systems/memory-fragments/)、套装与潜力的攻击力%）+ 记忆碎片与好感度的固定攻击力；结果 ×（1 + 伙伴效果与装备的攻击力%）+ 装备的固定攻击力 | 玩家分析[^pryd]；2026-04-08 更新起，伙伴的攻击力也计入第一步[^gw] |
| 基于防御的伤害 | 以攻击力 × 0.3 + 防御力 × 2.1 取代攻击力 | 玩家分析[^pryd][^taptap] |
| 卡牌% | 卡牌的伤害%，经过下方各项增减之后 | 玩家实测 |
| 常数 | 早期客户端数据为 0.35，后来为 0.36[^taptap] | 游戏数据，由玩家读出 |
| 属性伤害加成 | 1 + 该卡牌属性的伤害%，例如热情属性伤害% | 玩家实测[^element] |
| 额外伤害加成 | 1 + 额外伤害%，只用于额外攻击 | 玩家分析[^pryd][^taptap] |
| 持续伤害加成 | 1 + 持续伤害%，只用于持续伤害 | 玩家实测[^agony2] |
| 敌人防御系数 | 介于 0 与 1 之间，关卡越难越低 | 玩家实测，只测得与常数的乘积[^agony] |
| 暴击伤害 | 暴击时乘以暴击伤害% ÷ 100：基础的 125% 即 ×1.25 | 基础值为游戏数据；相乘关系为玩家实测[^crit] |

- 每名战斗员的基础暴击率为 3%、暴击伤害 125%、弱点伤害 125%（游戏数据）。
- 同一次攻击未暴击为 313，暴击为 453，即 ×1.45。[^crit]因此暴击伤害% 就是完整的倍数：若再加上 100%，连基础的 125% 都会是 ×2.25。
- 多次攻击的平均要乘以 1 + 暴击率 ×（暴击伤害 − 100%）：暴击率 50%、暴击伤害 150% 时为 ×1.25。
- 有一份分析把潜力的攻击力% 与记忆碎片的攻击力% 分开相乘，而不是相加。[^taptap]

## 卡牌%

每一步都以前一步的结果计算。

| 步骤 | 效果 | 计算方式 | 例子与卡牌上显示的% |
| --- | --- | --- | --- |
| 1 | “基础伤害量+X%”；[潜力](/zh-cn/systems/roster-potential/)给单张卡牌的“伤害量+X%” | 加到卡牌的基础% | Rossweisse 的 Sword Slash：100% + 10% = 110% |
| 2 | 潜力的卡牌强化（伤害、护盾与治疗提升 X%） | 与第 3 步分开相乘[^pryd][^taptap] | 110% × 1.2 = 132%，显示 132%[^taken] |
| 3 | “伤害总量提升X%” | 全部相加后再相乘 | 110% 有 12% 与 10%，再 +25%：159.2%，显示 159%[^sum] |
| 4 | “伤害量+X%”，例如[士气](/zh-cn/systems/gear-battle/)，以及目标身上的“受到的伤害量+X%” | 直接加上，不会被第 3 步放大 | （132% + 100%）× 1.25 × 1.5 × 1.2 = 522%，显示 522%[^taken] |
| 5 | 最终伤害增加，例如 [Rossweisse](/zh-cn/combatants/rossweisse/) 显现自我意识第 2 阶段的 20% | 相乘 | 132% 加 3 层士气：（132% + 60%）× 1.2 = 230.4%，显示 231%[^taken] |
| 6 | 弱点：敌人的弱点属性与卡牌属性相同 | × 弱点伤害% | 102% × 1.25 = 127.5%，显示 128%[^weak] |
| 7 | 脆弱（+50%）与其他使受到的伤害提升 X% 的效果 | 全部相加后再相乘 | 605% ×（1 + 50% + 20% + 10%）= 1,089%，显示 1,089%[^taken] |
| 8 | 攻击者的弱化、目标的伤害减少 | × 0.75；×（1 − 减少%） | 玩家分析[^pryd] |

- 同一张 Sword Slash 有第 3 步的 30% 与最终伤害 20% 时，132% × 1.3 × 1.2 = 205.9%，显示 207%。[^taken]若潜力计入第 3 步的总和，则为 110% ×（1 + 20% + 30%）× 1.2 = 198%。
- 较早的一次实测符合相加：2025-11，潜力有 16% 时，268 的伤害在 15% 的套装效果下变成 303；231 ×（1 + 16% + 15%）= 302.6，分开相乘则为 308。[^set]
- 基础 278% 的卡牌，“伤害量+20%”得到 298%，“伤害总量提升20%”得到 333.6%。基础为 100% 时两者相同，低于 100% 时“伤害量+20%”加得较多。

## 敌人防御系数

| 关卡（2025 年底） | 受击的敌人 | 常数 × 防御系数 | 常数取 0.35 时的防御系数 | 常数取 0.36 时的防御系数 |
| --- | --- | --- | --- | --- |
| [降临的混沌](/zh-cn/enemies/the-foretold-ruin/)，难度 1 | 窃取者、圣犬 | 0.180 | 0.513 | 0.499 |
| [蓝罐](/zh-cn/enemies/the-blue-pot/)，难度 6 | 驼背兽、圣犬 | 0.134 | 0.383 | 0.372 |

- 同一关卡的两种敌人系数相同。[^agony]有一份分析认为系数因怪物而异。[^taptap]
- 由画面上的伤害只能求出常数与防御系数的乘积。0.35 × 0.383 与 0.36 × 0.372 都是 0.134，算出的伤害相同。
- 打一次就能求出该关卡中该敌人的乘积：伤害 ÷（攻击力 × 卡牌%），前提是没有暴击与属性伤害加成。以第二个关卡为例，97 ÷（658 × 110%）= 0.134。
- 2026-04-08 更新调整了各等级怪物的能力值，[^gw]上表两个数值都是更新前的。

## 计算实例

攻击力 669 的[维罗妮卡](/zh-cn/combatants/veronica/)在难度 6 的蓝罐，以速射弩（102%）攻击弱点为热情属性的驼背兽。常数 × 防御系数由特莱莎以攻击力 658、110% 的卡牌在同一关卡打出的 97 求得。

| 步骤 | 计算 | 结果 |
| --- | --- | --- |
| 卡牌% | 102% × 1.25 | 127.5% |
| 攻击力 × 卡牌% | 669 × 127.5% | 852.98 |
| 常数 × 防御系数 | 97 ÷（658 × 110%）| 0.13402 |
| 伤害 | 852.98 × 0.13402 | 114.31，显示 114[^weak] |
| 有热情属性伤害 16% 时的伤害 | 114.31 × 1.16 | 132.60，显示 132[^element] |

同一个 0.13402 也符合打在该敌人身上的其他攻击：

| 攻击 | 计算 | 显示 |
| --- | --- | --- |
| [特莱莎](/zh-cn/combatants/tressa/)的投掷匕首 110%，攻击力 1,163 | 1,163 × 110% × 0.13402 = 171.45 | 171[^agony2] |
| 特莱莎的投掷匕首 110%，攻击力 1,044，虚无属性伤害 16% | 1,044 × 110% × 0.13402 × 1.16 = 178.53 | 178[^agony2] |
| 痛苦 50%，攻击力 1,163，持续伤害 31.5% | 1,163 × 50% × 0.13402 × 1.315 = 102.48 | 102[^agony2] |
| 痛苦 50%，攻击力 1,044，持续伤害 24.8%、虚无属性伤害 16% | 1,044 × 50% × 0.13402 × 1.248 × 1.16 = 101.27 | 101[^agony2] |

最后一次攻击显示持续伤害与属性伤害是相乘：若相加，1 + 24.8% + 16% 只会得到 98。

## 不适用部分步骤的伤害

| 伤害 | 规则 | 依据 |
| --- | --- | --- |
| 痛苦 | 不受伤害总量提升、士气、弱点、脆弱、暴击伤害与额外伤害% 影响 | 玩家实测[^agony2]；暴击伤害与额外伤害% 为玩家分析[^taptap] |
| 额外攻击 | 维罗妮卡的弩炮在 2025 年底的实测中不计弱点，自 2026-02-04 更新起计算弱点；[^weak]有一份分析认为额外攻击不计弱点[^pryd] | 更新前为玩家实测，更新后为玩家反馈 |
| 固定伤害 | “卡牌%”各步骤都不改变它，效果另有说明者除外 | 玩家分析[^pryd] |
""",
    "ja": """## 計算式

ダメージ = 攻撃力 × カード% × 0.35 または 0.36 ×（1 + 属性ダメージ%）×（1 + 追加ダメージ% または持続ダメージ%）× 敵の防御係数。会心時はさらに × 会心ダメージ%。

「ゲームデータ」はクライアントのテーブルにある値、「プレイヤーの検証」は画面の数字から導いた関係、「プレイヤーの分析」は実測を伴わない公開の計算式。

| 項目 | 計算 | 根拠 |
| --- | --- | --- |
| 攻撃力 | （戦闘員 + パートナーの攻撃力）×（1 + [記憶の欠片](/ja/systems/memory-fragments/)・セット・潜在力の攻撃力%）+ 記憶の欠片と好感度の攻撃力（固定値）。その結果 ×（1 + パートナーの効果と装備の攻撃力%）+ 装備の攻撃力（固定値） | プレイヤーの分析[^pryd]。2026-04-08 のアップデートから、パートナーの攻撃力も最初の段階に入る[^gw] |
| 防御依存ダメージ | 攻撃力の代わりに、攻撃力 × 0.3 + 防御力 × 2.1 | プレイヤーの分析[^pryd][^taptap] |
| カード% | カードのダメージ%に、下の増減を加えたあとの値 | プレイヤーの検証 |
| 定数 | 初期のクライアントデータでは 0.35、のちに 0.36[^taptap] | ゲームデータ（プレイヤーが読み取ったもの） |
| 属性ダメージ補正 | 1 + カードの属性のダメージ%（情熱属性ダメージ%など） | プレイヤーの検証[^element] |
| 追加ダメージ補正 | 1 + 追加ダメージ%。追加攻撃だけにかかる | プレイヤーの分析[^pryd][^taptap] |
| 持続ダメージ補正 | 1 + 持続ダメージ%。持続ダメージだけにかかる | プレイヤーの検証[^agony2] |
| 敵の防御係数 | 0 と 1 の間の値で、難しいステージほど低い | プレイヤーの検証（定数との積のみ）[^agony] |
| 会心ダメージ | 会心時に会心ダメージ% ÷ 100 を掛ける。基本の 125% は ×1.25 | 基本値はゲームデータ、掛け算はプレイヤーの検証[^crit] |

- どの戦闘員も、基本の会心率は 3%、会心ダメージは 125%、弱点ダメージ量は 125%（ゲームデータ）。
- 同じ攻撃が通常 313、会心 453 で、×1.45 になった。[^crit]したがって会心ダメージ% がそのまま倍率になる。100% に足すなら、基本の 125% でも ×2.25 になる。
- 何度も攻撃したときの平均には 1 + 会心率 ×（会心ダメージ − 100%）を掛ける。会心率 50%、会心ダメージ 150% なら ×1.25。
- 潜在力の攻撃力% と記憶の欠片の攻撃力% を足さず、別々に掛ける分析もある。[^taptap]

## カード%

各段階は、前の段階の結果に対して計算する。

| 段階 | 効果 | 計算 | 例とカードに表示される% |
| --- | --- | --- | --- |
| 1 | 「基本ダメージ量+X%」と、[潜在力](/ja/systems/roster-potential/)が特定のカードに与える「ダメージ量+X%」 | カードの基本%に足す | ロスヴァイセの剣撃：100% + 10% = 110% |
| 2 | 潜在力のカード強化（ダメージ量・シールド獲得量・治癒量X%増加） | 段階 3 とは別に掛ける[^pryd][^taptap] | 110% × 1.2 = 132%、表示は 132%[^taken] |
| 3 | 「ダメージ量X%増加」 | すべて足してから掛ける | 110% に 12% と 10%、さらに +25%：159.2%、表示は 159%[^sum] |
| 4 | [士気](/ja/systems/gear-battle/)などの「ダメージ量+X%」と、対象の「受けるダメージ量+X%」 | そのまま足す。段階 3 では増えない | （132% + 100%）× 1.25 × 1.5 × 1.2 = 522%、表示は 522%[^taken] |
| 5 | [ロスヴァイセ](/ja/combatants/rossweisse/)のエゴ発現 2 段階目の 20% など、最終ダメージの増加 | 掛ける | 132% に士気 3：（132% + 60%）× 1.2 = 230.4%、表示は 231%[^taken] |
| 6 | 弱点：敵の弱点属性がカードの属性と同じ | × 弱点ダメージ量% | 102% × 1.25 = 127.5%、表示は 128%[^weak] |
| 7 | 脆弱（+50%）など「受けるダメージ量X%増加」の効果 | すべて足してから掛ける | 605% ×（1 + 50% + 20% + 10%）= 1,089%、表示は 1,089%[^taken] |
| 8 | 攻撃側の弱体化、対象のダメージ減少 | × 0.75、×（1 − 減少%） | プレイヤーの分析[^pryd] |

- 同じ剣撃に段階 3 の 30% と最終ダメージの 20% がかかると、132% × 1.3 × 1.2 = 205.9%、表示は 207%。[^taken]潜在力が段階 3 の合計に入るなら、110% ×（1 + 20% + 30%）× 1.2 = 198% になる。
- 古い検証は合計のほうに合う。2025-11、潜在力が 16% のとき、268 のダメージが 15% のセット効果で 303 になった。231 ×（1 + 16% + 15%）= 302.6 で、別に掛けると 308 になる。[^set]
- 基本 278% のカードでは、「+20%」で 298%、「20%増加」で 333.6%。基本が 100% なら両者は同じで、100% 未満では「+20%」のほうが大きい。

## 敵の防御係数

| ステージ（2025年末） | 攻撃した敵 | 定数 × 防御係数 | 定数 0.35 での防御係数 | 定数 0.36 での防御係数 |
| --- | --- | --- | --- | --- |
| [到来した混沌](/ja/enemies/the-foretold-ruin/)、難易度 1 | スチラー、セイントハウンド | 0.180 | 0.513 | 0.499 |
| [青い壺](/ja/enemies/the-blue-pot/)、難易度 6 | ハンチバック、セイントハウンド | 0.134 | 0.383 | 0.372 |

- 同じステージの 2 種類の敵は、係数が同じだった。[^agony]係数はモンスターごとに違うとする分析もある。[^taptap]
- 画面のダメージから求まるのは、定数と防御係数の積だけ。0.35 × 0.383 も 0.36 × 0.372 も 0.134 で、同じダメージになる。
- 1 回の攻撃で、そのステージのその敵の積が求まる：ダメージ ÷（攻撃力 × カード%）。会心と属性ダメージ補正がない攻撃を使う。2 つ目のステージでは 97 ÷（658 × 110%）= 0.134。
- 2026-04-08 のアップデートで全レベル帯のモンスターの能力値が変わった。[^gw]表の 2 つの値はその前のもの。

## 計算例

攻撃力 669 の[ベロニカ](/ja/combatants/veronica/)が、難易度 6 の青い壺で、情熱属性が弱点のハンチバックを速射弾（102%）で攻撃する。定数 × 防御係数は、攻撃力 658 のトレサが 110% のカードで同じステージで出した 97 から求める。

| 段階 | 計算 | 結果 |
| --- | --- | --- |
| カード% | 102% × 1.25 | 127.5% |
| 攻撃力 × カード% | 669 × 127.5% | 852.98 |
| 定数 × 防御係数 | 97 ÷（658 × 110%）| 0.13402 |
| ダメージ | 852.98 × 0.13402 | 114.31、表示は 114[^weak] |
| 情熱属性ダメージ 16% があるときのダメージ | 114.31 × 1.16 | 132.60、表示は 132[^element] |

同じ 0.13402 は、この敵へのほかの攻撃にも合う。

| 攻撃 | 計算 | 表示 |
| --- | --- | --- |
| [トレサ](/ja/combatants/tressa/)の短剣投てき 110%、攻撃力 1,163 | 1,163 × 110% × 0.13402 = 171.45 | 171[^agony2] |
| トレサの短剣投てき 110%、攻撃力 1,044、空虚属性ダメージ 16% | 1,044 × 110% × 0.13402 × 1.16 = 178.53 | 178[^agony2] |
| 苦痛 50%、攻撃力 1,163、持続ダメージ 31.5% | 1,163 × 50% × 0.13402 × 1.315 = 102.48 | 102[^agony2] |
| 苦痛 50%、攻撃力 1,044、持続ダメージ 24.8%、空虚属性ダメージ 16% | 1,044 × 50% × 0.13402 × 1.248 × 1.16 = 101.27 | 101[^agony2] |

最後の攻撃から、持続ダメージと属性ダメージは掛け合わせることがわかる。足すなら 1 + 24.8% + 16% で 98 にしかならない。

## 一部の段階がかからないダメージ

| ダメージ | ルール | 根拠 |
| --- | --- | --- |
| 苦痛 | ダメージ量の増加、士気、弱点、脆弱、会心ダメージ、追加ダメージ% の影響を受けない | プレイヤーの検証[^agony2]。会心ダメージと追加ダメージ% はプレイヤーの分析[^taptap] |
| 追加攻撃 | ベロニカのバリスタは、2025年末の検証では弱点がかからず、2026-02-04 のアップデートからかかる。[^weak]追加攻撃に弱点はかからないとする分析もある[^pryd] | アップデート前はプレイヤーの検証、以後はプレイヤーの報告 |
| 固定ダメージ | 効果に書かれている場合を除き、「カード%」のどの段階でも変わらない | プレイヤーの分析[^pryd] |
""",
    "ko": """## 공식

피해량 = 공격력 × 카드 % × 0.35 또는 0.36 × (1 + 속성 피해 %) × (1 + 추가 피해 % 또는 지속 피해 %) × 적 방어 계수. 치명타일 때는 다시 × 치명피해 %.

‘게임 데이터’는 클라이언트 테이블의 값, ‘플레이어 실측’은 화면의 숫자에서 구한 관계, ‘플레이어 분석’은 실측 없이 공개된 공식이다.

| 항목 | 계산 | 근거 |
| --- | --- | --- |
| 공격력 | (전투원 + 파트너의 공격력) × (1 + [기억의 조각](/ko/systems/memory-fragments/)·세트·잠재력의 공격력 %) + 기억의 조각과 호감도의 고정 공격력. 그 결과 × (1 + 파트너 효과와 장비의 공격력 %) + 장비의 고정 공격력 | 플레이어 분석[^pryd]. 2026-04-08 업데이트부터 파트너의 공격력도 첫 단계에 들어간다[^gw] |
| 방어 기반 피해 | 공격력 대신 공격력 × 0.3 + 방어력 × 2.1 | 플레이어 분석[^pryd][^taptap] |
| 카드 % | 카드의 피해 %에 아래의 증감을 모두 적용한 값 | 플레이어 실측 |
| 상수 | 초기 클라이언트 데이터에서 0.35, 이후 0.36[^taptap] | 게임 데이터(플레이어가 읽은 값) |
| 속성 피해 보너스 | 1 + 카드 속성의 피해 %(열정 속성 피해 % 등) | 플레이어 실측[^element] |
| 추가 피해 보너스 | 1 + 추가 피해 %, 추가 공격에만 적용 | 플레이어 분석[^pryd][^taptap] |
| 지속 피해 보너스 | 1 + 지속 피해 %, 지속 피해에만 적용 | 플레이어 실측[^agony2] |
| 적 방어 계수 | 0과 1 사이의 값으로, 어려운 스테이지일수록 낮다 | 플레이어 실측(상수와의 곱만)[^agony] |
| 치명피해 | 치명타일 때 치명피해 % ÷ 100을 곱한다. 기본 125%는 ×1.25 | 기본값은 게임 데이터, 곱셈은 플레이어 실측[^crit] |

- 모든 전투원의 기본 치명확률은 3%, 치명피해는 125%, 약점 피해량은 125%다(게임 데이터).
- 같은 공격이 일반 313, 치명타 453으로 ×1.45가 되었다.[^crit] 따라서 치명피해 %가 그대로 배율이다. 100%에 더한다면 기본 125%도 ×2.25가 된다.
- 여러 번 공격한 평균에는 1 + 치명확률 × (치명피해 − 100%)를 곱한다. 치명확률 50%, 치명피해 150%면 ×1.25다.
- 잠재력의 공격력 %와 기억의 조각의 공격력 %를 더하지 않고 따로 곱하는 분석도 있다.[^taptap]

## 카드 %

각 단계는 앞 단계의 결과에 적용한다.

| 단계 | 효과 | 계산 | 예시와 카드에 표시되는 % |
| --- | --- | --- | --- |
| 1 | ‘기본 피해량 +X%’와 [잠재력](/ko/systems/roster-potential/)이 특정 카드에 주는 ‘피해량 +X%’ | 카드의 기본 %에 더한다 | 로스바이세의 검격: 100% + 10% = 110% |
| 2 | 잠재력의 카드 강화(피해량, 실드 획득량, 치유량 X% 증가) | 3단계와 따로 곱한다[^pryd][^taptap] | 110% × 1.2 = 132%, 표시는 132%[^taken] |
| 3 | ‘피해량 X% 증가’ | 모두 더한 뒤 곱한다 | 110%에 12%와 10%, 다시 +25%: 159.2%, 표시는 159%[^sum] |
| 4 | [사기](/ko/systems/gear-battle/) 등의 ‘피해량 +X%’와 대상의 ‘받는 피해량 +X%’ | 그대로 더한다. 3단계로 늘어나지 않는다 | (132% + 100%) × 1.25 × 1.5 × 1.2 = 522%, 표시는 522%[^taken] |
| 5 | [로스바이세](/ko/combatants/rossweisse/)의 에고 발현 2단계 20% 등 최종 피해 증가 | 곱한다 | 132%에 사기 3: (132% + 60%) × 1.2 = 230.4%, 표시는 231%[^taken] |
| 6 | 약점: 적의 약점 속성이 카드 속성과 같음 | × 약점 피해량 % | 102% × 1.25 = 127.5%, 표시는 128%[^weak] |
| 7 | 취약(+50%) 등 ‘받는 피해량 X% 증가’ 효과 | 모두 더한 뒤 곱한다 | 605% × (1 + 50% + 20% + 10%) = 1,089%, 표시는 1,089%[^taken] |
| 8 | 공격자의 약화, 대상의 피해 감소 | × 0.75, × (1 − 감소 %) | 플레이어 분석[^pryd] |

- 같은 검격에 3단계의 30%와 최종 피해 20%가 붙으면 132% × 1.3 × 1.2 = 205.9%, 표시는 207%다.[^taken] 잠재력이 3단계의 합에 들어간다면 110% × (1 + 20% + 30%) × 1.2 = 198%가 된다.
- 더 오래된 실측은 합에 맞는다. 2025-11에 잠재력이 16%일 때 268의 피해가 15% 세트 효과로 303이 되었다. 231 × (1 + 16% + 15%) = 302.6이고, 따로 곱하면 308이다.[^set]
- 기본 278%인 카드에서 ‘+20%’는 298%, ‘20% 증가’는 333.6%가 된다. 기본이 100%면 둘이 같고, 100%보다 낮으면 ‘+20%’가 더 크다.

## 적 방어 계수

| 스테이지(2025년 말) | 공격한 적 | 상수 × 방어 계수 | 상수 0.35일 때 방어 계수 | 상수 0.36일 때 방어 계수 |
| --- | --- | --- | --- | --- |
| [도래된 혼돈](/ko/enemies/the-foretold-ruin/), 난이도 1 | 스틸러, 세인트 하운드 | 0.180 | 0.513 | 0.499 |
| [푸른 항아리](/ko/enemies/the-blue-pot/), 난이도 6 | 헌치백, 세인트 하운드 | 0.134 | 0.383 | 0.372 |

- 같은 스테이지의 두 적은 계수가 같았다.[^agony] 계수가 몬스터마다 다르다는 분석도 있다.[^taptap]
- 화면의 피해량으로는 상수와 방어 계수의 곱만 구할 수 있다. 0.35 × 0.383과 0.36 × 0.372는 모두 0.134로, 같은 피해량이 나온다.
- 한 번의 공격으로 그 스테이지에 있는 그 적의 곱을 구할 수 있다: 피해량 ÷ (공격력 × 카드 %). 치명타와 속성 피해 보너스가 없는 공격을 쓴다. 두 번째 스테이지에서는 97 ÷ (658 × 110%) = 0.134다.
- 2026-04-08 업데이트에서 모든 레벨대 몬스터의 능력치가 바뀌었다.[^gw] 표의 두 값은 그 이전의 것이다.

## 계산 예시

공격력 669인 [베로니카](/ko/combatants/veronica/)가 난이도 6의 푸른 항아리에서 열정 속성이 약점인 헌치백을 속사탄(102%)으로 공격한다. 상수 × 방어 계수는 공격력 658인 트리사가 110% 카드로 같은 스테이지에서 낸 97에서 구한다.

| 단계 | 계산 | 결과 |
| --- | --- | --- |
| 카드 % | 102% × 1.25 | 127.5% |
| 공격력 × 카드 % | 669 × 127.5% | 852.98 |
| 상수 × 방어 계수 | 97 ÷ (658 × 110%) | 0.13402 |
| 피해량 | 852.98 × 0.13402 | 114.31, 표시는 114[^weak] |
| 열정 속성 피해 16%가 있을 때의 피해량 | 114.31 × 1.16 | 132.60, 표시는 132[^element] |

같은 0.13402는 이 적에 대한 다른 공격에도 맞는다.

| 공격 | 계산 | 표시 |
| --- | --- | --- |
| [트리사](/ko/combatants/tressa/)의 단검 투척 110%, 공격력 1,163 | 1,163 × 110% × 0.13402 = 171.45 | 171[^agony2] |
| 트리사의 단검 투척 110%, 공격력 1,044, 공허 속성 피해 16% | 1,044 × 110% × 0.13402 × 1.16 = 178.53 | 178[^agony2] |
| 고통 50%, 공격력 1,163, 지속 피해 31.5% | 1,163 × 50% × 0.13402 × 1.315 = 102.48 | 102[^agony2] |
| 고통 50%, 공격력 1,044, 지속 피해 24.8%, 공허 속성 피해 16% | 1,044 × 50% × 0.13402 × 1.248 × 1.16 = 101.27 | 101[^agony2] |

마지막 공격은 지속 피해와 속성 피해가 곱해짐을 보여 준다. 더한다면 1 + 24.8% + 16%로 98에 그친다.

## 일부 단계가 적용되지 않는 피해

| 피해 | 규칙 | 근거 |
| --- | --- | --- |
| 고통 | 피해량 증가, 사기, 약점, 취약, 치명피해, 추가 피해 %의 영향을 받지 않는다 | 플레이어 실측[^agony2]. 치명피해와 추가 피해 %는 플레이어 분석[^taptap] |
| 추가 공격 | 베로니카의 발리스타는 2025년 말 실측에서 약점이 적용되지 않았고, 2026-02-04 업데이트부터 적용된다.[^weak] 추가 공격에 약점이 적용되지 않는다는 분석도 있다[^pryd] | 업데이트 전은 플레이어 실측, 이후는 플레이어 제보 |
| 고정 피해 | 효과에 적혀 있는 경우를 빼고 ‘카드 %’의 어느 단계로도 바뀌지 않는다 | 플레이어 분석[^pryd] |
""",
}


def page(lang):
    check()
    q = lambda s: json.dumps(s, ensure_ascii=False)
    aliases = [a for a in dict.fromkeys(ALIASES + [TITLE[x] for x in ORDER]) if a != TITLE[lang]]
    out = ["---", f"title: {q(TITLE[lang])}", f"description: {q(DESC[lang])}", f"appliesTo: {q(APPLIES[lang].format(b=PINS['build_number']))}",
           f"caveat: {q(CAVEAT[lang])}", f"lastVerified: {VERIFIED}", "aliases:", *[f"  - {q(a)}" for a in aliases], "sources:"]
    for url, title in SOURCES.values():
        out += [f"  - title: {q(title)}", f"    url: {url}"]
    notes = [f"[^{k}]: [{SOURCES[k][1].replace('[', '(').replace(']', ')')}]({SOURCES[k][0]})" for k in FOOT]
    return "\n".join(out + ["---", "", BODY[lang].rstrip("\n"), "", *notes, ""])


def main():
    for lang, folder in FOLDERS.items():
        (DOCS / folder / "systems" / "combat.md").write_text(page(lang), encoding="utf-8")
    print("wrote systems/combat.md x", len(FOLDERS))


if __name__ == "__main__":
    main()
