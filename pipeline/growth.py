"""Shared promotions through level 60 and combatant Unconscious Awakening."""

import json
import re

import build_pages as B
import tables as T

CN = json.loads((B.ROOT / "records/growth-zh-cn.json").read_text())
TABLES = ("proficiency, char_ascend, account_title, unlock_condition_state, story_map_node, char_exp, constant_metagame, "
          "char_base, char_combatant, char_partner, combatant_ascend, partner_ascend, "
          "char_growth_material, base_class_define, currency_define, item_material, item_currency")
TIERS = ("rare", "legend", "unique")
NOTICE, = [u["notice"] for u in json.loads((B.ROOT / "records/updates.json").read_text())["updates"]
           if u["notice"]["url"].endswith("/13168282")]
AWAKENING = {
    "en": "Only owned combatants gain Unconscious Awakening progress in Sortie. Each rank raises the combatant’s level cap by one. Starting combatants receive the full score. For later arrivals the multiplier depends on when they join.",
    "zh-TW": "只有已擁有的戰鬥員能在出擊中累積潛意識綻放進度。每提升 1 階，戰鬥員的等級上限提高 1 級。初始隊員計入全部出擊分數，中途加入的隊員則依加入時間套用倍率。",
    "zh-CN": "只有已拥有的战斗员能在 Sortie 中积累 Unconscious Awakening 进度。每提升 1 阶，战斗员的等级上限提高 1 级。初始队员计入全部分数，中途加入的队员则按加入时间套用倍率。",
    "ja": "出撃で無意識開花が進むのは所持している戦闘員のみ。無意識開花が1段階進むごとに、戦闘員のレベル上限が1上がる。開始時のメンバーは出撃スコアが全て反映され、途中参加のメンバーには参加時点に応じた倍率がかかる。",
    "ko": "보유한 전투원만 출격을 통해 무의식 개화를 진행할 수 있다. 무의식 개화가 한 단계 오를 때마다 전투원의 레벨 상한이 1씩 오른다. 처음부터 편성한 전투원은 출격 점수가 전부 반영되고 중간에 합류한 전투원은 합류 시점에 따라 배율이 달라진다.",
}
TITLE = {"en": "Level EXP and Promotion costs", "zh-TW": "升級經驗值與升階材料", "zh-CN": "升级经验值与升阶材料", "ja": "レベルアップ経験値と昇格素材", "ko": "레벨 업 경험치와 진급 재료"}
ALIASES = ["Leveling and promotions", "升級與升階", "升级与升阶", "レベルアップと昇格", "레벨 업과 진급"]
DESC = {
    "en": "Level 60 takes {ce} EXP and {cu} promotion Units for a combatant, {pe} and {pu} for a partner.",
    "zh-TW": "升到 60 級，戰鬥員需 {ce} 經驗值與升階用 {cu} 單元幣，夥伴需 {pe} 與 {pu}。",
    "zh-CN": "升到 60 级，战斗员需 {ce} 经验值和升阶用 {cu} 单元币，伙伴需 {pe} 和 {pu}。",
    "ja": "レベル60までに戦闘員は経験値{ce}と昇格用{cu}ユニット、パートナーは{pe}と{pu}が必要。",
    "ko": "60레벨까지 전투원은 경험치 {ce}과 진급용 유닛 {cu}, 파트너는 {pe}과 {pu}이 필요하다.",
}
# Other pages with a part of the subject: what a level and a promotion give.
RELATED = {
    "en": ("Stats per level and promotion", "Promotion rewards"),
    "zh-TW": ("等級與升階增加的數值", "升階獎勵"),
    "zh-CN": ("等级与升阶增加的数值", "升阶奖励"),
    "ja": ("レベルと昇格で上がるステータス", "昇格報酬"),
    "ko": ("레벨과 진급으로 오르는 스탯", "진급 보상"),
}
CAVEAT = {
    "en": "Promotion costs exclude the Units spent on leveling. Manuals match the combatant’s class and certificates match the partner’s support class.",
    "zh-TW": "升階費用不含升級消耗的單元幣。課本依戰鬥員的職業選用，認證書依夥伴的支援職業選用。",
    "zh-CN": "升阶费用不含升级消耗的单元币。教科书按战斗员的职业选用，认证书按伙伴的支援职业选用。",
    "ja": "昇格費用にレベルアップで消費するユニットは含まれない。教本は戦闘員のクラス、認定書はパートナーの支援クラスに対応する。",
    "ko": "진급 비용에는 레벨 업에 쓰는 유닛이 포함되지 않는다. 교본은 전투원의 클래스에, 인증서는 파트너의 지원 클래스에 맞춰 사용한다.",
}
RARITY = {
    "en": "The EXP needed per level differs between [combatants]({p}/combatants/) and [partners]({p}/partners/) but is the same across rarities within each group.",
    "zh-TW": "[戰鬥員]({p}/combatants/)和[夥伴]({p}/partners/)各有一套升級經驗值需求，同類別內不分稀有度。",
    "zh-CN": "[战斗员]({p}/combatants/)和[伙伴]({p}/partners/)各有一套升级经验值需求，同类别内不分稀有度。",
    "ja": "[戦闘員]({p}/combatants/)と[パートナー]({p}/partners/)では必要経験値が異なるが、それぞれのレアリティによる差はない。",
    "ko": "[전투원]({p}/combatants/)과 [파트너]({p}/partners/)의 레벨 업에 필요한 경험치는 서로 다르지만, 각각 등급에 따른 차이는 없다.",
}
LABELS = {
    "en": ("Promotion requirements", "Level cap", "World Lv.", "Promotion mission to clear", "EXP required", "Levels", "Combatant", "Partner",
           "EXP per item", "Manuals and Units for combatant promotions", "Certificates and Units for partner promotions", "Manuals by class", "Certificates by support class", "Total", "Common", "Advanced", "Premium"),
    "zh-TW": ("升階條件", "等級上限", "世界等級", "須完成的升階任務", "升級所需經驗值", "等級", "戰鬥員", "夥伴",
              "每件材料的經驗值", "戰鬥員升階所需課本與單元幣", "夥伴升階所需認證書與單元幣", "各職業課本", "各支援職業認證書", "合計", "初階", "中階", "高階"),
    "zh-CN": ("升阶条件", "等级上限", "世界等级", "须完成的升阶任务", "升级所需经验值", "等级", "战斗员", "伙伴",
              "每件材料的经验值", "战斗员升阶所需教科书和单元币", "伙伴升阶所需认证书和单元币", "各职业教科书", "各支援职业认证书", "合计", "初阶", "中阶", "高阶"),
    "ja": ("昇格条件", "レベル上限", "ワールドレベル", "クリアが必要な昇級任務", "必要経験値", "レベル", "戦闘員", "パートナー",
           "素材1個あたりの経験値", "戦闘員の昇格に必要な教本とユニット", "パートナーの昇格に必要な認定書とユニット", "クラス別の教本", "支援クラス別の認定書", "合計", "下級", "中級", "上級"),
    "ko": ("진급 조건", "레벨 상한", "월드 레벨", "완료해야 하는 진급 임무", "레벨 업 필요 경험치", "레벨", "전투원", "파트너",
           "재료 1개당 경험치", "전투원 진급에 필요한 교본과 유닛", "파트너 진급에 필요한 인증서와 유닛", "클래스별 교본", "지원 클래스별 인증서", "합계", "하급", "중급", "상급"),
}


ENTRY = {
    "en": ("Captain Lv.", "Clear first", "Ch. {}"),
    "zh-TW": ("艦長等級", "先通關", "第 {} 章"),
    "zh-CN": ("舰长等级", "先通关", "第 {} 章"),
    "ja": ("艦長レベル", "先にクリアする任務", "第{}章"),
    "ko": ("함장 레벨", "선행 임무", "{}장"),
}


def mission_entry(node_id, lang, text):
    battles = T.rows("story_map(battle)@story_map_node.db")
    states = T.rows("unlock_condition_state@unlock_condition_state.db")
    node = battles[node_id]
    # Map visibility is looser than entry. The mission needs both conditions.
    clear_id, level_id = node["enter_cond_link_unlock_condition_state_id"].split(" && ")
    level = states[level_id]
    assert level["condition_type"] == "ACCOUNT_LEVEL"
    assert re.findall(r"\d+", text[node["code_title"]]) == [level["condition_value"]]
    clear = states.get(clear_id) or T.rows("story_map(story)@unlock_condition_state.db")[clear_id]
    assert clear["condition_type"] == "STORY_CLEAR"
    target = clear["condition_multiple_link"]
    prior = battles.get(target) or T.rows("story_map(story)@story_map_node.db")[target]
    chapter = ENTRY[lang][2].format(prior["ui_chapter"])
    label = text[prior["code_title"]] if target in battles else text[prior["name"]]
    return level["condition_value"], f"{chapter} · {label}"


def gates(lang):
    levels = sorted(T.rows("char_growth@char_ascend.db").values(), key=lambda r: int(r["ascend"]))
    assert [(int(r["ascend"]), int(r["max_level"])) for r in levels] == [(n, 10 * (n + 1)) for n in range(6)]
    text = T.text(B.LANGS[lang][1] or "en")
    for prev, row in zip(levels, levels[1:]):
        key, = row["link_unlock_condition_state_id"].strip("[]").split(",")
        title = T.rows("account_title@account_title.db")[key]
        gate = T.rows("unlock_condition_state@unlock_condition_state.db")[key]
        assert title["link_unlock_condition_state_id"] == key and gate["condition_type"] == "STORY_CLEAR"
        # The first Japanese mission uses 新米艦長 where the title says 新人艦長.
        mission = re.search(r"[【\[]([^】\]]+)[】\]]", text[gate["unlock_condition_ui_desc"]])[1]
        rank = text[title["account_title_name"]]
        assert rank == mission or (lang, rank, mission) == ("ja", "新人艦長", "新米艦長")
        label = rank if rank == mission else f"{mission}（{rank}）"
        assert re.findall(r"\d+", text[title["account_title_desc"]]) == [row["max_level"]]
        entry = mission_entry(gate["condition_multiple_link"], lang, text)
        change = f'{prev["max_level"]} → {row["max_level"]}'
        yield (change, row["require_link_world_level_id"], label, *entry)


def experience(partner=False):
    # Level L pays for L -> L+1. The partner columns end with a sentinel at 60.
    rows = {int(r["level"]): r for r in T.rows("char_growth@char_exp.db").values()}
    assert all(rows[60][k] == "-1" for k in rows[60] if k.startswith("supporter_rarity_"))
    assert all(rows[62][k] == "-1" for k in rows[62] if k.startswith("combatant_rarity_"))
    kind = "supporter" if partner else "combatant"
    fields = [k for k in rows[1] if k.startswith(kind + "_rarity_") and k.endswith("_require_exp")]
    assert len(fields) == (3 if partner else 2)
    for level in range(1, 60 if partner else 62):
        amount, = {int(rows[level][k]) for k in fields}
        assert amount > 0
        yield amount


def exp_bands(combatant, partner):
    for end in range(10, 61, 10):
        start = max(1, end - 10)
        yield (f"{start} → {end}", sum(combatant[start-1:end-1]), sum(partner[start-1:end-1]))


def awakening(text, exp):
    ranks = sorted(int(r["level"]) for r in T.rows("proficiency@proficiency.db").values())
    assert ranks == [1, 2]
    for rank in ranks:
        assert text[f"ui_proficiency_level_{rank}"].endswith(f"+{rank}")
        level = 60 + rank
        yield (rank, f"{level - 1} → {level}", exp[level - 2])


def training_items():
    constants = T.rows("constant_metagame@constant_meta.db")
    for tier in ("common", "rare", "legend"):
        keys = [f"{kind}_exp_{tier}" for kind in ("combatant", "supporter")]
        amount, = {int(constants[k + "_value"]["value"]) for k in keys}
        yield (amount, *(constants[k + "_item"]["value"] for k in keys))


def promotions(partner):
    """Publish a shared price and class map only if every released character agrees."""
    if partner:
        roster, base, chars = B.PARTNERS, B.pbase, B.pchar
        costs = T.rows("partner_base@partner_ascend.db")
        group, role = "link_partner_ascend_group", "passive_condition_link_base_class_define_id"
    else:
        roster, base, chars = B.RELEASED, B.base, B.combatants
        costs = T.rows("char_base@combatant_ascend.db")
        group, role = "link_combatant_ascend_group", "link_base_class_define_id"
    materials = {}
    for cid in roster:
        cls = chars[cid][role]
        mat = T.rows("char_growth@char_growth_material.db")[base[cid]["link_char_growth_material_id"]]
        ids = tuple(mat[f"ascend_tree_{t}_link_item_id"] for t in TIERS)
        prior = materials.setdefault(cls, ids)
        assert prior == ids, (cid, cls)
    groups = {chars[cid][group] for cid in roster}
    prices = {}
    for row in costs.values():
        if row["group"] in groups and int(row["ascend"]):
            stage = int(row["ascend"])
            assert int(row["require_ascend_count"]) == 0
            counts = tuple(int(row[f"require_ascend_tree_{t}_count"]) for t in TIERS)
            price = (*counts, int(row["require_basic_currency_count"]))
            prior = prices.setdefault(stage, price)
            assert prior == price, (group, stage)
    assert {(r["group"], int(r["ascend"])) for r in costs.values() if r["group"] in groups} == {
        (g, n) for g in groups for n in range(6)}
    return prices, materials


def table(headers, rows, total=None):
    def line(cells):
        return "| " + " | ".join(f"{v:,}" if isinstance(v, int) else v for v in cells) + " |"

    if total:
        rows.append((total, *(sum(col) for col in list(zip(*rows))[1:])))
    return [line(headers), line(["---"] * len(headers)), *map(line, rows), ""]


def description(lang):
    """The totals up to level 60, from the same rows as the tables."""
    units = [f"{sum(price[-1] for price in promotions(partner)[0].values()):,}" for partner in (False, True)]
    exp = [f"{sum(list(experience(partner))[:59]):,}" for partner in (False, True)]
    return DESC[lang].format(ce=exp[0], pe=exp[1], cu=units[0], pu=units[1])


def body(lang, prefix):
    (conditions, cap, world, mission, exp, levels, combatant, partner, per_item,
     combatant_cost, partner_cost, manuals, certificates, total, *tiers) = LABELS[lang]
    text = T.text(B.LANGS[lang][1] or "en")
    items = T.rows("item_material@item.db")
    currency = T.rows("currency_define@currency_define.db")["basic_currency"]["multiple_link"]

    def name(i):
        row = T.rows("item_currency@item.db")[i] if i == currency else items[i]
        return CN["items"][i] if lang == "zh-CN" else text[row["name"]]

    steps = list(gates(lang))
    out = [f"## {conditions}", ""]
    out += table([cap, world, mission], [step[:3] for step in steps])
    entry_heading = {"en": "Mission entry requirements", "zh-TW": "升階任務進入條件", "zh-CN": "升阶任务进入条件",
                     "ja": "昇級任務の参加条件", "ko": "진급 임무 입장 조건"}
    out += [f"### {entry_heading[lang]}", ""]
    out += table([mission, *ENTRY[lang][:2]], [step[2:] for step in steps])
    out += [f"## {exp}", "", RARITY[lang].format(p=prefix), ""]
    c_exp, p_exp = list(experience()), list(experience(True))
    out += table([levels, combatant, partner], list(exp_bands(c_exp, p_exp)), total)
    out += [f"### {per_item}", ""]
    out += table(["EXP", combatant, partner], [(amount, name(a), name(b)) for amount, a, b in training_items()])
    out += [f"### {text['ui_proficiency']}", "", AWAKENING[lang], ""]
    level_exp = {"en": "Leveling EXP", "zh-TW": "升級經驗值", "zh-CN": "升级经验值", "ja": "レベルアップ経験値", "ko": "레벨 업 경험치"}
    out += table([text["ui_proficiency"], levels, level_exp[lang]], [*awakening(text, c_exp), (total, "1 → 62", sum(c_exp))])
    for is_partner, heading, material in [(False, combatant_cost, manuals), (True, partner_cost, certificates)]:
        prices, materials = promotions(is_partner)
        out += [f"## {heading}", ""]
        out += table([cap, *tiers, name(currency)], [(step[0], *prices[n]) for n, step in enumerate(steps, 1)], total)
        out += [f"### {material}", ""]
        rows = []
        for cls, definition in B.classes.items():
            names = [name(i) for i in materials[cls]]
            role = text[definition["class_name"]]
            if lang == "zh-CN":
                role = names[0].removeprefix("初阶").removesuffix("认证书" if is_partner else "教科书")
            assert all(role in n and tier in n for tier, n in zip(tiers, names)), names
            rows.append((role, *names))
        out += table([B.L["class"][lang], *tiers], rows)
    stats, rewards = RELATED[lang]
    return out + [f"- [{stats}]({prefix}/systems/roster-levels/)", f"- [{rewards}]({prefix}/systems/captain-promotion-rewards/)"]
