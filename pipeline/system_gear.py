"""Gear pages of the systems section (`systems/gear` and `systems/gear-*`), in every language.

  python3 -I pipeline/build_systems.py

`PAGES` maps a slug to a callable(lang) that returns the page's Markdown; the site's
build_systems.py writes them under systems/. Everything comes from the pinned build's tables:

  gear-equipment          chaos_collection_relic (Chaos exploration log) -> relic
  gear-sortie-equipment   assault_collection_relic (Sortie log) -> relic(assault)
  gear-cards              archive_card(public), archive_card(monster) -> card(*) (text by gametext)
  gear-fates              fate (Chaos), assault_collection_fate -> fate(assault)
  gear-divine-epiphanies  r_spark (god_type set), fate_god_type_define names
  gear-battle             constant_metagame, cs(*) / skill_eff of the common statuses
  gear-fragment-crafting  piece_craft, piece_valid_setting, item_piece_preset(_list)

Help texts are not shown. Battle values cross-check the tooltip against its constant or status field.
Crafting materials and counts come from piece_craft, with item uses checked against client text. Equipment and Fate effect texts are not shown: AGENTS.md approves card, Epiphany,
potential and set texts only. Divine Epiphany texts are Epiphany texts; one with a placeholder or a raw
trigger token is left out.
"""

import json
import re
import sys
from collections import Counter
from pathlib import Path

import build_pages as B
import build_systems as S
import enemy_names as EN
import tables as T

ROOT, LANGS, PINS = B.ROOT, B.LANGS, B.PINS
RELEASED = json.loads((ROOT / "records" / "released.json").read_text())["combatants"]
SETS = json.loads((ROOT / "records" / "sets.json").read_text())["sets"]


def required_rows(name):
    rows = T.rows(name)
    if not rows:
        raise SystemExit(f"gear: no rows for db/{name} in cached build {PINS['build_number']}")
    return rows


def tx(lang):
    return T.text(LANGS[lang][1] or "en")


def g(key, lang):
    """A game word in the page's language (Simplified Chinese: English, as build_systems.g)."""
    return S.g(key, lang) or T.text("en").get(key)


def strip(s):
    return re.sub(r"<[^>]*>", "", s or "")


def lst(v):
    return [x for x in (v or "").strip("[]").split(",") if x]


def join(items, lang):
    return ("、" if lang in ("zh-TW", "zh-CN", "ja") else ", ").join(i for i in items if i)


def zw(s):
    """The client's text without the zero-width spaces some names and texts carry."""
    return s.replace("\u200b", "").strip() if s else s


def cell(lines):
    return B.md_escape(" / ".join(zw(x) for x in lines)).replace("|", "／") if lines else ""


def link(slug, lang):
    return f"{S.prefix(lang)}/systems/{slug}/"


def table(heads, rows):
    out = ["| " + " | ".join(heads) + " |", "|" + " --- |" * len(heads)]
    return out + ["| " + " | ".join(str(c) for c in r) + " |" for r in rows] + [""]


def aliases_of(key):
    return [L[key][l2] for l2 in LANGS]


L = {
    "applies": S.L["applies"],
    "hub_title": {"en": "Equipment and battle", "zh-TW": "裝備與戰鬥", "zh-CN": "装备与战斗", "ja": "装備と戦闘", "ko": "장비와 전투"},
    "hub_desc": {"en": "Chaos Zero Nightmare's {e} Chaos and {s} Sortie equipment, {c} archive cards, Fates and battle rules.",
                 "zh-TW": "《卡厄思夢境》的 {e} 件卡厄思裝備、{s} 件出擊裝備、{c} 張圖鑑卡牌、命運與戰鬥規則。",
                 "zh-CN": "《卡厄思梦境》的 {e} 件卡厄思装备、{s} 件出击装备、{c} 张图鉴卡牌、命运与战斗规则。",
                 "ja": "『カオスゼロナイトメア』のカオス装備 {e} 種、出撃装備 {s} 種、図鑑カード {c} 枚、運命と戦闘のルール。",
                 "ko": "《카오스 제로 나이트메어》의 카오스 장비 {e}종, 출격 장비 {s}종, 도감 카드 {c}장, 운명과 전투 규칙."},
    "hub_caveat": {"en": "Equipment and Fates are gained inside a Chaos or Sortie; Memory Fragments come from Simulations and crafting.",
                   "zh-TW": "裝備與命運在卡厄思或出擊中取得；記憶碎片則來自模擬戰與製作。",
                   "zh-CN": "装备与命运在卡厄思或出击中取得；记忆碎片则来自模拟战与制作。",
                   "ja": "装備と運命はカオスや出撃の中で手に入り、記憶の欠片はシミュレーションと製作で手に入る。",
                   "ko": "장비와 운명은 카오스나 출격 안에서 얻고, 기억의 조각은 시뮬레이션과 제작으로 얻는다."},
    "page": {"en": "Topic", "zh-TW": "主題", "zh-CN": "主题", "ja": "項目", "ko": "항목"}, "fact": S.L["fact"],
    # Equipment
    "eq_title": {"en": "Chaos equipment", "zh-TW": "卡厄思裝備", "zh-CN": "卡厄思装备", "ja": "カオスの装備", "ko": "카오스 장비"},
    "eq_desc": {"en": "Chaos exploration logs list {n} pieces of equipment across {z} Chaos: {w} weapons, {a} armor, {c} accessories.",
                "zh-TW": "卡厄思探索紀錄在 {z} 個卡厄思列出 {n} 件裝備：武器 {w}、防具 {a}、飾品 {c}。",
                "zh-CN": "卡厄思探索记录在 {z} 个卡厄思列出 {n} 件装备：武器 {w}、防具 {a}、饰品 {c}。",
                "ja": "カオスの探索記録は {z} のカオスで装備 {n} 種を載せる：武器 {w}、防具 {a}、アクセサリー {c}。",
                "ko": "카오스 탐사 기록은 카오스 {z}곳에서 장비 {n}종을 싣는다: 무기 {w}, 방어구 {a}, 장신구 {c}."},
    "eq_caveat": {"en": "{m} pieces appear in the logs of more than one Chaos; the {r} entries count each Chaos once.",
                  "zh-TW": "{m} 件裝備出現在多個卡厄思的紀錄中；{r} 筆紀錄按卡厄思分別計算。",
                  "zh-CN": "{m} 件装备出现在多个卡厄思的记录中；{r} 笔记录按卡厄思分别计算。",
                  "ja": "{m} 種は複数のカオスの記録に載り、記録 {r} 件はカオスごとに数える。",
                  "ko": "{m}종은 여러 카오스의 기록에 실리며, 기록 {r}건은 카오스마다 따로 센다."},
    "se_title": {"en": "Sortie equipment", "zh-TW": "出擊裝備", "zh-CN": "出击装备", "ja": "出撃の装備", "ko": "출격 장비"},
    "se_desc": {"en": "The Sortie log lists {n} pieces of equipment: {w} weapons, {a} armor and {c} accessories.",
                "zh-TW": "出擊紀錄列出 {n} 件裝備：武器 {w}、防具 {a}、飾品 {c}。",
                "zh-CN": "出击记录列出 {n} 件装备：武器 {w}、防具 {a}、饰品 {c}。",
                "ja": "出撃の記録は装備 {n} 種を載せる：武器 {w}、防具 {a}、アクセサリー {c}。",
                "ko": "출격 기록은 장비 {n}종을 싣는다: 무기 {w}, 방어구 {a}, 장신구 {c}."},
    "se_caveat": {"en": "Six equipment names occur in both modes, each with a separate Chaos and Sortie entry.", "zh-TW": "有 6 個裝備名稱同時出現在卡厄思與出擊，兩種模式各有一筆紀錄。", "zh-CN": "有 6 个装备名称同时出现在卡厄思与出击，两种模式各有一条记录。", "ja": "6 種の装備名が両方にあり、カオスと出撃にそれぞれ別の記録がある。", "ko": "장비 이름 6개가 양쪽에 등장하며 카오스와 출격에 각각 별도 기록이 있다."},
    "equipment": {"en": "Equipment", "zh-TW": None, "zh-CN": "装备", "ja": None, "ko": None},
    "type": {"en": "Type", "zh-TW": "類型", "zh-CN": "类型", "ja": "種類", "ko": "종류"},
    "chaos": {"en": "Chaos", "zh-TW": "卡厄思", "zh-CN": "卡厄思", "ja": "カオス", "ko": "카오스"},
    "pieces": {"en": "Pieces", "zh-TW": "件數", "zh-CN": "件数", "ja": "種類数", "ko": "종류 수"},
    "by_chaos": {"en": "Equipment per Chaos", "zh-TW": "各卡厄思的裝備數", "zh-CN": "各卡厄思的装备数", "ja": "カオスごとの装備数", "ko": "카오스별 장비 수"},
    # Cards
    "cd_title": {"en": "Neutral and monster cards", "zh-TW": "中立與怪物卡牌", "zh-CN": "中立与怪物卡牌", "ja": "中立カードとモンスターカード", "ko": "중립 카드와 몬스터 카드"},
    "cd_desc": {"en": "The card archive holds {p} Neutral Cards and {m} Monster Cards across {k} monster groups.", "zh-TW": "卡牌圖鑑收錄 {p} 張中立卡牌，以及 {k} 個怪物分類的 {m} 張怪物卡牌。", "zh-CN": "卡牌图鉴收录 {p} 张中立卡牌，以及 {k} 个怪物分类的 {m} 张怪物卡牌。", "ja": "カード図鑑には中立カード {p} 枚と、{k} 分類のモンスターカード {m} 枚がある。", "ko": "카드 도감에는 중립 카드 {p}장과 {k}개 분류의 몬스터 카드 {m}장이 있다."},
    "cd_caveat": {"en": "The archive files {a} Neutral Cards under all six classes and the other {b} under two each.", "zh-TW": "圖鑑把 {a} 張中立卡牌歸入全部六個職業，其餘 {b} 張各歸入兩個職業。", "zh-CN": "图鉴把 {a} 张中立卡牌归入全部六个职业，其余 {b} 张各归入两个职业。", "ja": "図鑑では中立カード {a} 枚が全 6 クラス、残り {b} 枚がそれぞれ 2 クラスに分類される。", "ko": "도감은 중립 카드 {a}장을 여섯 클래스 모두에, 나머지 {b}장은 각각 두 클래스에 분류한다."},
    "card": {"en": "Card", "zh-TW": "卡牌", "zh-CN": "卡牌", "ja": "カード", "ko": "카드"},
    "class": B.L["class"], "rarity": B.L["rarity"], "cost": B.L["cost"],
    "category": {"en": "Category", "zh-TW": "種類", "zh-CN": "种类", "ja": "種別", "ko": "종류"},
    "effect": S.L["effect"],
    "group": {"en": "Group", "zh-TW": "分類", "zh-CN": "分类", "ja": "分類", "ko": "분류"},
    "all_classes": {"en": "All classes", "zh-TW": "所有職業", "zh-CN": "所有职业", "ja": "全クラス", "ko": "모든 클래스"},
    # Fates
    "ft_title": {"en": "Fates", "zh-TW": "命運", "zh-CN": "命运", "ja": "運命", "ko": "운명"},
    "ft_desc": {"en": "A Fate can be chosen on entering Chaos, and the Sortie log lists {s} Fates.", "zh-TW": "進入卡厄思時可以選擇命運，出擊紀錄收有 {s} 個命運。", "zh-CN": "进入卡厄思时可以选择命运，出击记录收有 {s} 个命运。", "ja": "カオスに入ると運命を選ぶことができ、出撃の記録には運命が {s} 種ある。", "ko": "카오스 입장 시 운명을 선택할 수 있으며, 출격 기록에는 운명 {s}종이 있다."},
    "ft_caveat": {"en": "Chaos Fates also come from encounters, and Seasonal Fates have Galactic Disaster season tags.", "zh-TW": "卡厄思也可透過事件取得命運，賽季命運帶有銀河災難的賽季標籤。", "zh-CN": "卡厄思也可通过事件取得命运，赛季命运带有银河灾难的赛季标签。", "ja": "カオスの運命はイベントでも得られ、シーズンの運命には銀河災害のシーズンタグが付く。", "ko": "카오스에서는 이벤트로도 운명을 얻으며, 시즌 운명에는 은하 재난 시즌 태그가 붙는다."},
    "fate": {"en": "Fate", "zh-TW": "命運", "zh-CN": "命运", "ja": "運命", "ko": "운명"},
    "f_base": {"en": "General Fates", "zh-TW": "一般命運", "zh-CN": "一般命运", "ja": "通常の運命", "ko": "일반 운명"},
    "f_season": {"en": "Seasonal Fates", "zh-TW": "賽季命運", "zh-CN": "赛季命运", "ja": "シーズンの運命", "ko": "시즌 운명"},
    "f_enc": {"en": "Fates from an {0}", "zh-TW": "事件區域的命運", "zh-CN": "事件区域的命运", "ja": "イベントエリアの運命", "ko": "{0}의 운명"},
    "f_god": {"en": "Divine Fates", "zh-TW": "神之命運", "zh-CN": "神之命运", "ja": "神の運命", "ko": "신의 운명"},
    "f_sortie": {"en": "Sortie Fates", "zh-TW": "出擊命運", "zh-CN": "出击命运", "ja": "出撃の運命", "ko": "출격 운명"},
    "season": {"en": "Seasons", "zh-TW": "賽季", "zh-CN": "赛季", "ja": "シーズン", "ko": "시즌"},
    "god": {"en": "Deity", "zh-TW": "神", "zh-CN": "神", "ja": "神", "ko": "신"},
    "covenant": {"en": "Covenant", "zh-TW": "盟約", "zh-CN": "盟约", "ja": "誓約", "ko": "서약"},
    "divine": {"en": "Divine", "zh-TW": "神", "zh-CN": "神", "ja": "神", "ko": "신"},
    # Divine Epiphanies
    "de_title": {"en": "Divine Epiphanies", "zh-TW": "神之靈光一閃", "zh-CN": "神之灵光一闪", "ja": "神のヒラメキ", "ko": "신의 번뜩임"},
    "de_desc": {"en": "Divine Epiphanies are rare, with {c} general records and {s} Sortie records across {g} deities.", "zh-TW": "神之靈光一閃較為罕見，{g} 位神共有 {c} 筆一般紀錄及 {s} 筆出擊紀錄。", "zh-CN": "神之灵光一闪较为罕见，{g} 位神共有 {c} 条一般记录及 {s} 条出击记录。", "ja": "神のヒラメキはまれで、{g} 柱の神に通常データが {c} 件、出撃データが {s} 件ある。", "ko": "신의 번뜩임은 드물며, 신 {g}명의 일반 데이터 {c}건과 출격 데이터 {s}건이 있다."},
    "de_caveat": {"en": "A Divine Epiphany can have additional tags alongside its card category, cost and keyword filters.",
                  "zh-TW": "除了卡牌種類、費用與關鍵字條件，神之靈光一閃還可能帶有其他標籤。",
                  "zh-CN": "除了卡牌类型、费用与关键词条件，神之灵光一闪还可能带有其他标签。",
                  "ja": "神のヒラメキには、カード種別・コスト・キーワードの条件に加えて、別のタグが設定されている場合もある。",
                  "ko": "신의 번뜩임에는 카드 종류, 비용, 키워드 조건 외에 다른 태그도 붙을 수 있다."},
    "by_god": {"en": "Divine Epiphanies with positive selection weight", "zh-TW": "抽選權重大於零的神之靈光一閃",
               "zh-CN": "抽选权重大于零的神之灵光一闪", "ja": "抽選ウェイトが正の神のヒラメキ", "ko": "선택 가중치가 양수인 신의 번뜩임"},
    "target": {"en": "Card types", "zh-TW": "卡牌種類", "zh-CN": "卡牌种类", "ja": "対象カード", "ko": "대상 카드"},
    "requires": {"en": "Required keywords", "zh-TW": "必須具備的關鍵字", "zh-CN": "必需关键词", "ja": "必要なキーワード", "ko": "필수 키워드"},
    "excludes": {"en": "Excluded keywords", "zh-TW": "排除的關鍵字", "zh-CN": "排除的关键词", "ja": "除外キーワード", "ko": "제외 키워드"},
    "any_card": {"en": "All categories", "zh-TW": "所有種類", "zh-CN": "所有类型", "ja": "全種別", "ko": "모든 종류"},
    "chaos_part": {"en": "General", "zh-TW": "一般", "zh-CN": "一般", "ja": "通常", "ko": "일반"},
    "sortie_part": {"en": "In Sortie", "zh-TW": "出擊", "zh-CN": "出击", "ja": "出撃", "ko": "출격"},
    # Battle
    "bt_title": {"en": "Battle rules", "zh-TW": "戰鬥規則", "zh-CN": "战斗规则", "ja": "戦闘のルール", "ko": "전투 규칙"},
    "bt_desc": {"en": "A Mental Breakdown replaces a combatant’s cards with Breakdown Cards and disables their Ego Skill.", "zh-TW": "精神崩潰會將戰鬥員的卡牌替換為崩潰卡牌，並使其無法使用自我意識技能。", "zh-CN": "精神崩溃会将战斗员的卡牌替换为崩溃卡牌，并使其无法使用自我意识技能。", "ja": "精神崩壊で戦闘員のカードが崩壊カードに替わり、エゴスキルが使えなくなる。", "ko": "정신 붕괴가 발생하면 전투원의 카드가 붕괴 카드로 바뀌고 에고 스킬을 쓸 수 없다."},
    "bt_caveat": {"en": "Each consecutive Breakdown needs {s} more Breakdown Card than the one before.",
                  "zh-TW": "每次連續崩潰，所需崩潰卡牌比前一次多 {s} 張。",
                  "zh-CN": "每次连续崩溃，所需崩溃卡牌比前一次多 {s} 张。",
                  "ja": "崩壊が続くたびに、必要な崩壊カードは前回より {s} 枚増える。",
                  "ko": "붕괴가 이어질 때마다 필요한 붕괴 카드가 이전보다 {s}장 늘어난다."},
    "turn": {"en": "Turn and Breakdown", "zh-TW": "回合與崩潰", "zh-CN": "回合与崩溃", "ja": "ターンと崩壊", "ko": "턴과 붕괴"},
    "item": B.L["item"], "value": B.L["value"],
    "draw": {"en": "Base draw at turn start", "zh-TW": "回合開始時的基礎抽牌數", "zh-CN": "回合开始时的基础抽牌数", "ja": "ターン開始時の基本ドロー", "ko": "턴 시작 시 기본 드로우"},
    "bd_need": {"en": "{0} needed for the first Breakdown", "zh-TW": "解除第一次崩潰所需的{0}", "zh-CN": "解除第一次崩溃所需的{0}", "ja": "初回の崩壊からの回復に必要な{0}", "ko": "첫 붕괴에서 회복하는 데 필요한 {0}"},
    "bd_step": {"en": "More {0} for each further Breakdown", "zh-TW": "每次再崩潰增加的{0}", "zh-CN": "每次再崩溃增加的{0}", "ja": "崩壊を繰り返すごとに増える{0}", "ko": "붕괴가 거듭될 때마다 늘어나는 {0}"},
    "statuses": {"en": "Status effects", "zh-TW": "狀態效果", "zh-CN": "状态效果", "ja": "状態効果", "ko": "상태 효과"},
    "status": {"en": "Status", "zh-TW": "狀態", "zh-CN": "状态", "ja": "状態", "ko": "상태"},
    "dmg_add": {"en": "Damage Amount +{v}% per stack", "zh-TW": "每層傷害量 +{v}%", "zh-CN": "每层伤害量 +{v}%", "ja": "1 スタックごとにダメージ量 +{v}%", "ko": "중첩당 피해량 +{v}%"},
    "shield_add": {"en": "Shield gained +{v}% per stack", "zh-TW": "每層護盾獲得量 +{v}%", "zh-CN": "每层护盾获得量 +{v}%", "ja": "1 スタックごとにシールド獲得量 +{v}%", "ko": "중첩당 보호막 획득량 +{v}%"},
    "taken_sub": {"en": "Damage taken −{v}% per stack", "zh-TW": "每層受到傷害 −{v}%", "zh-CN": "每层受到伤害 −{v}%", "ja": "1 スタックごとに被ダメージ −{v}%", "ko": "중첩당 받는 피해 −{v}%"},
    "taken_up": {"en": "Damage taken +{v}%", "zh-TW": "受到傷害 +{v}%", "zh-CN": "受到伤害 +{v}%", "ja": "被ダメージ +{v}%", "ko": "받는 피해 +{v}%"},
    "taken_down": {"en": "Damage taken −{v}%", "zh-TW": "受到傷害 −{v}%", "zh-CN": "受到伤害 −{v}%", "ja": "被ダメージ −{v}%", "ko": "받는 피해 −{v}%"},
    "dmg_down": {"en": "Damage Amount −{v}%", "zh-TW": "傷害量 −{v}%", "zh-CN": "伤害量 −{v}%", "ja": "ダメージ量 −{v}%", "ko": "피해량 −{v}%"},
    "shield_down": {"en": "Shield gained −{v}%", "zh-TW": "護盾獲得量 −{v}%", "zh-CN": "护盾获得量 −{v}%", "ja": "シールド獲得量 −{v}%", "ko": "보호막 획득량 −{v}%"},
    "consume_stack": {"en": " · Lose 1 stack on activation", "zh-TW": "，觸發時減少 1 層", "zh-CN": "，触发时减少 1 层", "ja": "、発動時に 1 スタック減少", "ko": ", 발동 시 1중첩 감소"},
    "agony_half": {"en": " · Halved on activation at turn end", "zh-TW": "，回合結束觸發時層數減半", "zh-CN": "，回合结束触发时层数减半", "ja": "、ターン終了時の発動で半減", "ko": ", 턴 종료에 발동하면 중첩 절반 감소"},
    "max_stacks": {"en": "At most {v} stacks", "zh-TW": "最多 {v} 層", "zh-CN": "最多 {v} 层", "ja": "最大 {v} スタック", "ko": "최대 {v}중첩"},
    # Crafting
    "cr_title": {"en": "Memory Fragment crafting", "zh-TW": "記憶碎片製作", "zh-CN": "记忆碎片制作", "ja": "記憶の欠片の製作", "ko": "기억의 조각 제작"},
    "cr_desc": {"en": "Crafting {n} Memory Fragment sets uses {r} {i} for a random part or {f} for a chosen part.", "zh-TW": "{n} 種記憶碎片套裝的製作材料：隨機部位用 {r} 個{i}，指定部位用 {f} 個。", "zh-CN": "{n} 种记忆碎片套装的制作材料：随机部位用 {r} 个{i}，指定部位用 {f} 个。", "ja": "記憶の欠片 {n} セットの製作は、ランダムな部位なら{i} {r} 個、部位指定なら {f} 個を使う。", "ko": "기억의 조각 {n}세트 제작에는 부위 무작위로 {i} {r}개, 부위 지정으로 {f}개가 든다."},
    "cr_caveat": {"en": "Choosing the main stat is possible only for the {0}, {1} and {2} parts.",
                  "zh-TW": "只有{0}、{1}、{2}部位能指定主選項。",
                  "zh-CN": "只有{0}、{1}、{2}部位能指定主属性。",
                  "ja": "メインオプションを選べるのは{0}・{1}・{2}の部位だけ。",
                  "ko": "주 옵션은 {0}, {1}, {2} 부위에서만 고를 수 있다."},
    "craft": {"en": "Crafting materials", "zh-TW": "製作材料", "zh-CN": "制作材料", "ja": "製作素材", "ko": "제작 재료"},
    "material": {"en": "Material", "zh-TW": "材料", "zh-CN": "材料", "ja": "素材", "ko": "재료"},
    "use": {"en": "Use", "zh-TW": "用途", "zh-CN": "用途", "ja": "用途", "ko": "용도"},
    "count": {"en": "Count", "zh-TW": "數量", "zh-CN": "数量", "ja": "数", "ko": "수량"},
    "basic_currency": {"en": "Basic currency (type unspecified)", "zh-TW": "基礎貨幣（種類未明）",
                       "zh-CN": "基础货币（类型未明）", "ja": "基本通貨（種類の指定なし）", "ko": "기본 화폐(종류 미확인)"},
    "base_cost": {"en": "Additional cost per craft", "zh-TW": "每次製作的額外費用", "zh-CN": "每次制作的额外费用",
                  "ja": "製作1回当たりの追加費用", "ko": "제작 1회당 추가 비용"},
    "random_part": {"en": "Random part", "zh-TW": "隨機部位", "zh-CN": "随机部位", "ja": "部位ランダム", "ko": "부위 무작위"},
    "fixed_part": {"en": "Chosen part", "zh-TW": "指定部位", "zh-CN": "指定部位", "ja": "部位指定", "ko": "부위 지정"},
    "main_pick": {"en": "Chosen main stat ({0})", "zh-TW": "指定主選項（{0}）", "zh-CN": "指定主属性（{0}）", "ja": "メインオプション指定（{0}）", "ko": "주 옵션 지정({0})"},
    "sub_pick1": {"en": "1 chosen substat", "zh-TW": "指定 1 個輔助選項", "zh-CN": "指定 1 个副属性", "ja": "サブオプション 1 個指定", "ko": "보조 옵션 1개 지정"},
    "sub_pick2": {"en": "2 chosen substats", "zh-TW": "指定 2 個輔助選項", "zh-CN": "指定 2 个副属性", "ja": "サブオプション 2 個指定", "ko": "보조 옵션 2개 지정"},
    "craft_sets": {"en": "Sets that can be crafted", "zh-TW": "可製作的套裝", "zh-CN": "可制作的套装", "ja": "製作できるセット", "ko": "제작할 수 있는 세트"},
    "per_char": {"en": "Combatant stat and set presets", "zh-TW": "戰鬥員的選項與套裝預設", "zh-CN": "战斗员的属性与套装预设", "ja": "戦闘員のオプションとセットのプリセット", "ko": "전투원의 옵션 및 세트 프리셋"},
    "combatant": {"en": "Combatant", "zh-TW": "戰鬥員", "zh-CN": "战斗员", "ja": "戦闘員", "ko": "전투원"},
    "sets": {"en": "Set configuration", "zh-TW": "套裝設定", "zh-CN": "套装设置", "ja": "セット設定", "ko": "세트 설정"},
    "preset_sets": {"en": "Sets of its preset fragments", "zh-TW": "預設碎片的套裝", "zh-CN": "预设碎片的套装", "ja": "プリセットの欠片のセット", "ko": "프리셋 조각의 세트"},
}


def lab(k, lang, game_key=None):
    v = L[k].get(lang)
    if v is None and game_key:
        v = g(game_key, lang)
    return v or L[k]["en"]


# ---------------- Equipment ----------------

REL = {}
for table_name in ("relic@relic.db", "relic(disaster)@relic.db", "relic(assault)@relic.db"):
    REL.update(required_rows(table_name))
CHAOS = required_rows("chaos@chaos.db")
CR = required_rows("chaos_collection_relic@chaos_collection_relic.db")
AR = required_rows("assault_collection_relic@assault_collection_relic.db")
ZONES = sorted(CHAOS, key=lambda k: int(CHAOS[k]["sort"]))
TYPES = {"EQUIP_WEAPON": "equip_weapon", "EQUIP_ARMOR": "equip_armor", "EQUIP_ACC": "equip_accessory"}
RAR_KEY = {"RARITY_UNIQUE": "rarity_unique", "RARITY_LEGEND": "rarity_legend", "RARITY_RARE": "rarity_rare",
           "RARITY_UNCOMMON": "rarity_uncommon", "RARITY_COMMON": "rarity_common"}
RAR_ORDER = list(RAR_KEY)

zone_of = {}
for k, r in CR.items():
    z = k.split("_relic_")[0]
    assert z in CHAOS, f"chaos_collection_relic {k}: no Chaos {z}"
    zone_of.setdefault(r["link_relic_id"], []).append(z)
CHAOS_EQ = sorted(zone_of)
SORTIE_EQ = sorted({r["link_relic_id"] for r in AR.values()})
assert all(i in REL for i in CHAOS_EQ + SORTIE_EQ), "a logged piece of equipment is missing from relic"
assert not set(CHAOS_EQ) & set(SORTIE_EQ), "a piece is in both logs: change se_caveat"
assert all(REL[i]["relic_type"] in TYPES and REL[i]["rarity"] in RAR_KEY for i in CHAOS_EQ + SORTIE_EQ)


def eq_name(i, lang):
    return zw(tx(lang).get(REL[i]["name"]) or T.text("en").get(REL[i]["name"]))


def eq_type(i, lang):
    t = g(TYPES[REL[i]["relic_type"]], lang)
    if REL[i]["relic_category"] == "EQUIPMENT_TRANSFORM":
        t += " · " + g("ui_ingame_transform_relic", lang)
    return t


def eq_sort(i):
    r = REL[i]
    return (list(TYPES).index(r["relic_type"]), RAR_ORDER.index(r["rarity"]), T.text("en").get(r["name"]) or i)


def type_counts(ids):
    c = Counter(REL[i]["relic_type"] for i in ids)
    return {"w": c["EQUIP_WEAPON"], "a": c["EQUIP_ARMOR"], "c": c["EQUIP_ACC"]}


def zone_name(z, lang):
    return zw(EN.word(CHAOS[z]["title"], lang))


def equipment_page(lang):
    title = L["eq_title"][lang]
    eqh = lab("equipment", lang, "ui_collect_relic")
    per = Counter(z for zs in zone_of.values() for z in zs)
    body = [f"## {L['by_chaos'][lang]}", ""] + table([L["chaos"][lang], L["pieces"][lang]], [(zone_name(z, lang), per[z]) for z in ZONES if per[z]])
    body += [f"## {eqh}", ""]
    rows = [(eq_name(i, lang), eq_type(i, lang), g(RAR_KEY[REL[i]["rarity"]], lang), join([zone_name(z, lang) for z in sorted(set(zone_of[i]), key=ZONES.index)], lang))
            for i in sorted(CHAOS_EQ, key=eq_sort)]
    for kind in dict.fromkeys(r[1] for r in rows):
        body += [f"### {kind}", ""]
        body += table([eqh, L["rarity"][lang], L["chaos"][lang]], [(r[0], r[2], r[3]) for r in rows if r[1] == kind])
    multi = sum(1 for zs in zone_of.values() if len(set(zs)) > 1)
    desc = L["eq_desc"][lang].format(n=len(CHAOS_EQ), z=len(per), **type_counts(CHAOS_EQ))
    srcs = [S.src("chaos, chaos_collection_relic, relic"), S.text_src(lang)]
    srcs += EN.sources([CHAOS[z]["title"] for z in ZONES if per[z]])
    return S.page(title, desc, L["eq_caveat"][lang].format(m=multi, r=len(CR)), srcs, aliases_of("eq_title"), body, lang).rstrip() + "\n"


def sortie_equipment_page(lang):
    title = L["se_title"][lang]
    eqh = lab("equipment", lang, "ui_collect_relic")
    rows = [(eq_name(i, lang), eq_type(i, lang), g(RAR_KEY[REL[i]["rarity"]], lang)) for i in sorted(SORTIE_EQ, key=eq_sort)]
    body = table([eqh, L["type"][lang], L["rarity"][lang]], rows)
    desc = L["se_desc"][lang].format(n=len(SORTIE_EQ), **type_counts(SORTIE_EQ))
    srcs = [S.src("assault_collection_relic, relic(assault)"), S.text_src(lang)]
    shared = {eq_name(i, lang) for i in CHAOS_EQ} & {eq_name(i, lang) for i in SORTIE_EQ}
    assert len(shared) == 6, (lang, shared)
    al = aliases_of("se_title") + [g("ui_assault_contents_title", l2) for l2 in LANGS]
    return S.page(title, desc, L["se_caveat"][lang], srcs, al, body, lang).rstrip() + "\n"


# ---------------- Card archive: Neutral and Monster Cards ----------------

AP = required_rows("archive_card(public)@archive_card.db")
AM = required_rows("archive_card(monster)@archive_card.db")
CLASSES = required_rows("base_class_define@base_class_define.db")
assert all(r["show_server_type"] == "ALL" for r in list(AP.values()) + list(AM.values()))
assert all(r["link_card_id"] in B.cards for r in list(AP.values()) + list(AM.values()))


def card_cells(cid, lang):
    tl = LANGS[lang][1]
    c = B.cards[cid]
    name = zw(EN.word(f"card@name@{cid}", lang) if lang == "zh-CN" and f"card@name@{cid}" in EN.CN["names"] else B.card_name(cid, tl or "en"))
    assert name, (cid, lang)
    t = tx(lang)
    cat = t.get(B.CATEGORY.get(c["card_category"], "")) or T.text("en").get(B.CATEGORY.get(c["card_category"], ""))
    rar = t.get(c["rarity"].lower()) or T.text("en").get(c["rarity"].lower())
    return name, cat, rar, c["cost"], cell(B.card_text(cid, tl))


def class_group(r, lang):
    subs = [s for s in lst(r["link_archive_card_sub_category_id"]) if s != "public_all"]
    ids = [s.split("_", 1)[1] for s in subs]
    if set(ids) == set(CLASSES):
        return L["all_classes"][lang]
    assert all(i in CLASSES for i in ids), subs
    return join([g(CLASSES[i]["class_name"], lang) for i in ids], lang)


def cards_page(lang):
    title = L["cd_title"][lang]
    heads = [L["card"][lang], L["group"][lang], L["category"][lang], L["rarity"][lang], L["cost"][lang]]
    show_effect = LANGS[lang][1] is not None
    if show_effect:
        heads.append(L["effect"][lang])
    body = []
    for key, rows, grp in (("archive_card@title@public", AP, class_group),
                           ("archive_card@title@monster", AM, lambda r, lg: join([g(f"archive_card@title@{s}", lg) for s in lst(r["link_archive_card_sub_category_id"])], lg))):
        body += [f"## {g(key, lang)}", ""]
        out = []
        for r in sorted(rows.values(), key=lambda r: int(r["order"])):
            n, cat, rar, cost, eff = card_cells(r["link_card_id"], lang)
            row = (n, grp(r, lang), cat, rar, cost)
            out.append(row + (eff,) if show_effect else row)
        body += table(heads, out)
    every = sum(1 for r in AP.values() if class_group(r, "en") == L["all_classes"]["en"])
    desc = L["cd_desc"][lang].format(p=len(AP), m=len(AM), k=len({s for r in AM.values() for s in lst(r["link_archive_card_sub_category_id"])}))
    srcs = [S.src("archive_card(public), archive_card(monster), base_class_define, card, card skill_eff"), S.text_src(lang)]
    # One index for the 28 card pages; records/enemy-names-zh-cn.json holds each page's revision.
    srcs.append({"title": "BWIKI Card:card mon, read 2026-12-19 (CC BY-NC-SA 3.0)", "url": "https://wiki.biligame.com/czn/Special:PrefixIndex/Card:card_mon"})
    al = aliases_of("cd_title") + [g("archive_card@title@public", l2) for l2 in LANGS] + [g("archive_card@title@monster", l2) for l2 in LANGS]
    return S.page(title, desc, L["cd_caveat"][lang].format(a=every, b=len(AP) - every), srcs, al, body, lang).rstrip() + "\n"


# ---------------- Fates ----------------

FATE = required_rows("fate@fate.db")
FATE_A = required_rows("fate(assault)@fate.db")
AF = required_rows("assault_collection_fate@assault_collection_fate.db")
GODS = ["NIHILUM", "DIALLOS", "SECRED", "CIRCEN", "VITOR", "CALIGO"]
# The non-event Chaos records with default use enabled and a nonzero configured weight.
CHAOS_FATES = [k for k, r in FATE.items() if r["default_use"] == "YES" and r["pick_ratio"] != "0" and not k.startswith("f_event")]
SORTIE_FATES = [r["link_fate_id"] for r in sorted(AF.values(), key=lambda r: int(r["id"].rsplit("_", 1)[1]))]
assert all(f in FATE_A for f in SORTIE_FATES)


def fate_name(r, lang):
    return zw(tx(lang).get(r["name"]) or T.text("en").get(r["name"]))


def god_name(god, lang):
    """The deity's name (fate@name@<god>); Caligo has none in the client, so its Epiphanies go by the Epiphany's name."""
    n = g(f"fate@name@{god.lower()}", lang)
    assert n, f"no name for {god}"
    return n


def god_epiphany(god, lang):
    return g(f"fate_god_type_define@name@{god.lower()}", lang)


def fate_rarity(r, lang):
    k = r["rarity"]
    if k in RAR_KEY:
        return g(RAR_KEY[k], lang)
    return {"RARITY_GOD": L["divine"][lang], "RARITY_COVENANT": L["covenant"][lang]}[k]


def seasons_of(r, lang):
    ss = sorted({t[:4] for t in lst(r["link_extra_tag_id"]) if re.fullmatch(r"ds0\d(_.*)?", t)})
    return join([g(f"chaos@title@disaster_s{s[2:]}", lang) for s in ss], lang)


def fates_page(lang):
    title = L["ft_title"][lang]
    fh = L["fate"][lang]
    base = [k for k in CHAOS_FATES if k.startswith("f_b_")]
    season = [k for k in CHAOS_FATES if k.startswith("f_ds")]
    enc = [k for k in CHAOS_FATES if FATE[k]["pool_type"] == "FATE_POOL_ENCOUNTER"]
    god = [k for k in CHAOS_FATES if k.startswith("f_g_")]
    assert sorted(base + season + enc + god) == sorted(CHAOS_FATES), "a Chaos Fate fits no section"
    rk = lambda k: (RAR_ORDER.index(FATE[k]["rarity"]) if FATE[k]["rarity"] in RAR_ORDER else -1, k)
    body = [f"## {L['f_base'][lang]}", ""] + table([fh, L["rarity"][lang]], [(fate_name(FATE[k], lang), fate_rarity(FATE[k], lang)) for k in sorted(base, key=rk)])
    body += [f"## {L['f_season'][lang]}", ""] + table([fh, L["rarity"][lang], L["season"][lang]],
                                                       [(fate_name(FATE[k], lang), fate_rarity(FATE[k], lang), seasons_of(FATE[k], lang)) for k in sorted(season)])
    body += [f"## {L['f_enc'][lang].format(g('tt_pg@title@032', lang))}", ""] + table([fh, L["rarity"][lang], L["god"][lang]],
                                                    [(fate_name(FATE[k], lang), fate_rarity(FATE[k], lang), god_name(FATE[k]["god_type"], lang) if FATE[k]["god_type"] in GODS else "") for k in sorted(enc)])
    body += [f"## {L['f_god'][lang]}", ""] + table([fh, L["god"][lang]], [(fate_name(FATE[k], lang), god_name(FATE[k]["god_type"], lang)) for k in sorted(god)])
    body += [f"## {L['f_sortie'][lang]}", ""] + table([fh, L["rarity"][lang], L["god"][lang]],
                                                       [(fate_name(FATE_A[k], lang), fate_rarity(FATE_A[k], lang), god_name(FATE_A[k]["god_type"], lang) if FATE_A[k]["god_type"] in GODS else "") for k in SORTIE_FATES])
    desc = L["ft_desc"][lang].format(c=len(CHAOS_FATES), s=len(SORTIE_FATES))
    srcs = [S.src("fate, fate(assault), assault_collection_fate"), S.text_src(lang)]
    return S.page(title, desc, L["ft_caveat"][lang], srcs, aliases_of("ft_title"), body, lang).rstrip() + "\n"


# ---------------- Divine Epiphanies ----------------

RS = required_rows("r_spark@r_spark.db")
assert all(r["god_type"] in (*GODS, "none", "NONE") for r in RS.values()), "a deity outside GODS"
DIVINE = {god: [r for r in RS.values() if r["god_type"] == god and int(r["r_spark_ratio"]) > 0] for god in GODS}
assert all(T.text("en").get(f"fate_god_type_define@name@{god.lower()}") for god in GODS)


def is_sortie(r):
    return "ca01" in lst(r["link_extra_tag_id"])


def divine_effects(r):
    """Return the effect in every global edition only if all four client texts are usable."""
    editions = {lang: B.clean(tx(lang).get(r["description"])) for lang, (_, tl) in LANGS.items() if tl}
    token = re.compile(r"(?<![A-Z])[A-Z]{2,}_[A-Z_]+(?![A-Z])")
    if any(not lines or any(token.search(line) for line in lines) for lines in editions.values()):
        return None
    if not all(B.same_values(lines, editions["en"]) for lines in editions.values()):
        return None
    return editions


def targets(r, lang):
    cats = lst(r["target_card_category"])
    return join([g(B.CATEGORY[c], lang) for c in cats], lang) if cats else L["any_card"][lang]


def target_cost(r):
    minimum = int(r["target_card_cost_min"])
    maximum = int(r["target_card_cost_max"])
    if minimum == maximum and maximum != 99:
        return str(minimum)
    if minimum == -1 and maximum != 99:
        return f"≤{maximum}"
    if minimum not in (-1, 99) and maximum == 99:
        return f"≥{minimum}"
    if minimum >= 0 and maximum < 99:
        return f"{minimum}–{maximum}"
    return ""


def target_keywords(r, field, lang):
    return join([g(f"tooltip@title@{t.lower()}", lang) for t in lst(r[field])], lang)


def div_order(r):
    m = re.search(r"_(\d+)(?:_(\d+))?$", r["id"])
    return (int(m.group(1)), int(m.group(2) or 0)) if m else (0, 0)


def divine_page(lang):
    title = L["de_title"][lang]
    count = lambda god, pick: sum(1 for r in DIVINE[god] if pick(r))
    body = [f"## {L['by_god'][lang]}", ""] + table([L["de_title"][lang], L["chaos_part"][lang], L["sortie_part"][lang]],
                                                    [(god_epiphany(god, lang), count(god, lambda r: not is_sortie(r)), count(god, is_sortie)) for god in GODS])
    columns = [L["target"][lang], L["cost"][lang], L["requires"][lang], L["excludes"][lang]]
    show_effect = LANGS[lang][1] is not None
    if show_effect:
        columns.append(L["effect"][lang])
    for god in GODS:
        body += [f"## {god_epiphany(god, lang)}", ""]
        for part, pick in (("chaos_part", lambda r: not is_sortie(r)), ("sortie_part", is_sortie)):
            rows = sorted((r for r in DIVINE[god] if pick(r)), key=div_order)
            out = []
            for r in rows:
                effects = divine_effects(r)
                if not effects:
                    continue
                row = (targets(r, lang), target_cost(r),
                       target_keywords(r, "target_card_include_talent", lang),
                       target_keywords(r, "target_card_exclude_talent", lang))
                out.append(row + (cell(effects[lang]),) if show_effect else row)
            if out:
                body += [f"### {L[part][lang]}", ""] + table(columns, out)
    nc = sum(1 for v in DIVINE.values() for r in v if not is_sortie(r))
    ns = sum(1 for v in DIVINE.values() for r in v if is_sortie(r))
    desc = L["de_desc"][lang].format(g=len(GODS), c=nc, s=ns)
    srcs = [S.src("r_spark"), S.text_src(lang)]
    al = aliases_of("de_title") + [g("tt_pg@title@044", l2) for l2 in LANGS]
    return S.page(title, desc, L["de_caveat"][lang], srcs, al, body, lang).rstrip() + "\n"


# ---------------- Battle rules ----------------

CM = required_rows("constant_metagame@constant_meta.db")
CS = required_rows("cs(card1)@cs.db")
SE = required_rows("cs(card1)@skill_eff.db")
# (status id, label, how the tooltip states the number, the skill effect's math sign)
STATUSES = [("cs00_0001", "dmg_add", "#ev_0#", "MATHSIGN_ADD"), ("cs00_0008", "shield_add", "#ev_0#", "MATHSIGN_ADD"),
            ("cs00_0012", "taken_sub", "-#ev_0#", "MATHSIGN_ADD"), ("cs00_0002", "taken_up", "#ev_0#", "MATHSIGN_ADD_HUND_MULTIPLY_PCT"),
            ("cs00_0003", "dmg_down", "{cal}100-#ev_0#{/}", "MATHSIGN_MULTIPLY_PCT"), ("cs00_0007", "shield_down", "{cal}100-#ev_0#{/}", "MATHSIGN_MULTIPLY_PCT"),
            ("cs00_0062", "taken_down", "{cal}100-#ev_0#{/}", "MATHSIGN_MULTIPLY_PCT")]
STACK_CAPS = ["cs00_0004"]  # statuses whose tooltip states their most stacks
ACTIVATION_COST = {"cs00_0002", "cs00_0003", "cs00_0007", "cs00_0062"}


def battle_numbers():
    """Numbers stated by the client's text, each checked against the table that holds it."""
    en = T.text("en")
    f = lambda pat, s: re.search(pat, strip(s)).group(1)
    h = {"draw": f(r"automatically Draw (\d+)", en["tooltip@desc@t_turn_draw"]),
         "bd": f(r"you must use (\d+) Breakdown Cards", en["tt_pg@desc@019"]),
         "bd_step": f(r"need to be used by (\d+)", en["tt_pg@desc@019"])}
    checks = [(h["draw"], CM["battle_base_draw_count"]["value"]), (h["bd"], CM["collapse_gauge_card_use_amount"]["value"]),
              (h["bd_step"], CM["collapse_card_step_need_count"]["value"])]
    st = []
    for cid, key, form, sign in STATUSES:
        e = SE[lst(CS[cid]["link_skill_eff_id"])[0]]
        desc = en[f"tooltip@desc@t_{cid}"]
        if form not in desc or e["eff_value_math_sign"] != sign:
            raise SystemExit(f"gear: tooltip or math sign of {cid} changed")
        v = float(e["eff_value"])
        v = 100 - v if form.startswith("{cal}") else abs(v)
        suffix = ""
        if cid in ACTIVATION_COST:
            assert re.search(r"decrease .+ by <cc>1</>", desc, re.I), cid
            assert CS[cid]["overlay_rule"] == "OVERLAY_ADD_TERM_VALUE", cid
            suffix = "consume_stack"
        st.append((cid, key, S.num(v), suffix))
    for cid in STACK_CAPS:
        checks.append((f(r"max (\d+) stacks", en[f"tooltip@desc@t_{cid}"]), CS[cid]["overlay_value_max"]))
        desc = en[f"tooltip@desc@t_{cid}"]
        assert "At the end of the turn" in desc and "stacks by half" in desc, cid
        assert CS[cid]["term_type_1"] == "TERM_EFF_HALF", cid
        st.append((cid, "max_stacks", CS[cid]["overlay_value_max"], "agony_half"))
    bad = [(a, b) for a, b in checks if S.num(a) != S.num(b)]
    if bad:
        raise SystemExit(f"gear: battle help and constant tables differ: {bad}")
    return h, st


def status_name(cid, lang):
    return g(f"tooltip@title@t_{cid}", lang)


def battle_page(lang):
    h, st = battle_numbers()
    title = L["bt_title"][lang]
    bdc = g("tt_pg@title@019", lang)
    body = [f"## {L['turn'][lang]}", ""] + table([L["item"][lang], L["value"][lang]], [
        (L["draw"][lang], h["draw"]), (L["bd_need"][lang].format(bdc), h["bd"]), (L["bd_step"][lang].format(bdc), h["bd_step"])])
    body += [f"## {L['statuses'][lang]}", ""] + table([L["status"][lang], L["effect"][lang]],
                                                       [(status_name(cid, lang), L[key][lang].format(v=v) + (L[suffix][lang] if suffix else "")) for cid, key, v, suffix in st])
    desc = L["bt_desc"][lang]
    srcs = [S.src("constant_metagame, cs, skill_eff"), S.text_src(lang)]
    al = aliases_of("bt_title") + [g("tt_pg@title@018", l2) for l2 in LANGS]
    return S.page(title, desc, L["bt_caveat"][lang].format(s=h["bd_step"]), srcs, al, body, lang).rstrip() + "\n"


# ---------------- Memory Fragment crafting ----------------

PC = required_rows("piece_craft@piece_craft.db")
PV = required_rows("piece_valid_setting@piece_valid_setting.db")
IPL = required_rows("item_piece_preset@item_piece_preset_list.db")
PIECE_ITEMS = required_rows("item_piece@item_piece.db")
IPP = required_rows("item_piece_preset@item_piece_preset.db")
STAT = {}
for r in S.PO.values():
    STAT.setdefault(r["link_stat_list_id"], r["stat_name"])
COST_FIELDS = ["basic_currency_count", "piece_craft_link_item_id", "piece_craft_random_count", "piece_craft_fix_count", "main_option_select_link_item_id",
               "main_option_select_count", "random_option_select_link_item_id", "random_option_select_1_count", "random_option_select_2_count"]


def craft_numbers():
    craft_sets = sorted(r["link_piece_set_option_id"] for r in PC.values())
    if craft_sets != sorted(SETS):
        raise SystemExit(f"gear: piece_craft sets differ from records/sets.json: {sorted(set(craft_sets) ^ set(SETS))}")
    costs = {tuple(r[k] for k in COST_FIELDS) for r in PC.values()}
    if len(costs) != 1:
        raise SystemExit("gear: crafting costs differ between sets: write a table per set")
    c = dict(zip(COST_FIELDS, next(iter(costs))))
    en = T.text("en")
    # The client's text names what each material does; the build stops if it no longer does.
    assert "Multidimensional Alignment Material" in en["tutorial_script@tsp_1_0037_4"] and en[f"item@name@{c['main_option_select_link_item_id']}"] == "Multidimensional Alignment Material"
    assert "Ideal, Desire, and Imagination" in en["tutorial_script@tsp_1_0037_4"]
    assert "Substats" in en[f"item@desc@{c['random_option_select_link_item_id']}"] and "Memory Fragments" in en[f"item@desc@{c['piece_craft_link_item_id']}"]
    return c


def stat_names(ids, lang):
    return " / ".join(g(STAT[s], lang) for s in ids)


def set_short(sid, lang):
    return S.set_name(sid, lang) or T.text("en").get(S.PS[sid]["name"])


def crafting_page(lang):
    c = craft_numbers()
    title = L["cr_title"][lang]
    item = lambda i: g(f"item@name@{i}", lang)
    parts = [g(f"ui_piece_category_{n}", lang) for n in (4, 5, 6)]
    rows = [(L["basic_currency"][lang], L["base_cost"][lang], c["basic_currency_count"]),
            (item(c["piece_craft_link_item_id"]), L["random_part"][lang], c["piece_craft_random_count"]),
            (item(c["piece_craft_link_item_id"]), L["fixed_part"][lang], c["piece_craft_fix_count"]),
            (item(c["main_option_select_link_item_id"]), L["main_pick"][lang].format(join(parts, lang)), c["main_option_select_count"]),
            (item(c["random_option_select_link_item_id"]), L["sub_pick1"][lang], c["random_option_select_1_count"]),
            (item(c["random_option_select_link_item_id"]), L["sub_pick2"][lang], c["random_option_select_2_count"])]
    body = [f"## {L['craft'][lang]}", ""] + table([L["material"][lang], L["use"][lang], L["count"][lang]], rows)
    sets_url = link("memory-fragment-sets", lang)
    body += [f"## {L['craft_sets'][lang]}", "", join([set_short(s, lang) for s in S.PUBLIC], lang), "", f"- [{B.page_title(S.DOCS / LANGS[lang][0] / 'systems/memory-fragment-sets.md')}]({sets_url})", ""]
    heads = [L["combatant"][lang]] + parts + [S.label("sub", lang, "ui_piece_filter_option_sub"), L["sets"][lang], L["preset_sets"][lang]]
    out = []
    for cid in sorted((k.rsplit("_", 1)[1] for k in PV), key=lambda i: B.names_of(i)["en"] or i):
        if cid not in RELEASED:
            continue  # fail closed: only released combatants
        r = PV[f"piece_valid_setting_{cid}"]
        name = B.names_of(cid)[lang] or B.names_of(cid)["en"]
        who = f"[{name}]({S.prefix(lang)}/combatants/{RELEASED[cid]['slug']}/)"
        sets = [s for n in (1, 2, 3) for s in lst(r[f"piece_preset_{n}_link_piece_set_option_id"])]
        presets = IPL[f"piece_preset_{cid}"]
        prefix_keys = [presets[f"{tier}_link_item_piece_preset_key"] for tier in ("common", "uncommon", "rare", "legend")]
        preset_parts = [IPP[f"{key}_{part}"] for key in prefix_keys for part in range(1, 7)]
        pre = Counter(PIECE_ITEMS[r["link_item_id"]]["link_piece_set_option_id"] for r in preset_parts)
        assert all(s in SETS for s in sets) and all(s in S.PS for s in pre), cid
        out.append((who, stat_names(lst(r["valid_option_piece_4_link_stat_list_id"]), lang), stat_names(lst(r["valid_option_piece_5_link_stat_list_id"]), lang),
                    stat_names(lst(r["valid_option_piece_6_link_stat_list_id"]), lang), stat_names(lst(r["valid_option_list_link_stat_list_id"]), lang),
                    join([set_short(s, lang) for s in sets], lang), join([set_short(s, lang) for s, _ in pre.most_common()], lang)))
    body += [f"## {L['per_char'][lang]}", ""] + table(heads, out)
    desc = L["cr_desc"][lang].format(n=len(PC), r=c["piece_craft_random_count"], f=c["piece_craft_fix_count"], i=item(c["piece_craft_link_item_id"]))
    srcs = [S.src("piece_craft, piece_valid_setting, item_piece_preset, item_piece_preset_list, item_piece, piece_option, piece_set_option"), S.text_src(lang)]
    if S.BW_PIECES:
        srcs.append({"title": "卡厄思梦境 BWIKI：记忆碎片（CC BY-NC-SA 3.0）", "url": S.BW_PIECE_URL})
    return S.page(title, desc, L["cr_caveat"][lang].format(*parts), srcs, aliases_of("cr_title"), body, lang).rstrip() + "\n"


# ---------------- Hub ----------------

SUBPAGES = ["gear-equipment", "gear-sortie-equipment", "gear-cards", "gear-fates", "gear-divine-epiphanies", "gear-battle", "gear-fragment-crafting"]


def hub_page(lang):
    h, _ = battle_numbers()
    c = craft_numbers()
    nc = sum(1 for v in DIVINE.values() for r in v if not is_sortie(r))
    facts = {
        "gear-equipment": (L["eq_title"][lang], {"en": "{n} pieces in {z} Chaos", "zh-TW": "{z} 個卡厄思共 {n} 件", "zh-CN": "{z} 个卡厄思共 {n} 件", "ja": "{z} のカオスで {n} 種", "ko": "카오스 {z}곳, {n}종"}[lang].format(n=len(CHAOS_EQ), z=len({z for zs in zone_of.values() for z in zs}))),
        "gear-sortie-equipment": (L["se_title"][lang], {"en": "{n} pieces", "zh-TW": "{n} 件", "zh-CN": "{n} 件", "ja": "{n} 種", "ko": "{n}종"}[lang].format(n=len(SORTIE_EQ))),
        "gear-cards": (L["cd_title"][lang], {"en": "{p} neutral, {m} monster", "zh-TW": "中立 {p} 張、怪物 {m} 張", "zh-CN": "中立 {p} 张、怪物 {m} 张", "ja": "中立 {p} 枚、モンスター {m} 枚", "ko": "중립 {p}장, 몬스터 {m}장"}[lang].format(p=len(AP), m=len(AM))),
        "gear-fates": (L["ft_title"][lang], {"en": "{c} default-weight entries, {s} in the Sortie log", "zh-TW": "卡厄思 {c} 個、出擊 {s} 個", "zh-CN": "卡厄思 {c} 个、出击 {s} 个", "ja": "カオス {c} 種、出撃 {s} 種", "ko": "카오스 {c}종, 출격 {s}종"}[lang].format(c=len(CHAOS_FATES), s=len(SORTIE_FATES))),
        "gear-divine-epiphanies": (L["de_title"][lang], {"en": "{g} deities, {c} general records", "zh-TW": "{g} 位神，卡厄思 {c} 種", "zh-CN": "{g} 位神，卡厄思 {c} 种", "ja": "神 {g} 柱、カオス {c} 種", "ko": "신 {g}명, 카오스 {c}종"}[lang].format(g=len(GODS), c=nc)),
        "gear-battle": (L["bt_title"][lang], {"en": "draw {d} per turn", "zh-TW": "每回合抽 {d} 張", "zh-CN": "每回合抽 {d} 张", "ja": "毎ターン {d} 枚ドロー", "ko": "턴마다 {d}장 드로우"}[lang].format(d=h["draw"])),
        "gear-fragment-crafting": (L["cr_title"][lang], {"en": "{n} sets, {r} or {f} materials", "zh-TW": "{n} 種套裝，材料 {r} 或 {f} 個", "zh-CN": "{n} 种套装，材料 {r} 或 {f} 个", "ja": "{n} セット、素材 {r} か {f} 個", "ko": "{n}세트, 재료 {r} 또는 {f}개"}[lang].format(n=len(PC), r=c["piece_craft_random_count"], f=c["piece_craft_fix_count"])),
    }
    body = table([L["page"][lang], L["fact"][lang]], [(f"[{facts[k][0]}]({link(k, lang)})", facts[k][1]) for k in SUBPAGES])
    desc = L["hub_desc"][lang].format(e=len(CHAOS_EQ), s=len(SORTIE_EQ), c=len(AP) + len(AM))
    srcs = [S.src("chaos_collection_relic, assault_collection_relic, relic, archive_card, fate, fate(assault), assault_collection_fate, r_spark, constant_metagame, piece_craft"), S.text_src(lang)]
    return S.page(L["hub_title"][lang], desc, L["hub_caveat"][lang], srcs, aliases_of("hub_title"), body, lang).rstrip() + "\n"


PAGES = {"gear": hub_page, "gear-equipment": equipment_page, "gear-sortie-equipment": sortie_equipment_page, "gear-cards": cards_page,
         "gear-fates": fates_page, "gear-divine-epiphanies": divine_page, "gear-battle": battle_page, "gear-fragment-crafting": crafting_page}

INDEX_TITLE = L["hub_title"]
INDEX_FACT = {
    lang: fact.format(chaos=len(CHAOS_EQ), sortie=len(SORTIE_EQ))
    for lang, fact in {
        "en": "{chaos} Chaos items, {sortie} Sortie items",
        "zh-TW": "卡厄思裝備 {chaos} 件、出擊裝備 {sortie} 件",
        "zh-CN": "卡厄思装备 {chaos} 件、出击装备 {sortie} 件",
        "ja": "カオス装備{chaos}種、出撃装備{sortie}種",
        "ko": "카오스 장비 {chaos}종, 출격 장비 {sortie}종",
    }.items()
}
INDEX_TABLES = "chaos_collection_relic, assault_collection_relic"
