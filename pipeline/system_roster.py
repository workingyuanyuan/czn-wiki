"""The roster topic of the systems section (`systems/roster` and `systems/roster-*`): how combatants and
partners grow, and the roster indexed by class, faction, attribute and birthday, in every language.

  PYTHONPATH=pipeline python3 -c "import system_roster; print(system_roster.PAGES['roster']('en'))"

`PAGES` maps a slug to a function of the page language that returns the whole page (frontmatter and
body); `INDEX_TITLE`, `INDEX_FACT` and `INDEX_TABLES` give the systems index its row. Every number comes
from the tables of the pinned build (`pipeline/cdn.py get`); a field whose meaning the tables do not
state is not used. Game texts are the client's own, in the client's language; Simplified Chinese pages
show none (the global client has none, BWIKI has none of these texts) and keep names in English where
BWIKI has no mainland name. Per-combatant details (potential values, Ego Manifestation stages, Mental
Breakdown names) are on the combatant pages that `build_pages.py` writes; these pages link them.

Read as table facts, not stated by the client: a combatant_level row is the gain on reaching that level
(level 1 adds 0); a char_exp row is the EXP from that level to the next; char_ascend gives the highest
level of each Promotion. Costs are in the tables' "basic currency" (`require_basic_currency_count`); the
tables do not name the item.
"""

import re
from collections import defaultdict

import build_pages as B
import build_systems as S
import growth as GROWTH
import tables as T

LANGS = B.LANGS
LANG_KEYS = list(LANGS)

CEXP = T.rows("char_growth@char_exp.db")
CASC = T.rows("char_growth@char_ascend.db")
CLEVEL = T.rows("char_base@combatant_level.db")
CASCEND = T.rows("char_base@combatant_ascend.db")
PLEVEL = T.rows("partner_base@partner_level.db")
PASCEND = T.rows("partner_base@partner_ascend.db")
PREQ = T.rows("potential_node_require@potential_node_require.db")
LBMAT = T.rows("char_limit_break_material@char_limit_break_material.db")
FACTION = T.rows("faction@faction.db")
EGO = T.rows("ego_type@ego_type.db")


def t5(en, zh_tw, zh_cn, ja, ko):
    return {"en": en, "zh-TW": zh_tw, "zh-CN": zh_cn, "ja": ja, "ko": ko}


L = {
    # landing page
    "title": t5("Combatant growth", "戰鬥員培養", "战斗员培养", "戦闘員の育成", "전투원 육성"),
    "desc": t5("Chaos Zero Nightmare combatants grow by level, {p} Promotions, {n} potential nodes, {s} Ego Manifestation stages.",
               "《卡厄思夢境》戰鬥員以等級（上限 {max}）、{p} 次升階、{n} 個潛力節點與 {s} 階段顯現自我意識培養。",
               "《卡厄思梦境》战斗员以等级（上限 {max}）、{p} 次升阶、{n} 个潜力节点与 {s} 阶段显现自我意识培养。",
               "『カオスゼロナイトメア』の戦闘員はレベル（上限 {max}）、昇格 {p} 回、潜在力 {n} ノード、エゴ発現 {s} 段階で育つ。",
               "《카오스 제로 나이트메어》 전투원은 레벨(최대 {max}), 진급 {p}회, 잠재력 {n}노드, 에고 발현 {s}단계로 성장한다."),
    "caveat": t5("Ego Manifestation raises the level cap of certain potential nodes.",
        "顯現自我意識可提高部分潛力節點的等級上限。",
        "显现自我意识可提高部分潜力节点的等级上限。",
        "エゴ発現で一部の潜在力ノードのレベル上限が上がる。",
        "에고 발현으로 일부 잠재력 노드의 최대 레벨이 오른다."),
    "page": t5("Topic",
        "主題",
        "主题",
        "項目",
        "항목"),
    "fact": t5("Key values", "主要數值", "主要数值", "主な数値", "주요 수치"),
    # shared labels
    "combatant": t5("Combatant", "戰鬥員", "战斗员", "戦闘員", "전투원"),
    "partner": t5("Partner", "夥伴", "伙伴", "パートナー", "파트너"),
    "combatants": t5("Combatants", "戰鬥員", "战斗员", "戦闘員", "전투원"),
    "partners": t5("Partners", "夥伴", "伙伴", "パートナー", "파트너"),
    "level": t5("Level", "等級", "等级", "レベル", "레벨"),
    "max_level": t5("Highest level", "等級上限", "等级上限", "最大レベル", "최대 레벨"),
    "world": t5("World level", "世界等級", "世界等级", "ワールドレベル", "월드 레벨"),
    "currency": t5("Basic currency", "基本貨幣", "基本货币", "基本通貨", "기본 재화"),
    "tier": t5("Tier {n} material", "第 {n} 級材料", "第 {n} 级材料", "素材 {n} 段階", "{n}단계 재료"),
    "class": B.L["class"],
    "rarity": B.L["rarity"],
    "attribute": B.L["attribute"],
    "faction": B.L["faction"],
    "stage": t5("Stage", "階段", "阶段", "段階", "단계"),
    "node": t5("Node", "節點", "节点", "ノード", "노드"),
    "kind": t5("Kind", "類型", "类型", "種類", "종류"),
    "promo": t5("Promotion", "升階", "升阶", "昇格", "진급"),
    "material": t5("Material {n}", "材料 {n}", "材料 {n}", "素材 {n}", "재료 {n}"),
    "total": t5("Total", "合計", "合计", "合計", "합계"),
    "effect": t5("Effect", "效果", "效果", "効果", "효과"),
    "name": t5("Name", "名稱", "名称", "名前", "이름"),
    "stat_gain": t5("{s} gain", "{s}成長", "{s}成长", "{s}の上昇", "{s} 상승"),
    "levels_gain": t5("Levels 2–{m}", "等級 2–{m}", "等级 2–{m}", "レベル 2–{m}", "레벨 2–{m}"),
    "promos_gain": t5("Promotions 1–{p}", "升階 1–{p}", "升阶 1–{p}", "昇格 1–{p}", "진급 1–{p}"),
    # levels
    "lv_title": t5("Levels and Promotions", "等級與升階", "等级与升阶", "レベルと昇格", "레벨과 진급"),
    "lv_desc": t5("Combatants reach level {max} through {p} Promotions, each raising the level cap by 10 and adding stats.",
                  "戰鬥員經 {p} 次升階達到等級 {max}，每次升階等級上限提高 10，並提升攻擊力、防禦力與 HP。",
                  "战斗员经 {p} 次升阶达到等级 {max}，每次升阶等级上限提高 10，并提升攻击力、防御力与生命值。",
                  "戦闘員は昇格 {p} 回でレベル {max} に達し、昇格ごとにレベル上限が 10 上がり攻撃力・防御力・HP が増える。",
                  "전투원은 진급 {p}회로 레벨 {max}에 도달하며, 진급마다 레벨 상한이 10 오르고 공격력·방어력·체력이 오른다."),
    "lv_caveat": t5("Stat gains are added to a combatant's base stats; potentials, Memory Fragments and partners add more.",
                    "能力值成長加在戰鬥員的基礎數值上；潛力、記憶碎片與夥伴另有加成。",
                    "能力值成长加在战斗员的基础数值上；潜力、记忆碎片与伙伴另有加成。",
                    "ステータスの上昇は戦闘員の基礎ステータスに加わり、潜在力・記憶の欠片・パートナーがさらに加える。",
                    "능력치 상승은 전투원의 기본 능력치에 더해지며, 잠재력·기억의 조각·파트너가 추가로 더한다."),
    "promos": t5("Promotions", "升階", "升阶", "昇格", "진급"),
    "manuals": t5("Promotion materials by class", "各職業的升階材料", "各职业的升阶材料", "クラスごとの昇格素材", "클래스별 진급 재료"),
    "exp": t5("EXP to the next level", "升到下一級的經驗值", "升到下一级的经验值", "次のレベルまでの経験値", "다음 레벨까지의 경험치"),
    "exp_total": t5("EXP from level 1 to {m}", "等級 1 至 {m} 的經驗值", "等级 1 至 {m} 的经验值", "レベル 1 から {m} までの経験値", "레벨 1부터 {m}까지의 경험치"),
    "by_combatant": t5("Stat gains by combatant", "各戰鬥員的能力值成長", "各战斗员的能力值成长", "戦闘員ごとのステータス上昇", "전투원별 능력치 상승"),
    # potential
    "pt_title": t5("Potential", "潛力", "潜力", "潜在力", "잠재력"),
    "pt_desc": t5("A combatant's potential tree has {n} nodes, levelled with currency and growth materials after Promotions.",
                  "每名戰鬥員的潛力有 {n} 個節點；升級需要基本貨幣與成長材料，並需達到升階。",
                  "每名战斗员的潜力有 {n} 个节点；升级需要基本货币与成长材料，并需达到升阶。",
                  "戦闘員の潜在力は {n} ノードで、レベルアップに基本通貨と育成素材、昇格が必要。",
                  "전투원의 잠재력은 {n}개 노드이며, 레벨업에 기본 재화와 성장 재료, 진급이 필요하다."),
    "pt_caveat": t5("Levels above a node's highest level come only from Ego Manifestation and cost nothing.",
                    "超過節點等級上限的等級只來自顯現自我意識，不需材料。",
                    "超过节点等级上限的等级只来自显现自我意识，不需材料。",
                    "ノードの最大レベルを超える分はエゴ発現でのみ上がり、素材は要らない。",
                    "노드 최대 레벨을 넘는 레벨은 에고 발현으로만 오르며 재료가 들지 않는다."),
    "costs": t5("Cost per level", "各等級的費用", "各等级的费用", "レベルごとのコスト", "레벨별 비용"),
    "slots": t5("Materials by attribute", "各屬性的材料", "各属性的材料", "属性ごとの素材", "속성별 재료"),
    "all": t5("All attributes", "所有屬性", "所有属性", "全属性", "모든 속성"),
    "node_names": t5("Nodes by combatant", "各戰鬥員的節點", "各战斗员的节点", "戦闘員ごとのノード", "전투원별 노드"),
    # Ego Manifestation
    "em_title": t5("Ego Manifestation", "顯現自我意識", "显现自我意识", "エゴ発現", "에고 발현"),
    "em_desc": t5("Ego Manifestation has {s} stages for combatants and {ps} for partners, each using one material.",
                  "顯現自我意識的階段：戰鬥員 {s} 個、夥伴 {ps} 個；每個階段使用該角色的 1 個材料。",
                  "显现自我意识的阶段：战斗员 {s} 个、伙伴 {ps} 个；每个阶段使用该角色的 1 个材料。",
                  "エゴ発現は戦闘員 {s} 段階、パートナー {ps} 段階で、各段階にそのキャラの素材を 1 つ使う。",
                  "에고 발현은 전투원 {s}단계, 파트너 {ps}단계이며, 단계마다 그 캐릭터의 재료 1개를 쓴다."),
    "em_caveat": t5("Each combatant's stages have their own effects; the stage names are shared.",
                    "每名戰鬥員各階段的效果不同；階段名稱共用。",
                    "每名战斗员各阶段的效果不同；阶段名称共用。",
                    "段階の効果は戦闘員ごとに異なり、段階名は共通。",
                    "단계 효과는 전투원마다 다르며, 단계 이름은 공통이다."),
    "per_stage": t5("Stages and materials by rarity", "各稀有度的階段與材料", "各稀有度的阶段与材料", "レアリティ別の段階と素材", "희귀도별 단계와 재료"),
    "stages": t5("Stages", "階段數", "阶段数", "段階数", "단계 수"),
    "codes": t5("materials in total", "材料合計", "材料合计", "素材合計", "재료 합계"),
    "kinds_by": t5("Stage kinds by combatant", "各戰鬥員的階段類型", "各战斗员的阶段类型", "戦闘員ごとの段階の種類", "전투원별 단계 종류"),
    "who": t5("Characters", "角色", "角色", "キャラクター", "캐릭터"),
    # Team Talents
    "tt_title": t5("Team Talents", "隊伍特性", "队伍特性", "パーティーの特性", "파티 특성"),
    "tt_desc": t5("Some encounter options require a Team Talent; {n} combatants have one of {k} Talents, worth +2 or +3.",
             "部分選項需要隊伍特性；{n} 名戰鬥員各有 {k} 種特性之一，數值 +2 或 +3。",
             "部分选项需要队伍特性；{n} 名战斗员各有 {k} 种特性之一，数值 +2 或 +3。",
             "一部の選択肢はパーティーの特性を必要とする。戦闘員 {n} 人が {k} 種のいずれかを +2 か +3 で持つ。",
             "일부 선택지는 파티 특성을 요구하며, 전투원 {n}명이 {k}종 중 하나를 +2 또는 +3으로 가진다."),
    "tt_caveat": t5("Only combatants carry a Team Talent; partners have none.",
             "只有戰鬥員帶有隊伍特性，夥伴沒有。",
             "只有战斗员带有队伍特性，伙伴没有。",
             "パーティーの特性を持つのは戦闘員だけで、パートナーは持たない。",
             "파티 특성은 전투원만 가지며 파트너에게는 없다."),
    "talent": t5("Talent", "特性", "特性", "特性", "특성"),
    "none": t5("No Talent", "無特性", "无特性", "特性なし", "특성 없음"),
    # Mental Breakdown
    "mb_title": t5("Mental Breakdown", "崩潰", "崩溃", "崩壊", "붕괴"),
    "mb_desc": t5("Each combatant has a Mental Breakdown effect under one of {k} names.",
             "每名戰鬥員都有一個崩潰效果，名稱為 {k} 種之一。",
             "每名战斗员都有一个崩溃效果，名称为 {k} 种之一。",
             "戦闘員はそれぞれ崩壊効果を持ち、名前は {k} 種のどれか。",
             "전투원마다 붕괴 효과가 있으며 이름은 {k}종 중 하나다."),
    "mb_caveat": t5("Combatants with the same Mental Breakdown name can have different effect texts.",
                    "同名的崩潰效果在不同戰鬥員身上文字可能不同。",
                    "同名的崩溃效果在不同战斗员身上文字可能不同。",
                    "同じ名前の崩壊でも戦闘員によって効果文が異なることがある。",
                    "같은 이름의 붕괴라도 전투원마다 효과 문구가 다를 수 있다."),
    # classes, factions, attributes
    "cl_title": t5("Classes", "職業", "职业", "クラス", "클래스"),
    "cl_desc": t5("Chaos Zero Nightmare has {k} classes; a partner's support class decides its additional effect.",
                  "《卡厄思夢境》有 {k} 種職業；夥伴的支援職業決定其追加效果。",
                  "《卡厄思梦境》有 {k} 种职业；伙伴的支援职业决定其追加效果。",
                  "『カオスゼロナイトメア』のクラスは {k} 種で、パートナーのサポートクラスが追加効果を決める。",
                  "《카오스 제로 나이트메어》의 클래스는 {k}종이며, 파트너의 지원 클래스가 추가 효과를 정한다."),
    "cl_caveat": t5("A partner’s additional effect requires a combatant of the matching class.",
        "夥伴的追加效果只對職業相符的戰鬥員生效。",
        "伙伴的追加效果只对职业相符的战斗员生效。",
        "パートナーの追加効果はクラスが一致する戦闘員にのみ有効。",
        "파트너의 추가 효과는 클래스가 일치하는 전투원에게만 적용된다."),
    "fa_title": t5("Factions", "所屬勢力", "所属势力", "所属勢力", "소속 세력"),
    "fa_desc": t5("Chaos Zero Nightmare's combatants and partners belong to {k} factions.",
                  "《卡厄思夢境》的戰鬥員與夥伴分屬 {k} 個勢力。",
                  "《卡厄思梦境》的战斗员与伙伴分属 {k} 个势力。",
                  "『カオスゼロナイトメア』の戦闘員とパートナーは {k} の勢力に属する。",
                  "《카오스 제로 나이트메어》의 전투원과 파트너는 {k}개 세력에 속한다."),
    "fa_caveat": t5("Members of the same faction can belong to different units.",
        "同一勢力的成員可分屬不同單位。",
        "同一势力的成员可分属不同单位。",
        "同じ勢力のメンバーでも所属部隊が異なることがある。",
        "같은 세력이라도 소속 부대는 다를 수 있다."),
    "at_title": t5("Attributes", "屬性", "属性", "属性", "속성"),
    "at_desc": t5("Each Chaos Zero Nightmare combatant has one of {k} attributes.",
                  "《卡厄思夢境》的戰鬥員各有 {k} 種屬性之一。",
                  "《卡厄思梦境》的战斗员各有 {k} 种属性之一。",
                  "『カオスゼロナイトメア』の戦闘員は {k} 種の属性のどれか 1 つを持つ。",
                  "《카오스 제로 나이트메어》의 전투원은 {k}종 속성 중 하나를 가진다."),
    "at_caveat": t5("Partners have no attribute.", "夥伴沒有屬性。", "伙伴没有属性。", "パートナーには属性がない。", "파트너에게는 속성이 없다."),
    # partners
    "pa_title": t5("Partner growth", "夥伴培養", "伙伴培养", "パートナーの育成", "파트너 육성"),
    "pa_desc": t5("Partners add stats to their combatant and grow by level, {p} Promotions and Exploration Passives.",
                  "夥伴為負責戰鬥員增加攻擊力、防禦力或 HP，以等級、{p} 次升階與探索被動培養。",
                  "伙伴为负责战斗员增加攻击力、防御力或生命值，以等级、{p} 次升阶与探索被动培养。",
                  "パートナーは担当戦闘員に攻撃力・防御力・HP を加え、レベル、昇格 {p} 回、探査パッシブで育つ。",
                  "파트너는 담당 전투원에게 공격력·방어력·체력을 더하며, 레벨, 진급 {p}회, 탐사 패시브로 성장한다."),
    "pa_caveat": t5("A partner's Exploration Passive levels rise with its Ego Manifestation stages, not with its level.",
                    "夥伴的探索被動等級隨顯現自我意識階段提高，而非隨等級提高。",
                    "伙伴的探索被动等级随显现自我意识阶段提高，而非随等级提高。",
                    "パートナーの探査パッシブのレベルは、レベルではなくエゴ発現の段階で上がる。",
                    "파트너의 탐사 패시브 레벨은 레벨이 아니라 에고 발현 단계에 따라 오른다."),
    "base_add": t5("At level 1", "等級 1", "等级 1", "レベル 1", "레벨 1"),
    "explore": t5("Exploration Passives", "探索被動", "探索被动", "探査パッシブ", "탐사 패시브"),
    "by_partner": t5("Stats by partner", "各夥伴的能力值", "各伙伴的能力值", "パートナーごとのステータス", "파트너별 능력치"),
    "used_by": t5("Partners", "夥伴", "伙伴", "パートナー", "파트너"),
    # birthdays
    "bd_title": t5("Birthdays", "生日", "生日", "誕生日", "생일"),
    "bd_desc": t5("Birthdays of Chaos Zero Nightmare's {n} combatants and {m} partners.",
                  "《卡厄思夢境》{n} 名戰鬥員與 {m} 名夥伴的生日。",
                  "《卡厄思梦境》{n} 名战斗员与 {m} 名伙伴的生日。",
                  "『カオスゼロナイトメア』の戦闘員 {n} 人とパートナー {m} 人の誕生日。",
                  "《카오스 제로 나이트메어》 전투원 {n}명과 파트너 {m}명의 생일."),
    "bd_caveat": t5("Birthdays are those of the character profiles in the global client.",
                    "生日取自國際服客戶端的角色資料。",
                    "生日取自国际服客户端的角色资料。",
                    "誕生日はグローバル版クライアントのプロフィールのもの。",
                    "생일은 글로벌 클라이언트 프로필의 값이다."),
    "birthday": t5("Birthday", "生日", "生日", "誕生日", "생일"),
    "race": t5("Race", "種族", "种族", "種族", "종족"),
}


def lab(key, lang, **kw):
    return L[key][lang].format(**kw) if kw else L[key][lang]


def tl_of(lang):
    return LANGS[lang][1]


def prefix(lang):
    return S.prefix(lang)


def num(x):
    return S.num(x)


def comb_link(cid, lang):
    names = B.names_of(cid)
    return f"[{names[lang] or names['en']}]({prefix(lang)}/combatants/{B.RELEASED[cid]['slug']}/)"


def part_link(pid, lang):
    names = B.pnames(pid)
    return f"[{names[lang] or names['en']}]({prefix(lang)}/partners/{B.PARTNERS[pid]['slug']}/)"


def gw(key, lang):
    """A game word: the client's text in the page's language, English on Simplified Chinese pages."""
    return T.text(tl_of(lang) or "en").get(key)


def table(heads, rows):
    return ["| " + " | ".join(heads) + " |", "|" + " --- |" * len(heads)] + ["| " + " | ".join(str(c) for c in r) + " |" for r in rows]


def page(slug, lang, title_key, desc, caveat, tables, body, aliases=()):
    srcs = [S.src(tables), S.text_src(lang)]
    titles = [L[title_key][l2] for l2 in LANG_KEYS] + list(aliases)
    return S.page(L[title_key][lang], desc, caveat, srcs, titles, body, lang).rstrip() + "\n"


def released():
    return sorted(B.RELEASED, key=lambda c: (B.names_of(c)["en"] or ""))


def partners():
    return sorted(B.PARTNERS, key=lambda p: (B.pnames(p)["en"] or ""))


# ---- Levels and Promotions ----

def promotions():
    return sorted((r for r in CASCEND.values() if r["group"] == "dev_ascend"), key=lambda r: int(r["ascend"]))


def max_level():
    return max(int(r["max_level"]) for r in CASC.values())


def promo_count():
    return max(int(r["ascend"]) for r in CASC.values())


def level_gains(group, rows, top):
    """Sums of the stat values of a level group's rows for levels 2 to `top`, by stat."""
    out = defaultdict(float)
    for r in rows.values():
        if r["group"] == group and 2 <= int(r["level"]) <= top:
            for n in (1, 2, 3):
                out[r[f"stat{n}_link_stat_list_id"]] += float(r[f"stat{n}_value"])
    return out


def ascend_gains(group, rows):
    out = defaultdict(float)
    for r in rows.values():
        if r["group"] == group and int(r["ascend"]) >= 1:
            for n in (1, 2, 3):
                out[r[f"stat{n}_link_stat_list_id"]] += float(r[f"stat{n}_value"])
    return out


def stat_name(sid, lang):
    return gw(re.sub(r"_INC_(ADD|RATE)_(OUT|IN)$", "", sid).lower(), lang)


def levels_page(lang):
    top, pc = max_level(), promo_count()
    body = []
    stats = ("S_ATK", "S_DEF", "S_HP")
    heads = [lab("combatant", lang)] + [f"{stat_name(s, lang)} ({lab('levels_gain', lang, m=top)})" for s in stats] + \
            [f"{stat_name(s, lang)} ({lab('promos_gain', lang, p=pc)})" for s in stats]
    rows = []
    asc = ascend_gains("dev_ascend", CASCEND)
    for cid in released():
        lg = level_gains(B.combatants[cid]["link_combatant_level_group"], CLEVEL, top)
        assert B.combatants[cid]["link_combatant_ascend_group"] == "dev_ascend"
        rows.append([comb_link(cid, lang)] + ["+" + num(lg[s]) for s in stats] + ["+" + num(asc[s]) for s in stats])
    body += table(heads, rows) + ["", f"- [{GROWTH.TITLE[lang]}]({S.prefix(lang)}/systems/growth/)", ""]
    desc = lab("lv_desc", lang, max=top, p=pc)
    return page("roster-levels", lang, "lv_title", desc, lab("lv_caveat", lang),
                "char_ascend, combatant_ascend, combatant_level, char_combatant", body,
                [gw("ui_character_ascend_title", l2) for l2 in LANG_KEYS if LANGS[l2][1]])


# ---- Potential ----

def node_layout():
    """The node positions every released combatant's tree has, with their level counts; all trees share them."""
    shapes = set()
    for cid in B.RELEASED:
        shapes.add(tuple((k, len(v), v[0]["max_level"]) for k, v in B.potential_nodes(cid).items()))
    assert len(shapes) == 1, "potential trees differ in shape: the potential page needs a table per combatant"
    return next(iter(shapes))


def potential_page(lang):
    layout = node_layout()
    gm = B.GMAT
    body = [f"## {lab('costs', lang)}", ""]
    heads = [lab("node", lang), lab("level", lang), lab("promo", lang), lab("currency", lang)] + [lab("material", lang, n=n) for n in range(1, 7)]
    rows, totals = [], defaultdict(int)
    for num_, cnt, mx in layout:
        # every combatant's node levels use the same requirement rows and Promotions
        reqs = {(r["node_level"], r["link_potential_node_require_id"], r["unlock_combatant_ascend"]) for cid in B.RELEASED for r in B.potential_nodes(cid)[num_] if int(r["node_level"]) <= int(mx)}
        by_level = defaultdict(set)
        for lv, rq, asc in reqs:
            by_level[lv].add((rq, asc))
        for lv in sorted(by_level, key=int):
            assert len(by_level[lv]) == 1, f"node {num_} level {lv} differs between combatants"
            rq, asc = next(iter(by_level[lv]))
            q = PREQ[rq]
            mats = [q.get(f"require_potential_material_{n}_count", "-1") for n in range(1, 7)]
            mats = ["" if m in ("-1", "0") else m for m in mats]
            totals["cur"] += int(q["require_basic_currency_count"])
            for n, m in enumerate(mats, 1):
                totals[n] += int(m or 0)
            rows.append([num_.replace("_", "-"), lv, asc, num(q["require_basic_currency_count"])] + mats)
    rows.append([f"**{lab('total', lang)}**", "", "", num(totals["cur"])] + [str(totals[n]) if totals[n] else "" for n in range(1, 7)])
    body += table(heads, rows) + ["", f"## {lab('slots', lang)}", ""]
    by_attr = {}
    for cid in released():
        g = gm[B.base[cid]["link_char_growth_material_id"]]
        attr = B.combatants[cid]["link_ego_type_id"]
        names = tuple(gw(f"item@name@{g[f'potential_material_{n}_link_item_id']}", lang) for n in range(1, 7))
        by_attr.setdefault(attr, set()).add(names)
    assert all(len(v) == 1 for v in by_attr.values()), "potential materials differ within an attribute"
    fixed = {n: {next(iter(v))[n - 1] for v in by_attr.values()} for n in range(1, 7)}
    rows = []
    for attr in sorted(by_attr):
        names = next(iter(by_attr[attr]))
        aname = gw(EGO[attr]["title"], lang) if tl_of(lang) else (B.CN_WORDS["ego"].get(attr) or gw(EGO[attr]["title"], lang))
        rows.append([aname] + [names[n - 1] if len(fixed[n]) > 1 else "" for n in range(1, 7)])
    rows.append([lab("all", lang)] + [next(iter(fixed[n])) if len(fixed[n]) == 1 else "" for n in range(1, 7)])
    body += table([lab("attribute", lang)] + [lab("material", lang, n=n) for n in range(1, 7)], rows)
    # node names per combatant
    body += ["", f"## {lab('node_names', lang)}", ""]
    heads = [lab("combatant", lang)] + [n.replace("_", "-") for n, _, _ in layout]
    rows = []
    for cid in released():
        ns = B.potential_nodes(cid)
        rows.append([comb_link(cid, lang)] + [gw(B.PTYPE[ns[n][0]["link_potential_node_type_define_id"]]["sub_title"], lang) or "" for n, _, _ in layout])
    body += table(heads, rows) + [""]
    desc = lab("pt_desc", lang, n=len(layout))
    return page("roster-potential", lang, "pt_title", desc, lab("pt_caveat", lang),
                "potential_node, potential_node_require, potential_node_type_define, char_growth_material", body)


# ---- Ego Manifestation ----

def stages(group_prefix):
    """{group: [(stage, amount)]}: materials for each step of char_limit_break_material."""
    out = defaultdict(list)
    for r in LBMAT.values():
        if r["group"].startswith(group_prefix) and r["next_level_require_amount"] != "-1":
            out[r["group"]].append((int(r["break_level"]) + 1, int(r["next_level_require_amount"])))
    return out


def em_page(lang):
    cst, pst = stages("c_"), stages("s_")
    n_c = {max(s for s, _ in v) for v in cst.values()}
    n_p = {max(s for s, _ in v) for v in pst.values()}
    assert len(n_c) == 1 and len(n_p) == 1, "stage counts differ by rarity"
    assert {a for v in list(cst.values()) + list(pst.values()) for _, a in v} == {1}, "a stage needs more than one material"
    lb_name = lambda key: gw(key, lang) or ""
    body = [f"## {lab('stage', lang)}", ""]
    titles = {}
    for cid in B.RELEASED:
        for r in B.limit_breaks(cid):
            titles.setdefault(r["break_level"], set()).add(r["title"])
    assert all(len(v) == 1 for v in titles.values()), "stage names differ between combatants"
    rows = [[s, lb_name(next(iter(titles[s])))] for s in sorted(titles, key=int)]
    body += table([lab("stage", lang), lab("name", lang)], rows)
    body += ["", f"## {lab('per_stage', lang)}", ""]
    rarity = lambda g: {"r": 3, "sr": 4, "ssr": 5}[g.rsplit("_", 1)[1]]
    rows = []
    for g, v in sorted(cst.items(), key=lambda x: -rarity(x[0])):
        if any(B.base[c]["link_char_limit_break_material_group"] == g for c in B.RELEASED):
            rows.append([lab("combatants", lang), B.L["star"][lang].format(n=rarity(g)), len(v), sum(a for _, a in v)])
    for g, v in sorted(pst.items(), key=lambda x: -rarity(x[0])):
        if any(B.pbase[p]["link_char_limit_break_material_group"] == g for p in B.PARTNERS):
            rows.append([lab("partners", lang), B.L["star"][lang].format(n=rarity(g)), len(v), sum(a for _, a in v)])
    body += table([lab("who", lang), lab("rarity", lang), lab("stages", lang), lab("codes", lang)], rows)
    body += ["", f"## {lab('kinds_by', lang)}", ""]
    smax = next(iter(n_c))
    rows = []
    for cid in released():
        kinds = {int(r["break_level"]): lb_name(r["sub_title"]) for r in B.limit_breaks(cid)}
        rows.append([comb_link(cid, lang)] + [kinds.get(s, "") for s in range(1, smax + 1)])
    body += table([lab("combatant", lang)] + [str(s) for s in range(1, smax + 1)], rows) + [""]
    desc = lab("em_desc", lang, s=smax, ps=next(iter(n_p)))
    return page("roster-ego-manifestation", lang, "em_title", desc, lab("em_caveat", lang),
                "combatant_limit_break, char_limit_break_material, char_base", body,
                ["limit break", "突破", "凸", "돌파"])


# ---- Team Talents ----

def tt_page(lang):
    by = defaultdict(list)
    for cid in released():
        c = B.combatants[cid]
        d = c.get("link_dice_technique_id")
        if d in B.DICE and c.get("dice_technique_value") not in (None, "-1"):
            by[d].append((cid, c["dice_technique_value"]))
        else:
            by[None].append((cid, None))
    rows = []
    for d in sorted((k for k in by if k), key=lambda k: gw(B.DICE[k]["name"], "en")):
        rows.append([gw(B.DICE[d]["name"], lang), len(by[d]), ", ".join(f"{comb_link(c, lang)} +{v}" for c, v in by[d])])
    if by[None]:
        rows.append([lab("none", lang), len(by[None]), ", ".join(comb_link(c, lang) for c, _ in by[None])])
    body = table([lab("talent", lang), lab("total", lang), lab("combatants", lang)], rows) + [""]
    n = sum(len(v) for k, v in by.items() if k)
    vals = {v for k, lst in by.items() if k for _, v in lst}
    assert vals <= {"2", "3"}, f"Team Talent values {vals}: change tt_desc"
    desc = lab("tt_desc", lang, n=n, k=len([k for k in by if k]))
    return page("roster-team-talents", lang, "tt_title", desc, lab("tt_caveat", lang), "char_combatant, dice_technique", body,
                ["dice", "骰子", "ダイス", "주사위"])


# ---- Mental Breakdown ----

def mb_page(lang):
    tl = tl_of(lang)
    rows, kinds = [], set()
    for cid in released():
        r = B.COLL.get(B.combatants[cid].get("link_collapse_passive_id"))
        if not r:
            continue
        kinds.add(r["link_collapse_type_id"])
        rows.append([comb_link(cid, lang), gw(r["name"], lang) or ""])
    heads = [lab("combatant", lang), lab("name", lang)]
    body = table(heads, rows) + [""]
    desc = lab("mb_desc", lang, k=len(kinds))
    return page("roster-mental-breakdown", lang, "mb_title", desc, lab("mb_caveat", lang), "collapse_passive, char_combatant", body)


# ---- Classes, factions, attributes ----

def class_word(cl, lang):
    tl = tl_of(lang)
    if tl:
        return gw(B.classes[cl]["class_name"], lang)
    return B.CN_WORDS["class"].get(cl) or gw(B.classes[cl]["class_name"], lang)


def classes_page(lang):
    rows = []
    order = list(B.classes)
    for cl in order:
        cs = [c for c in released() if B.combatants[c]["link_base_class_define_id"] == cl]
        ps = [p for p in partners() if B.pchar[p]["passive_condition_link_base_class_define_id"] == cl]
        rows.append([class_word(cl, lang), ", ".join(comb_link(c, lang) for c in cs), ", ".join(part_link(p, lang) for p in ps)])
    body = table([lab("class", lang), lab("combatants", lang), lab("partners", lang)], rows) + [""]
    return page("roster-classes", lang, "cl_title", lab("cl_desc", lang, k=len(order)), lab("cl_caveat", lang),
                "base_class_define, char_combatant, char_partner", body)


def faction_word(fid, lang, kind="faction"):
    tl = tl_of(lang)
    if tl:
        return T.text(tl).get(fid)
    return B.CN_WORDS[kind].get(fid) or T.text("en").get(fid)


def factions_page(lang):
    members = defaultdict(lambda: ([], []))
    for c in released():
        members[B.base[c]["link_faction_id"]][0].append(c)
    for p in partners():
        members[B.pbase[p]["link_faction_id"]][1].append(p)

    def who(link, row):
        sub = row.get("link_sub_faction_id", "")
        s = faction_word(sub, lang, "sub_faction") if sub and not sub.endswith("_sub_none") else None
        return link + (f" ({s})" if s else "")
    rows = []
    for fid in sorted(members, key=lambda f: int((FACTION.get(f) or {}).get("sort", 999))):
        cs, ps = members[fid]
        rows.append([faction_word(fid, lang) or fid, ", ".join(who(comb_link(c, lang), B.base[c]) for c in cs),
                     ", ".join(who(part_link(p, lang), B.pbase[p]) for p in ps)])
    body = table([lab("faction", lang), lab("combatants", lang), lab("partners", lang)], rows) + [""]
    return page("roster-factions", lang, "fa_title", lab("fa_desc", lang, k=len(members)), lab("fa_caveat", lang),
                "char_base, faction, sub_faction", body)


def attributes_page(lang):
    by = defaultdict(list)
    for c in released():
        by[B.combatants[c]["link_ego_type_id"]].append(c)
    rows = []
    for e in sorted(by, key=lambda e: gw(EGO[e]["title"], "en") or e):
        w = gw(EGO[e]["title"], lang) if tl_of(lang) else (B.CN_WORDS["ego"].get(e) or gw(EGO[e]["title"], lang))
        rows.append([w, len(by[e]), ", ".join(comb_link(c, lang) for c in by[e])])
    body = table([lab("attribute", lang), lab("total", lang), lab("combatants", lang)], rows) + [""]
    return page("roster-attributes", lang, "at_title", lab("at_desc", lang, k=len(by)), lab("at_caveat", lang),
                "char_combatant, ego_type", body)


# ---- Partners ----

def partners_page(lang):
    tl = tl_of(lang)
    top = max(int(r["level"]) for r in PLEVEL.values())
    pc = max(int(r["ascend"]) for r in PASCEND.values())
    stats = ("S_ATK_INC_ADD_OUT", "S_DEF_INC_ADD_OUT", "S_HP_INC_ADD_OUT")
    defaults = {"S_ATK_INC_ADD_OUT": "default_atk_add", "S_DEF_INC_ADD_OUT": "default_def_add", "S_HP_INC_ADD_OUT": "default_hp_add"}
    body = [f"## {lab('by_partner', lang)}", ""]
    heads = [lab("partner", lang)]
    for part in ("base_add", "levels_gain", "promos_gain"):
        heads += [f"{stat_name(s, lang)} ({lab(part, lang, m=top, p=pc)})" for s in stats]
    rows = []
    for p in partners():
        c = B.pchar[p]
        lg = level_gains(c["link_partner_level_group"], PLEVEL, top)
        ag = ascend_gains(c["link_partner_ascend_group"], PASCEND)
        rows.append([part_link(p, lang)] + [B.stat_value(s, c[defaults[s]]) for s in stats] +
                    ["+" + num(lg[s]) for s in stats] + ["+" + num(ag[s]) for s in stats])
    body += table(heads, rows)
    body += ["", f"## {lab('explore', lang)}", ""]
    users = defaultdict(list)
    for p in partners():
        for r in B.ego_passives(p):
            users[(r["link_partner_ego_passive_eff_key"], r["level"])].append(p)
    rows = []
    for key, level in sorted(users):
        for e in sorted((e for e in B.EGOE.values() if e["id"] == f"{key}_{int(level):02d}"), key=lambda e: int(e["level"])):
            rows.append([gw(e["name"], lang) or "", e["level"], B.cell_text(B.text_lines(e["description"], tl)),
                         ", ".join(part_link(p, lang) for p in dict.fromkeys(users[key, level]))])
    heads = [lab("name", lang), lab("level", lang), lab("effect", lang), lab("used_by", lang)]
    if tl is None:
        heads, rows = [heads[0], heads[1], heads[3]], [[r[0], r[1], r[3]] for r in rows]
    body += table(heads, rows) + [""]
    desc = lab("pa_desc", lang, p=pc)
    return page("roster-partners", lang, "pa_title", desc, lab("pa_caveat", lang),
                "char_partner, partner_level, partner_ascend, partner_ego_passive, partner_ego_passive_eff", body)


# ---- Birthdays ----

def birthday_rows(lang):
    tl = tl_of(lang)
    rows = []
    for kind, ids, info_of, link in (("combatant", released(), lambda c: B.CINFO.get(B.combatants[c].get("link_combatant_info_id")), comb_link),
                                     ("partner", partners(), lambda p: B.SINFO.get(B.pchar[p].get("link_supporter_info_id")), part_link)):
        for i in ids:
            info = info_of(i)
            if not info:
                continue
            m = info.get("birth_month", "").removeprefix("ui_label_month_")
            d = re.match(r"ui_label_day_(\d+)", info.get("birth_day", ""))
            if m not in B.MONTHS or not d:
                continue
            race = T.text(tl).get(info.get("race_type", "").lower()) if tl else None
            rows.append(((B.MONTHS.index(m), int(d.group(1))), [B.birthday(info, lang), link(i, lang), lab(kind, lang)] + ([race or ""] if tl else [])))
    return sorted(rows, key=lambda x: x[0])


def birthdays_page(lang):
    tl = tl_of(lang)
    rows = birthday_rows(lang)
    heads = [lab("birthday", lang), lab("name", lang), lab("kind", lang)] + ([lab("race", lang)] if tl else [])
    body = table(heads, [r for _, r in rows]) + [""]
    nc = sum(1 for _, r in rows if r[2] == lab("combatant", lang))
    desc = lab("bd_desc", lang, n=nc, m=len(rows) - nc)
    return page("roster-birthdays", lang, "bd_title", desc, lab("bd_caveat", lang), "combatant_info, supporter_info", body)


# ---- Landing page ----

SUBPAGES = {
    "roster-levels": ("lv_title", levels_page),
    "roster-potential": ("pt_title", potential_page),
    "roster-ego-manifestation": ("em_title", em_page),
    "roster-team-talents": ("tt_title", tt_page),
    "roster-mental-breakdown": ("mb_title", mb_page),
    "roster-classes": ("cl_title", classes_page),
    "roster-factions": ("fa_title", factions_page),
    "roster-attributes": ("at_title", attributes_page),
    "roster-partners": ("pa_title", partners_page),
    "roster-birthdays": ("bd_title", birthdays_page),
}

FACTS = {
    "roster-levels": t5("Level {max}, {p} Promotions", "等級上限 {max}，升階 {p} 次", "等级上限 {max}，升阶 {p} 次", "レベル {max}、昇格 {p} 回", "레벨 {max}, 진급 {p}회"),
    "roster-potential": t5("{n} nodes per combatant", "每名戰鬥員 {n} 個節點", "每名战斗员 {n} 个节点", "戦闘員ごとに {n} ノード", "전투원마다 {n}개 노드"),
    "roster-ego-manifestation": t5("{s} stages, 1 material each", "{s} 個階段，各需 1 個材料", "{s} 个阶段，各需 1 个材料", "{s} 段階、各素材 1 つ", "{s}단계, 단계마다 재료 1개"),
    "roster-team-talents": t5("{k} Talents", "{k} 種特性", "{k} 种特性", "{k} 種", "{k}종"),
    "roster-mental-breakdown": t5("{k} kinds", "{k} 種", "{k} 种", "{k} 種", "{k}종"),
    "roster-classes": t5("{k} classes", "{k} 種職業", "{k} 种职业", "{k} 種", "{k}종"),
    "roster-factions": t5("{k} factions", "{k} 個勢力", "{k} 个势力", "{k} 勢力", "{k}개 세력"),
    "roster-attributes": t5("{k} attributes", "{k} 種屬性", "{k} 种属性", "{k} 種", "{k}종"),
    "roster-partners": t5("{n} partners", "{n} 名夥伴", "{n} 名伙伴", "{n} 人", "{n}명"),
    "roster-birthdays": t5("{n} characters", "{n} 名角色", "{n} 名角色", "{n} 人", "{n}명"),
}


def counts():
    kinds = {B.COLL[B.combatants[c]["link_collapse_passive_id"]]["link_collapse_type_id"] for c in B.RELEASED if B.combatants[c].get("link_collapse_passive_id") in B.COLL}
    talents = {B.combatants[c]["link_dice_technique_id"] for c in B.RELEASED if B.combatants[c].get("link_dice_technique_id") in B.DICE}
    bd = len(birthday_rows("en"))
    em = max(int(r["break_level"]) for c in B.RELEASED for r in B.limit_breaks(c))
    return {"max": max_level(), "p": promo_count(), "n_nodes": len(node_layout()), "s": em, "talents": len(talents), "kinds": len(kinds),
            "classes": len(B.classes), "factions": len({B.base[c]["link_faction_id"] for c in B.RELEASED} | {B.pbase[p]["link_faction_id"] for p in B.PARTNERS}),
            "attrs": len({B.combatants[c]["link_ego_type_id"] for c in B.RELEASED}), "partners": len(B.PARTNERS), "bd": bd}


def fact(slug, lang, k):
    f = FACTS[slug][lang]
    return f.format(max=k["max"], p=k["p"], n=k["n_nodes"] if slug == "roster-potential" else (k["partners"] if slug == "roster-partners" else k["bd"]),
                    s=k["s"], k={"roster-team-talents": k["talents"], "roster-mental-breakdown": k["kinds"], "roster-classes": k["classes"],
                                 "roster-factions": k["factions"], "roster-attributes": k["attrs"]}.get(slug, ""))


def landing_page(lang):
    k = counts()
    rows = [[f"[{lab(key, lang)}]({prefix(lang)}/systems/{slug}/)", fact(slug, lang, k)] for slug, (key, _) in SUBPAGES.items()]
    body = table([lab("page", lang), lab("fact", lang)], rows) + [""]
    desc = lab("desc", lang, max=k["max"], p=k["p"], n=k["n_nodes"], s=k["s"])
    tables = "char_ascend, combatant_ascend, potential_node, combatant_limit_break, dice_technique, collapse_passive, char_partner"
    return page("roster", lang, "title", desc, lab("caveat", lang, b=B.PINS["build_number"]), tables, body)


PAGES = {"roster": landing_page, **{slug: f for slug, (_, f) in SUBPAGES.items()}}
INDEX_TITLE = L["title"]


def _index_fact():
    k = counts()
    return {lang: FACTS["roster-levels"][lang].format(max=k["max"], p=k["p"]) for lang in LANG_KEYS}


INDEX_FACT = _index_fact()
INDEX_TABLES = "char_ascend, combatant_ascend, combatant_level, char_exp, potential_node, potential_node_require, combatant_limit_break, char_limit_break_material, dice_technique, collapse_passive, char_partner, partner_level, partner_ascend, partner_ego_passive, combatant_info, supporter_info"
