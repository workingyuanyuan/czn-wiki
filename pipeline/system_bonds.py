"""Write the bonds pages (`systems/bonds*`) in every language from the decoded tables of the pinned build.

  python3 -I pipeline/system_bonds.py

Pages (slug -> builder in PAGES): Affinity levels and bonuses (friendship_level, combatant_friendship_bonus),
gifts (item_material, item_gift_material, town_area_reward, favorite_gift_collection), favorite gifts per
combatant (favorite_gift_collection, favorite_gift_collection_set), counseling (counseling_result,
counseling_archive, town_constant_meta), the Research Facility (town_research, town_research_node_level,
town_indicator, account_skill, town_place, town_shop_product, town_policy_option_balance), Ark City
(town_place, town_area, town_area_reward, town_normal_visit, town_guidebook_reward, town_policy,
town_policy_calamity, town_indicator, town_constant_meta) and its facilities (cafe_cat, restaurant, stagecs).
Only released combatants (records/released.json) are listed; the build stops when a table names another.
Help and effect texts are not shown: their numbers go into our own tables, each checked here against the
table that holds it, and the build stops when they differ. A field whose unit or meaning neither the
tables nor the client text states is not used (psychosis_recover_price, gift_exp_favorite_bonus,
the tax rates of town_indicator, town_story_visit, whose friendship level 99 no combatant reaches).
"""

import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_pages as B
import build_systems as S
import tables as T

ROOT, DOCS, LANGS, PINS = B.ROOT, B.DOCS, B.LANGS, B.PINS
RELEASED = B.RELEASED
page, src, text_src, prefix, num = S.page, S.src, S.text_src, S.prefix, S.num


def tx(lang):
    """The client text of the page's language; Simplified Chinese pages take English names (AGENTS.md)."""
    return T.text(LANGS[lang][1] or "en")


USED = set()  # client text keys the pages show, written to records/bonds-names.json for pipeline/check_prose.py


def name(key, lang):
    USED.add(key)
    v = tx(lang).get(key)
    if v is None:
        raise SystemExit(f"bonds: no text {key} for {lang}")
    return re.sub(r"<[^>]*>", "", v).strip()


CN_ITEMS = json.loads((ROOT / "records/bonds-zh-cn.json").read_text())
BW_SOURCE = {"title": "卡厄思梦境 BWIKI：模块:Item/data（CC BY-NC-SA 3.0）",
             "url": "https://wiki.biligame.com/czn/Special:PermanentLink/24262"}


def item(i, lang):
    if lang == "zh-CN" and i in CN_ITEMS:
        return CN_ITEMS[i]
    return name(f"item@name@{i}", lang)


def rarity(r, lang):
    return S.g(f"rarity_{r.split('_', 1)[1].lower()}", lang)


BW_ROSTER = {"title": "卡厄思梦境 BWIKI：主战员图鉴（CC BY-NC-SA 3.0）",
             "url": B.ZHCN["1041"]["source"]}


def combatant(cid, lang):
    rel = RELEASED.get(cid)
    if rel is None:
        raise SystemExit(f"bonds: combatant {cid} is not in records/released.json")
    names = B.names_of(cid)
    return f"[{names[lang] or names['en']}]({prefix(lang)}/combatants/{rel['slug']}/)"


def by_cid(cids):
    return sorted(cids, key=lambda c: list(RELEASED).index(c))


def sep(lang):
    return "、" if lang in ("zh-TW", "zh-CN", "ja") else ", "


def table(head, rows):
    return ["| " + " | ".join(head) + " |", "|" + " --- |" * len(head)] + ["| " + " | ".join(str(c) for c in r) + " |" for r in rows]


def plain(key, lang="en"):
    v = T.text(lang).get(key)
    return re.sub(r"<[^>]*>", "", v) if v else ""


def ints(s):
    return [x.strip() for x in s.strip("[]").split(",") if x.strip()]


L5 = lambda en, tw, cn, ja, ko: {"en": en, "zh-TW": tw, "zh-CN": cn, "ja": ja, "ko": ko}

L = {
    "applies": S.L["applies"],
    "level": L5("Level", "等級", "等级", "レベル", "레벨"),
    "exp_next": L5("Affinity EXP to next level", "升至下一級的好感度經驗", "升至下一级的好感度经验", "次のレベルまでの好感度経験値", "다음 레벨까지 호감도 경험치"),
    "exp_total": L5("Total Affinity EXP", "累計好感度經驗", "累计好感度经验", "累計好感度経験値", "누적 호감도 경험치"),
    "bonus": L5("Bonus", "加成", "加成", "ボーナス", "보너스"),
    "reward": L5("Reward", "獎勵", "奖励", "報酬", "보상"),
    "source": L5("Source", "來源", "来源", "入手方法", "획득 방법"),
    "exp": L5("Affinity EXP", "好感度經驗", "好感度经验", "好感度経験値", "호감도 경험치"),
    "page": S.L["page"],
    "fact": S.L["fact"],
    "item": B.L["item"],
    "value": B.L["value"],
    "rarity": B.L["rarity"],
    "combatant": L5("Combatant", "戰鬥員", "战斗员", "戦闘員", "전투원"),
    "per_rank": L5("by rank", "依階級", "依阶级", "ランク別", "랭크별"),
}

PCT = lambda v: f"{num(v)}%"


# ---- Affinity ----

FL = T.rows("friendship_level@friendship_level.db")
FB = T.rows("combatant_friendship_bonus@combatant_friendship_bonus.db")
GM = T.rows("item_material@item_gift_material.db")
IM = T.rows("item_material@item.db")
CR = T.rows("counseling_result@counseling_result.db")
CA = T.rows("counseling_archive@counseling_archive.db")
TC = {k: r["value"] for k, r in T.rows("town_constant_meta@town_constant_meta.db").items()}
NV = T.rows("town_visit@town_normal_visit.db")
GB = T.rows("town_visit@town_guidebook_reward.db")
FG = T.rows("favorite_gift_collection@favorite_gift_collection.db")
FS = T.rows("favorite_gift_collection@favorite_gift_collection_set.db")
STAT = {"S_ATK_INC_ADD_OUT": "stat_atk", "S_DEF_INC_ADD_OUT": "stat_def", "S_HP_INC_ADD_OUT": "stat_hp"}
CRYSTAL, UNIT, NOTES, LENS, PASS, AETHER, CLOCK = "2000004", "2000001", "2000018", "2000023", "2000051", "2000002", "3000007"
MAX_LEVEL = max(int(k) for k in FL)
assert FL[str(MAX_LEVEL)]["exp"] == "-1" and all(int(FL[str(i)]["exp"]) > 0 for i in range(1, MAX_LEVEL)), "friendship_level changed"
TOTAL = {1: 0}
for i in range(2, MAX_LEVEL + 1):
    TOTAL[i] = TOTAL[i - 1] + int(FL[str(i - 1)]["exp"])
GENERAL = {int(r["level"]): r for r in FB.values() if r["group"] == "friendship_bonus_no_bg"}
assert sorted(GENERAL) == list(range(2, MAX_LEVEL + 1)), "the general Affinity bonus no longer covers levels 2-40"
GIFT_EXP = sorted({int(r["friendship_exp"]) for r in GM.values()})
GIFT_RARITY = {int(GM[g]["friendship_exp"]): {IM[g]["rarity"] for g in GM if GM[g]["friendship_exp"] == GM[i]["friendship_exp"]} for i in GM for g in [i]}
assert all(len(v) == 1 for v in GIFT_RARITY.values()), "gifts of one Affinity EXP differ in rarity"
GIFT_RARITY = {e: v.pop() for e, v in GIFT_RARITY.items()}
VISIT = {(r["success_reward_friendship_exp"], r["fail_reward_friendship_exp"]) for r in NV.values()}
assert len(VISIT) == 1, "Excursion Affinity EXP differs between Excursions"
VISIT_OK, VISIT_FAIL = (int(x) for x in VISIT.pop())
STABILITY = sorted({(int(r["stability_point"]), int(r["reward_friendship"])) for r in CR.values()})
assert all(sorted((int(r["stability_point"]), int(r["reward_friendship"])) for r in CR.values() if r["link_char_base_id"] == c) == STABILITY for c in {r["link_char_base_id"] for r in CR.values()}), \
    "a combatant's counseling results differ from the others'"
for r in CR.values():
    RELEASED.get(r["link_char_base_id"]) or sys.exit(f"bonds: counseling_result names unreleased {r['link_char_base_id']}")


def bonus_cell(r, lang):
    out = []
    for i in range(3):
        sid, v = r[f"stat{i}_link_stat_list_id"], r[f"stat{i}_value"]
        if sid != "none" and v not in ("0", "-1"):
            out.append(f"{S.g(STAT[sid], lang) if LANGS[lang][1] else ZH_STAT[sid]} +{v}")
    return sep(lang).join(out)


# Simplified Chinese stat words: the site's own labels (BWIKI gives none for these).
ZH_STAT = {"S_ATK_INC_ADD_OUT": "攻击力", "S_DEF_INC_ADD_OUT": "防御力", "S_HP_INC_ADD_OUT": "生命值"}
CN_WORD = {"ui_text_friendship": "好感度"}


def word(key, lang, cn):
    """A client word in the page's language; on Simplified Chinese pages the site's own word `cn`."""
    return cn if LANGS[lang][1] is None else name(key, lang)


LA = {
    "title": None,  # client word ui_text_friendship
    "desc": L5("Affinity with the Captain ranges from 1 to {m}, and each level gained gives a stat bonus and {i} ×{c}.",
               "好感度是戰鬥員與艦長的羈絆，從 1 級到 {m} 級；每升一級獲得能力值加成與{i} ×{c}。",
               "好感度是战斗员与舰长的羁绊，从 1 级到 {m} 级；每升一级获得属性加成与 {i} ×{c}。",
               "好感度は戦闘員と艦長の絆で、1 から {m} まで上がり、レベルが上がるたびに能力値ボーナスと{i} ×{c}を得る。",
               "호감도는 전투원과 함장의 유대로 1~{m}레벨이며, 레벨이 오를 때마다 능력치 보너스와 {i} ×{c}를 얻는다."),
    "caveat": L5("Affinity counts for each combatant on its own; level {m} is the highest and takes {t} Affinity EXP in total.",
                 "好感度按戰鬥員各自計算；{m} 級為上限，累計需要 {t} 好感度經驗。",
                 "好感度按战斗员各自计算；{m} 级为上限，累计需要 {t} 好感度经验。",
                 "好感度は戦闘員ごとに数え、最大の {m} レベルまでに好感度経験値が累計 {t} 必要。",
                 "호감도는 전투원마다 따로 계산하며, 최고 {m}레벨까지 누적 호감도 경험치 {t} 필요하다."),
    "levels": L5("Levels", "等級", "等级", "レベル", "레벨"),
    "gain": L5("Ways to gain Affinity", "提升好感度的方式", "提升好感度的方式", "好感度の上げ方", "호감도 올리는 방법"),
    "gift": L5("Gift, by rarity", "禮物，依稀有度", "礼物，依稀有度", "プレゼント（レアリティ別）", "선물(등급별)"),
    "visit": L5("Excursion: success / failure", "外出：成功／失敗", "外出：成功／失败", "お出かけ：成功／失敗", "외출: 성공 / 실패"),
    "counsel": L5("Counseling, by Stability", "諮商，依穩定度", "咨询，依稳定度", "カウンセリング（安定度別）", "상담(안정도별)"),
    "research": L5("Research Facility nodes", "研究設施節點", "研究设施节点", "研究施設のノード", "연구 시설 노드"),
    "research_v": L5("raise the values above", "提高上列數值", "提高上列数值", "上の値を上げる", "위 수치를 높임"),
    "pages": L5("Related systems", "相關系統", "相关系统", "関連システム", "관련 시스템"),
}


def affinity_page(lang):
    m, crystals = MAX_LEVEL, {r["item0_count"] for r in GENERAL.values()}
    assert len(crystals) == 1 and {r["reward0_link_item_id"] for r in GENERAL.values()} == {CRYSTAL}
    c = crystals.pop()
    title = word("ui_text_friendship", lang, "好感度")
    rows = []
    for lv in range(1, m + 1):
        r = GENERAL.get(lv)
        nxt = FL[str(lv)]["exp"]
        rows.append([lv, "" if nxt == "-1" else nxt, TOTAL[lv], bonus_cell(r, lang) if r else "", f"{item(CRYSTAL, lang)} ×{r['item0_count']}" if r else ""])
    body = [f"## {LA['levels'][lang]}", ""] + table([L["level"][lang], L["exp_next"][lang], L["exp_total"][lang], L["bonus"][lang], L["reward"][lang]], rows)
    gains = [[f"[{LA['gift'][lang]}]({prefix(lang)}/systems/bonds-gifts/)", sep(lang).join(f"{rarity(GIFT_RARITY[x], lang)} {x}" for x in GIFT_EXP)], [LA["visit"][lang], f"{VISIT_OK} / {VISIT_FAIL}"],
             [f"[{LA['counsel'][lang]}]({prefix(lang)}/systems/bonds-counseling/)", sep(lang).join(f"{s}: {e}" for s, e in STABILITY)],
             [L5("Policy approved", "政策獲批准", "政策获批准", "政策承認", "정책 승인")[lang], TC["town_policy_friendship_exp"]],
             [f"[{LA['research'][lang]}]({prefix(lang)}/systems/bonds-research/)", LA["research_v"][lang]]]
    body += ["", f"## {LA['gain'][lang]}", ""] + table([L["source"][lang], L["exp"][lang]], gains)
    body += ["", f"## {LA['pages'][lang]}", ""] + table([L["page"][lang], L["fact"][lang]], index_rows(lang)) + [""]
    desc = LA["desc"][lang].format(m=m, c=c, i=item(CRYSTAL, lang))
    caveat = LA["caveat"][lang].format(m=m, t=TOTAL[m])
    srcs = [src("friendship_level, combatant_friendship_bonus, item_gift_material, town_normal_visit, counseling_result, town_constant_meta"), text_src(lang), BW_SOURCE]
    aliases = [word("ui_text_friendship", l2, "好感度") for l2 in LANGS] + ["Affinity", "Bond", "羈絆", "絆", "유대"]
    return page(title, desc, caveat, srcs, aliases, body[:-1], lang)


# ---- Gifts ----

GIFTS = sorted(GM, key=int)
AR = T.rows("town_area_reward@town_area_reward.db")
AREA = T.rows("town_map_bone@town_area.db")
GIFT_AREA = {}
for k, r in AR.items():
    area = "area_" + k.split("_")[3]
    assert area in AREA, k
    if r["link_item_id"] in GM:
        GIFT_AREA.setdefault(r["link_item_id"], []).append(area)
FAN = {}
for r in FG.values():
    FAN.setdefault(r["link_item_id"], []).append(r["id"].split("_")[0])
assert set(FAN) <= set(GM), "a favorite gift is not a gift item"

LG = {
    "title": L5("Gifts", "禮物", "礼物", "プレゼント", "선물"),
    "desc": L5("Combatants can receive {n} types of gifts, worth {e} Affinity EXP by rarity.",
               "戰鬥員可收下 {n} 種禮物，依稀有度給予 {e} 好感度經驗。",
               "战斗员可收下 {n} 种礼物，依稀有度给予 {e} 好感度经验。",
               "戦闘員に贈れるプレゼントは {n} 種で、レアリティにより好感度経験値 {e}。",
               "전투원에게 줄 수 있는 선물은 {n}종이며, 등급에 따라 호감도 경험치 {e}을 준다."),
    "caveat": L5("During Excursions, combatants at Affinity level {m} cannot receive gifts.",
                 "外出時，好感度達 {m} 級的戰鬥員不能再收禮物。",
                 "外出时，好感度达 {m} 级的战斗员不能再收礼物。",
                 "外出中は好感度 {m} レベルの戦闘員にはプレゼントを贈れない。",
                 "외출 중에는 호감도 {m}레벨인 전투원에게는 선물을 더 줄 수 없다."),
    "gift": L5("Gift", "禮物", "礼物", "プレゼント", "선물"),
    "area": L5("Excursion area", "外出區域", "外出区域", "お出かけエリア", "외출 구역"),
    "fans": L5("Favorite of", "偏好此禮物的戰鬥員", "偏好此礼物的战斗员", "好みの戦闘員", "선호하는 전투원"),
}


def area_name(a, lang):
    return name(AREA[a]["name"], lang)


def story_gate(key, lang):
    gate = T.rows("unlock@unlock.db")[key]["link_unlock_condition_state_id"]
    assert gate == "[unlock_story_node_01_02_8]"
    cond = T.rows("story_map@unlock_condition_state.db")[gate[1:-1]]
    assert cond["condition_type"] == "STORY_CLEAR"
    node = T.rows("story_map(story)@story_map_node.db")[cond["condition_multiple_link"]]
    assert node["id"] == "nw_story_node_01_02_09" and node["no_use"] != "YES"
    return L5("Clear {}", "通關 {}", "通关 {}", "{}クリア", "{} 클리어")[lang].format(" · ".join([
        name("nw_story_map_chapter@name@m0102", lang), name(node["code_title"], lang), name(node["name"], lang)]))


def gifts_page(lang):
    rows = []
    for g in sorted(GIFTS, key=lambda g: (int(GM[g]["friendship_exp"]), int(g))):
        fans = sep(lang).join(combatant(c, lang) for c in by_cid(FAN.get(g, [])))
        rows.append([item(g, lang), rarity(IM[g]["rarity"], lang), GM[g]["friendship_exp"], sep(lang).join(area_name(a, lang) for a in GIFT_AREA.get(g, [])), fans])
    body = table([LG["gift"][lang], L["rarity"][lang], L["exp"][lang], LG["area"][lang], LG["fans"][lang]], rows) + [""]
    e = " / ".join(str(x) for x in GIFT_EXP)
    srcs = [src("unlock, story_map, story_map(story), item_material, item_gift_material, town_area_reward, town_area, favorite_gift_collection"), text_src(lang), BW_SOURCE, BW_ROSTER]
    aliases = [LG["title"][l2] for l2 in LANGS] + ["Presents", "贈禮", "선물하기"]
    body += ["", "## " + L5("Unlock", "解鎖條件", "解锁条件", "解放条件", "해금 조건")[lang], "", story_gate("unlock_combatant_gift", lang), ""]
    return page(LG["title"][lang], LG["desc"][lang].format(n=len(GIFTS), e=e), LG["caveat"][lang].format(m=MAX_LEVEL), srcs, aliases, body[:-1], lang)


# ---- Favorite gifts ----

LF = {
    "title": L5("Favorite gifts", "偏好禮物", "偏好礼物", "好みのプレゼント", "선호 선물"),
    "desc": L5("Each of the {n} combatants has {k} favorite gifts; each one recorded gives {ci} ×{c}, all {k} add {si} ×{s}.",
               "{n} 名戰鬥員各有 {k} 種偏好禮物；每收集一種得{ci} ×{c}，集滿 {k} 種再得{si} ×{s}。",
               "{n} 名战斗员各有 {k} 种偏好礼物；每收集一种得 {ci} ×{c}，集满 {k} 种再得 {si} ×{s}。",
               "戦闘員 {n} 人にそれぞれ好みのプレゼントが {k} 種あり、1 種ごとに{ci} ×{c}、全種で{si} ×{s}。",
               "전투원 {n}명에게 각각 선호 선물이 {k}종 있으며, 1종마다 {ci} ×{c}, 모두 모으면 {si} ×{s}."),
    "caveat": L5("The collection rewards come once for each gift, when a combatant first receives it.",
                 "收集獎勵每種禮物只給一次，在戰鬥員首次收到該禮物時發放。",
                 "收集奖励每种礼物只给一次，在战斗员首次收到该礼物时发放。",
                 "収集報酬は、戦闘員がそのプレゼントを初めて受け取ったときに 1 回だけもらえる。",
                 "수집 보상은 전투원이 그 선물을 처음 받을 때 선물마다 한 번 받는다."),
    "gifts": L5("Favorite gifts", "偏好禮物", "偏好礼物", "好みのプレゼント", "선호 선물"),
    "lv": L5("Affinity Lv {n}", "好感度 {n} 級", "好感度 {n} 级", "好感度 {n}", "호감도 {n}레벨"),
    "unigram": L5("{u} at Affinity Lv", "{u}解鎖的好感度等級", "{u}解锁的好感度等级", "{u}が開く好感度", "{u} 해금 호감도 레벨"),
    "rewards": L5("Rewards", "獎勵", "奖励", "報酬", "보상"),
    "each": L5("Each favorite gift recorded", "收集每種偏好禮物", "收集每种偏好礼物", "好みのプレゼント 1 種ごと", "선호 선물 1종마다"),
    "set": L5("All {k} favorite gifts of one combatant", "集滿同一戰鬥員的 {k} 種偏好禮物", "集满同一战斗员的 {k} 种偏好礼物", "1 人の好みのプレゼント {k} 種すべて", "한 전투원의 선호 선물 {k}종 모두"),
}
PETITE = {}
UNIGRAM = {}
for r in FB.values():
    cid = r["group"].rsplit("_", 1)[1]
    if cid == "bg":
        continue
    if r["special_link_item_id"] not in ("-1", ""):
        PETITE[cid] = (int(r["level"]), r["special_link_item_id"])
    if r["unlock_text"] == "combatant_friendship_bonus@ref@unlock_text":
        UNIGRAM.setdefault(cid, []).append(int(r["level"]))
assert set(PETITE) | set(UNIGRAM) <= set(RELEASED), "combatant_friendship_bonus names an unreleased combatant"
assert len({lv for lv, _ in PETITE.values()}) == 1, "Petite figures come at more than one Affinity level"
PETITE_LV = next(iter(PETITE.values()))[0]
SETS = {r["link_char_base_id"]: r for r in FS.values()}
assert set(SETS) <= set(RELEASED)


def favorites_page(lang):
    k = {len(ints(r["link_favorite_gift_collection_id"])) for r in SETS.values()}
    each = {(r["reward_link_item_id"], r["reward_item_count"]) for r in FG.values()}
    sets = {(r["reward_link_item_id"], r["reward_item_count"]) for r in SETS.values()}
    assert len(k) == 1 and len(each) == 1 and len(sets) == 1, "favorite gift rewards differ between combatants"
    k, (ei, ec), (si, sc) = k.pop(), each.pop(), sets.pop()
    assert (ei, si) == (CRYSTAL, LENS), "favorite gift reward items changed: change the description"
    uni = word("ui_messenger_title", lang, "Unigram")
    rows = []
    for cid in by_cid(SETS):
        gifts = [FG[i]["link_item_id"] for i in ints(SETS[cid]["link_favorite_gift_collection_id"])]
        pet = PETITE.get(cid)
        rows.append([combatant(cid, lang), sep(lang).join(item(g, lang) for g in gifts), item(pet[1], lang) if pet else "",
                     sep(lang).join(str(x) for x in sorted(UNIGRAM.get(cid, [])))])
    body = table([L["combatant"][lang], LF["gifts"][lang], LF["lv"][lang].format(n=PETITE_LV), LF["unigram"][lang].format(u=uni)], rows)
    body += ["", f"## {LF['rewards'][lang]}", ""] + table([L["item"][lang], L["reward"][lang]],
                                                         [[LF["each"][lang], f"{item(ei, lang)} ×{ec}"], [LF["set"][lang].format(k=k), f"{item(si, lang)} ×{sc}"]]) + [""]
    desc = LF["desc"][lang].format(n=len(SETS), k=k, c=ec, s=sc, ci=item(ei, lang), si=item(si, lang))
    srcs = [src("favorite_gift_collection, favorite_gift_collection_set, combatant_friendship_bonus"), text_src(lang), BW_SOURCE, BW_ROSTER]
    aliases = [LF["title"][l2] for l2 in LANGS] + ["Favorite presents", "喜好禮物", "喜欢的礼物", "好きなプレゼント"]
    return page(LF["title"][lang], desc, LF["caveat"][lang], srcs, aliases, body[:-1], lang)


# ---- Counseling ----

LC = {
    "title": L5("Counseling", "諮商", "咨询", "カウンセリング", "상담"),
    "desc": L5("Counseling treats a combatant in Deep Trauma at the Epione Center; its Stability sets the Affinity EXP gained.",
               "諮商在治療中心治療深層創傷的戰鬥員；穩定度決定獲得的好感度經驗。",
               "咨询在治疗中心治疗深层创伤的战斗员；稳定度决定获得的好感度经验。",
               "カウンセリングはエピオネセンターでディープトラウマの戦闘員を治療し、安定度で好感度経験値が決まる。",
               "상담은 에피오네 센터에서 딥 트라우마 상태의 전투원을 치료하며, 안정도에 따라 호감도 경험치가 정해진다."),
    "caveat": L5("Counseling restores the Corrupted Data of the Deep Trauma; Memory Erasure, the other treatment, deletes it.",
                 "諮商會將深層創傷產生的損壞資料復原為正常資料；另一種治療「消除記憶」則會使它消失。",
                 "咨询会将深层创伤产生的损坏数据复原为正常数据；另一种治疗“消除记忆”则会使它消失。",
                 "カウンセリングはディープトラウマで生じた損傷データを正常なデータに戻し、もう 1 つの治療である記憶消去はそれを消す。",
                 "상담은 딥 트라우마로 생긴 손상 데이터를 정상 데이터로 복원하고, 다른 치료인 기억 소거는 그것을 없앤다."),
    "cost": L5("Cost", "費用", "费用", "コスト", "비용"),
    "cost_pass": L5("One counseling session", "一次諮商", "一次咨询", "カウンセリング 1 回", "상담 1회"),
    "cost_alt": L5("Without a {p}", "沒有{p}時", "没有{p}时", "{p}がないとき", "{p}이(가) 없을 때"),
    "stab": L5("Stability and Affinity", "穩定度與好感度", "稳定度与好感度", "安定度と好感度", "안정도와 호감도"),
    "stab_h": L5("Stability", "穩定度", "稳定度", "安定度", "안정도"),
    "records": L5("Counseling Records", "諮商紀錄", "咨询记录", "カウンセリング記録", "상담 기록"),
    "rec_reward": L5("Reward per record", "每筆紀錄獎勵", "每笔记录奖励", "記録ごとの報酬", "기록당 보상"),
}


def counseling_page(lang):
    pass_name = item(PASS, lang)
    assert TC["town_counseling_currency_item"] == CRYSTAL and "{0}" in plain("ui_counseling_by_currency_popup_desc") and "Crystals" in plain("ui_counseling_by_currency_popup_desc")
    assert "1 Communication Pass" in plain("ui_counseling_confirm_popup_desc") and plain(f"item@name@{PASS}") == "Communication Pass"
    title = LC["title"][lang]
    body = [f"## {LC['cost'][lang]}", ""] + table([L["item"][lang], L["value"][lang]],
                                                  [[LC["cost_pass"][lang], f"{pass_name} ×1"],
                                                   [LC["cost_alt"][lang].format(p=pass_name), f"{item(CRYSTAL, lang)} ×{TC['town_counseling_currency_cost']}"]])
    body += ["", f"## {LC['stab'][lang]}", ""] + table([LC["stab_h"][lang], L["exp"][lang]], [[s, e] for s, e in STABILITY])
    rewards = {(r["reward_link_item_id"], r["reward_item_count"]) for r in CA.values()}
    assert len(rewards) == 1
    ri, rc = rewards.pop()
    recs = {}
    for k, r in sorted(CA.items(), key=lambda kv: int(kv[0].split("_")[1])):
        recs.setdefault(k.split("_")[0], []).append(name(r["title"], lang))
    assert set(recs) <= set(RELEASED), "counseling_archive names an unreleased combatant"
    sets = T.rows("counseling_archive_set@counseling_archive_set.db")
    assert {r["link_char_base_id"] for r in sets.values()} == set(recs)
    for r in sets.values():
        assert set(ints(r["link_counseling_archive_id"])) == {k for k in CA if k.startswith(r["link_char_base_id"] + "_")}
    (count, reward, amount), = {(len(ints(r["link_counseling_archive_id"])), r["reward_link_item_id"], r["reward_item_count"]) for r in sets.values()}
    per_set = L5("Set of {} records for one combatant", "集齊同一戰鬥員的 {} 筆紀錄", "集齐同一战斗员的 {} 条记录",
                 "戦闘員 1 人の記録 {} 件のコンプリート", "전투원 한 명의 기록 {}개 수집")[lang].format(count)
    body += ["", f"## {LC['records'][lang]}", ""] + table([L["item"][lang], L["reward"][lang]], [
        [LC["rec_reward"][lang], f"{item(ri, lang)} ×{rc}"],
        [per_set, f"{item(reward, lang)} ×{amount}"]]) + [""]
    body += table([L["combatant"][lang], LC["records"][lang]], [[combatant(c, lang), sep(lang).join(recs[c])] for c in by_cid(recs)]) + [""]
    srcs = [src("counseling_result, counseling_archive, counseling_archive_set, town_constant_meta"), text_src(lang), BW_SOURCE, BW_ROSTER]
    aliases = [LC["title"][l2] for l2 in LANGS] + [word("tt_outgame@title@ref@town_04", l2, "治疗中心") for l2 in LANGS] + ["Psychotherapy", "精神治療", "Epione"]
    return page(title, LC["desc"][lang], LC["caveat"][lang], srcs, aliases, body[:-1], lang)


# ---- Research Facility ----

TR = T.rows("town_research@town_research.db")
TRL = T.rows("town_research_node_level@town_research_node_level.db")
TI = T.rows("town_indicator@town_indicator.db")
TIM = T.rows("town_indicator@town_indicator_minmax.db")
ASK = T.rows("account_skill@account_skill.db")
PLACE = T.rows("town_map_bone@town_place.db")
SHOP = T.rows("town_shop_product@shop_product.db")
BAL = T.rows("town_policy@town_policy_option_balance.db")
POL_GRADES = ["common", "rare", "legend", "unique"]
INDICES = ["happiness", "politics", "population", "tourist"]


def ranks(nid):
    return sorted((r for r in TRL.values() if r["link_town_research_id"] == nid), key=lambda r: int(r["node_level"]))


assert len(TR) == 51 and len(TRL) == 169, f"research nodes changed: {len(TR)} nodes, {len(TRL)} ranks"
assert {r["need_link_item_id"] for r in TRL.values()} == {NOTES}
assert sorted(int(r["node_level"]) for nid in TR for r in ranks(nid)[:1]) == [1] * len(TR)
# Effects whose value is a level of a town_indicator row: level = the row's starting level + the ranks researched.
LEVELED = {"POLICY_MAX__LEVEL": ("policy_count", "level_policy_count"), "POLICY_RECHARGE__LEVEL": ("policy_charge_time", "level_policy_charge_time"),
           "TOWN_VISIT_CHAR_MAX__LEVEL": ("visit_char_max", "level_visit_char_max")}


def level_values():
    """{(node, rank): value} for the leveled effects; nodes of one effect add up in the order of their prerequisites."""
    out = {}
    for eff, (row, mm) in LEVELED.items():
        nodes = sorted({r["link_town_research_id"] for r in TRL.values() if r["town_research_eff"] == eff}, key=lambda n: int(TR[n]["unlock_node_level_count"]))
        base = int(TIM[mm]["init"])
        for nid in nodes:
            for r in ranks(nid):
                lv = base + int(ints(r["opt_1"])[0])
                out[(nid, r["node_level"])] = TI[row][f"level_{lv}"]
            base = lv
        assert base == int(TIM[mm]["max"]), (eff, base)
    # The client writes the values of node 151 into its text: check them.
    for r in ranks("151"):
        m = re.search(r"to (\d+) minute", plain(r["desc"]))
        assert m and m.group(1) == out[("151", r["node_level"])], ("151", r["node_level"])
    return out


LEVEL_VALUES = level_values()

LR = {
    "title": None,  # client tt_outgame@title@ref@town_07
    "desc": L5("Ark City's Research Facility has {n} nodes with {r} ranks in all, each rank bought with {i}.",
               "方舟都市的研究設施共有 {n} 個節點、{r} 個階級，每個階級以{i}解鎖。",
               "方舟都市的研究设施共有 {n} 个节点、{r} 个阶级，每个阶级以 {i} 解锁。",
               "箱舟都市の研究施設にはノード {n} 個、ランク計 {r} 個があり、ランクごとに{i}で解放する。",
               "방주도시 연구 시설에는 노드 {n}개, 랭크 총 {r}개가 있으며 랭크마다 {i}로 해금한다."),
    "caveat": L5("A node requires the total rank count shown and any listed prerequisite nodes.",
                 "開放節點需達到指定的累計研究階級數，如有前置節點也須先完成。",
                 "开放节点需达到指定的累计研究阶级数，如有前置节点也须先完成。",
                 "前提ノードがあれば先に研究し、研究済みランクの合計が記載の数に達すると開く。",
                 "선행 노드가 있다면 먼저 연구하고, 연구한 랭크의 합계가 표시된 수에 이르면 열린다."),
    "node": L5("Node", "節點", "节点", "ノード", "노드"),
    "ranks": L5("Ranks", "階級", "阶级", "ランク", "랭크"),
    "cost": L5("{0} per rank", "每階級{0}", "每阶级{0}", "ランクごとの{0}", "랭크당 {0}"),
    "needs": L5("Ranks researched to open", "開放所需已研究階級", "开放所需已研究阶级", "開放に必要な研究ランク", "개방에 필요한 연구 랭크"),
    "after": L5("After", "前置節點", "前置节点", "前提ノード", "선행 노드"),
    "effect": L5("Effect by rank", "各階級效果", "各阶级效果", "ランク別の効果", "랭크별 효과"),
    "total": L5("Notes for all ranks", "全部階級所需筆記", "全部阶级所需笔记", "全ランクのノート", "전체 랭크 노트"),
}
EFF = {
    "UNLOCK_FIRST_SKILL__ID": L5("Unlocks {0}", "解鎖{0}", "解锁{0}", "{0}を解放", "{0} 해금"),
    "POLICY_MAX__LEVEL": L5("Policy slots: {0}", "政策欄位：{0}", "政策栏位：{0}", "政策枠：{0}", "정책 슬롯: {0}"),
    "POLICY_RECHARGE__LEVEL": L5("New policy every {0} min", "每 {0} 分鐘產生新政策", "每 {0} 分钟产生新政策", "新しい政策まで {0} 分", "새 정책까지 {0}분"),
    "TOWN_VISIT_CHAR_MAX__LEVEL": L5("Combatants appearing for Excursions: {0}", "可外出的戰鬥員：{0} 名", "可外出的战斗员：{0} 名", "お出かけに現れる戦闘員：{0} 人", "외출에 나오는 전투원: {0}명"),
    "AREA_FRIENDSHIP__NUM_ID": L5("Excursion Affinity EXP +{0}", "外出好感度經驗 +{0}", "外出好感度经验 +{0}", "お出かけの好感度経験値 +{0}", "외출 호감도 경험치 +{0}"),
    "GIFT_FRIENDSHIP__NUM": L5("Gift Affinity EXP +{0}", "禮物好感度經驗 +{0}", "礼物好感度经验 +{0}", "プレゼントの好感度経験値 +{0}", "선물 호감도 경험치 +{0}"),
    "PSYCHOSIS_RECOVER_ADD_FRIENDSHIP__NUM": L5("Affinity EXP for recovering through Psychotherapy +{0}", "經精神治療康復的好感度經驗 +{0}", "经精神治疗康复的好感度经验 +{0}", "精神治療で回復したときの好感度経験値 +{0}", "정신 치료로 회복할 때 호감도 경험치 +{0}"),
    "POLICY_ADD_FRIENDSHIP__NUM": L5("Affinity EXP for the combatant proposing an approved policy +{0}", "提案政策獲批准的戰鬥員好感度經驗 +{0}", "提案政策获批准的战斗员好感度经验 +{0}", "承認した政策を提案した戦闘員の好感度経験値 +{0}", "승인한 정책을 제안한 전투원 호감도 경험치 +{0}"),
    "POLICY_RATIO__GRADE_NUM": L5("{1} policy chance +{0}%", "{1}政策出現機率 +{0}%", "{1}政策出现概率 +{0}%", "{1}政策の出現確率 +{0}%", "{1} 정책 등장 확률 +{0}%"),
    "CALAMITY_INDICATOR_PENALTY__INDICATOR_NUM": L5("Smaller index loss in a Calamity: {0}", "災難時指數減少量降低：{0}", "灾难时指数减少量降低：{0}", "災害時の指数減少を軽減：{0}", "재난 시 지수 감소 완화: {0}"),
    "FIRST_SKILL_MATERIAL_MAX__NUM": L5("Daily {1} recharge +{0}", "每日{1}補充 +{0}", "每日{1}补充 +{0}", "{1}の毎日のチャージ +{0}", "{1} 일일 충전 +{0}"),
    "UNLOCK_TOWN_PLACE__ID": L5("Opens the Excursion place {0}", "開放外出地點{0}", "开放外出地点{0}", "お出かけ先{0}を開放", "외출 장소 {0} 개방"),
    "TOWN_VISIT_RANDOM_REWARD__RATIO_ID_COUNT": L5("{0}% chance of extra {1} on an Excursion ({2})", "外出時 {0}% 機率額外獲得{1}（{2}）", "外出时 {0}% 概率额外获得{1}（{2}）", "お出かけで {0}% の確率で{1}を追加獲得（{2}）", "외출 시 {0}% 확률로 {1} 추가 획득({2})"),
    "VISIT_TICKET_MAX__NUM": L5("{1} limit +{0}", "{1}持有上限 +{0}", "{1}持有上限 +{0}", "{1}の所持上限 +{0}", "{1} 보유 상한 +{0}"),
    "STAMINA_MAX__NUM": L5("{1} storage limit +{0}", "{1}儲存上限 +{0}", "{1}储存上限 +{0}", "{1}の保存上限 +{0}", "{1} 저장 상한 +{0}"),
    "PSYCHOSIS_RECOVER_COST__NUM": L5("{1} cost of Memory Erasure −{0}%", "消除記憶的{1}消耗 −{0}%", "消除记忆的{1}消耗 −{0}%", "記憶消去の{1}消費 −{0}%", "기억 소거 {1} 소모 −{0}%"),
    "MANUFACTURE_COST__NUM": L5("{1} cost of merging and dismantling materials −{0}%", "材料合成與分解的{1}消耗 −{0}%", "材料合成与分解的{1}消耗 −{0}%", "素材の合成・分解の{1}消費 −{0}%", "재료 합성·분해 {1} 소모 −{0}%"),
    "REINFORCE_PIECE_COST__NUM": L5("{1} cost of Memory Fragment enhancement −{0}%", "記憶碎片強化的{1}消耗 −{0}%", "记忆碎片强化的{1}消耗 −{0}%", "記憶の欠片強化の{1}消費 −{0}%", "기억의 조각 강화 {1} 소모 −{0}%"),
    "TOWN_SHOP_PRODUCT_UNLOCK": L5("Ark City shop items added: {0}", "方舟都市商店新增商品：{0} 項", "方舟都市商店新增商品：{0} 项", "箱舟都市のショップに追加される商品：{0} 種", "방주도시 상점 추가 상품: {0}종"),
    "TOWN_POLICY_OPTION_BALANCE": L5("{1} from policies +{0}", "政策獲得的{1} +{0}", "政策获得的{1} +{0}", "政策で得る{1} +{0}", "정책으로 얻는 {1} +{0}"),
}
# Words for Simplified Chinese pages where the client has none: the site's own.
CN = {"index": {"happiness": "幸福度", "politics": "行政指数", "population": "经济活动", "tourist": "治安指数"}}


def index_name(i, lang):
    return CN["index"][i] if LANGS[lang][1] is None else name(f"town_indicator_{i}", lang)


def grade_name(g, lang):
    return {"common": "三级", "rare": "二级", "legend": "一级", "unique": "特级"}[g] if LANGS[lang][1] is None else name(f"ui_policy_grade_{g}", lang)


def effect(r, lang):
    e, o1, o2, o3 = r["town_research_eff"], ints(r["opt_1"]), ints(r["opt_2"]), ints(r["opt_3"])
    f = EFF[e][lang]
    if e == "UNLOCK_FIRST_SKILL__ID":
        sk = ints(r["opt_1_multiple_link"])[0]
        assert ASK[sk]["link_town_research_node_level_id"] == r["id"], r["id"]
        return f.format(name(ASK[sk]["name"], lang))
    if e in LEVELED:
        return f.format(LEVEL_VALUES[(r["link_town_research_id"], r["node_level"])])
    if e == "UNLOCK_TOWN_PLACE__ID":
        pl = ints(r["opt_1_multiple_link"])[0]
        assert PLACE[pl]["link_town_research_id"] == r["link_town_research_id"], r["id"]
        return f.format(name(PLACE[pl]["name"], lang))
    if e == "POLICY_RATIO__GRADE_NUM":
        return f.format(o2[0], grade_name(o1[0], lang))
    if e == "CALAMITY_INDICATOR_PENALTY__INDICATOR_NUM":
        return sep(lang).join(f"{index_name(i, lang)} {v}" for i, v in zip(o1, o2))
    if e == "FIRST_SKILL_MATERIAL_MAX__NUM":
        return f.format(o1[0], item(CLOCK, lang))
    if e == "TOWN_VISIT_RANDOM_REWARD__RATIO_ID_COUNT":
        assert set(ints(r["opt_2_multiple_link"])) == {UNIT}, r["id"]
        return f.format(o1[0], item(UNIT, lang), " / ".join(o3))
    if e == "VISIT_TICKET_MAX__NUM":
        return f.format(o1[0], item(PASS, lang))
    if e == "STAMINA_MAX__NUM":
        return f.format(o1[0], item(AETHER, lang))
    if e in ("PSYCHOSIS_RECOVER_COST__NUM", "MANUFACTURE_COST__NUM", "REINFORCE_PIECE_COST__NUM"):
        return f.format(o1[0], item(UNIT, lang))
    if e == "TOWN_SHOP_PRODUCT_UNLOCK":
        n = sum(1 for p in SHOP.values() if p["link_unlock_condition_state_id"] == f"town_research_{r['id']}")
        ids = {"144_1": ["3100002", "3100022"], "148_1": ["3200002"], "152_1": ["3210001"]}[r["id"]]
        assert len(ids) == n
        labels = re.findall(r"<color_orange>(.+?)</>", tx(lang)[r["desc"]])
        assert labels == [name("item@name@" + i, lang) for i in ids], labels
        return f.format(n) + " · " + sep(lang).join(item(i, lang) for i in ids)
    if e == "TOWN_POLICY_OPTION_BALANCE":
        rows = [b for b in BAL.values() if b["link_town_research_id"] == f"[{r['link_town_research_id']}]"]
        lv = int(r["node_level"])
        steps = {int(b[f"level_{lv}"]) - int(b["level_0"]) for b in rows}
        assert len(steps) == 1, r["id"]
        assert rows and all(b["id"].startswith("balance_add_2000031_") for b in rows)
        return f.format(steps.pop(), item("2000031", lang))
    if e in ("AREA_FRIENDSHIP__NUM_ID", "GIFT_FRIENDSHIP__NUM", "PSYCHOSIS_RECOVER_ADD_FRIENDSHIP__NUM", "POLICY_ADD_FRIENDSHIP__NUM"):
        if e == "AREA_FRIENDSHIP__NUM_ID":
            assert o2 == ["all"], r["id"]
        return f.format(o1[0])
    raise SystemExit(f"bonds: research effect {e} has no label")


def check_research_text():
    """Where the client's node text has its values written in, they must equal the table's."""
    for r in TRL.values():
        t = plain(r["desc"])
        if "{" in t or r["town_research_eff"] not in ("PSYCHOSIS_RECOVER_COST__NUM", "MANUFACTURE_COST__NUM", "REINFORCE_PIECE_COST__NUM", "STAMINA_MAX__NUM", "VISIT_TICKET_MAX__NUM"):
            continue
        assert re.findall(r"\d+", t) == ints(r["opt_1"]), (r["id"], t)


check_research_text()


def compact(effs):
    """Rank texts that differ only in their numbers, written once with the numbers joined: "Slots: 4 / 5 / 6"."""
    parts = [re.split(r"(\d+(?:\.\d+)?)", e) for e in effs]
    shape = {tuple(p[0::2]) for p in parts}
    if len(shape) != 1:
        return " / ".join(effs)
    n = len(parts[0])
    cols = [[p[i] for p in parts] for i in range(1, n, 2)]
    vary = [i for i, c in enumerate(cols) if len(set(c)) > 1]
    if len(vary) != 1:
        return " / ".join(effs)
    out = []
    for i, txt in enumerate(parts[0][0::2]):
        out.append(txt)
        if i < len(cols):
            out.append(" / ".join(cols[i]) if i in vary else cols[i][0])
    return "".join(out)


def research_label(nid, lang):
    label = name(ranks(nid)[0]["title"], lang)
    # Short shop labels distinguish the facility from a combatant of the same name.
    if nid in ("144", "148", "152"):
        owner = L5("Nono's ", "諾諾", "Nono's ", "ノノ", "노노")[lang]
        assert label.startswith(owner)
        return label.removeprefix(owner)
    duplicates = [k for k in TR if name(ranks(k)[0]["title"], lang) == label]
    if len(duplicates) == 1:
        return label
    level = TR[nid]["unlock_node_level_count"]
    assert len({TR[k]["unlock_node_level_count"] for k in duplicates}) == len(duplicates)
    return label + L5(" ({} ranks required)", "（需 {} 階）", "（需 {} 阶）", "（必要ランク数{}）", " (필요 랭크 {})")[lang].format(level)


def research_page(lang):
    title = word("tt_outgame@title@ref@town_07", lang, "研究设施")
    notes = item(NOTES, lang)
    order = sorted(TR, key=lambda n: (int(TR[n]["unlock_node_level_count"]), [int(x) for x in TR[n]["research_node_coordinate"].strip("[]").split(",")]))
    rows, total = [], 0
    for nid in order:
        rk = ranks(nid)
        costs = sorted({r["need_item_count"] for r in rk})
        total += sum(int(r["need_item_count"]) for r in rk)
        effs = [effect(r, lang) for r in rk]
        if rk[0]["town_research_eff"] == "CALAMITY_INDICATOR_PENALTY__INDICATOR_NUM":
            effs = [EFF["CALAMITY_INDICATOR_PENALTY__INDICATOR_NUM"][lang].format(compact(effs))]
        assert len(costs) == 1, nid
        nm = research_label(nid, lang)
        prev = sep(lang).join(research_label(p, lang) for p in ints(TR[nid]["prev_link_town_research_id"]))
        rows.append([nm, len(rk), "/".join(costs), TR[nid]["unlock_node_level_count"], prev, compact(effs) if len(set(effs)) > 1 else effs[0]])
    head = [LR["node"][lang], LR["ranks"][lang], LR["cost"][lang].format(notes), LR["needs"][lang], LR["after"][lang], LR["effect"][lang]]
    body = [f"## {LR['total'][lang]} · {total}", ""]
    for low in range(0, max(int(r[3]) for r in rows) + 1, 60):
        group = [r for r in rows if low <= int(r[3]) < low + 60]
        if group:
            body += [f"### {LR['needs'][lang]} · {group[0][3]}–{group[-1][3]}", ""] + table(head, group) + [""]
    desc = LR["desc"][lang].format(n=len(TR), r=len(TRL), i=notes)
    srcs = [src("town_research, town_research_node_level, town_indicator, account_skill, town_place, shop_product (town_shop_product), town_policy_option_balance"), text_src(lang), BW_SOURCE]
    aliases = [word("tt_outgame@title@ref@town_07", l2, "研究设施") for l2 in LANGS] + ["Research", "研究所"]
    return page(title, desc, LR["caveat"][lang], srcs, aliases, body[:-1], lang)


# ---- Ark City ----

POL = T.rows("town_policy@town_policy.db")
CAL = T.rows("town_policy_calamity@town_policy_calamity.db")
LK = {
    "title": None,  # client tt_outgame@title@ref@town_01
    "desc": L5("Ark City, on the SS Nightmare, is where the Captain takes combatants on Excursions and approves policies.",
               "方舟都市是夢境號上的都市，艦長在此帶戰鬥員外出並批准政策。",
               "方舟都市是梦境号上的都市，舰长在此带战斗员外出并批准政策。",
               "箱舟都市はナイトメア号の都市で、艦長が戦闘員とお出かけし、政策を承認する。",
               "방주도시는 나이트메어호의 도시로, 함장이 전투원과 외출하고 정책을 승인한다."),
    "caveat": L5("Places beyond the first of each area open through the Research Facility.",
                 "各區域第一個以外的地點需透過研究設施開放。",
                 "各区域第一个以外的地点需通过研究设施开放。",
                 "各エリアの最初の場所以外は研究施設で開放する。",
                 "각 구역의 첫 장소 외에는 연구 시설에서 개방한다."),
    "areas": L5("Areas and places", "區域與地點", "区域与地点", "エリアと場所", "구역과 장소"),
    "area": L5("Area", "區域", "区域", "エリア", "구역"),
    "places": L5("Places", "地點", "地点", "場所", "장소"),
    "gifts": L5("Excursion rewards", "外出獎勵", "外出奖励", "お出かけ報酬", "외출 보상"),
    "produce": L5("Area production", "區域生產", "区域生产", "エリア生産", "구역 생산"),
    "open": L5("open from the start", "一開始即開放", "一开始即开放", "最初から開放", "처음부터 개방"),
    "excursion": None,  # client tt_outgame@title@ref@town_09
    "ok": L5("Affinity EXP on success", "成功時的好感度經驗", "成功时的好感度经验", "成功時の好感度経験値", "성공 시 호감도 경험치"),
    "fail": L5("Affinity EXP on failure", "失敗時的好感度經驗", "失败时的好感度经验", "失敗時の好感度経験値", "실패 시 호감도 경험치"),
    "passes": L5("{0} held at most", "{0}持有上限", "{0}持有上限", "{0}の所持上限", "{0} 보유 상한"),
    "appear": L5("Combatants appearing", "出現的戰鬥員", "出现的战斗员", "現れる戦闘員", "나오는 전투원"),
    "guide": L5("Confirm all Excursions in one combatant’s Collection", "在圖鑑確認一名戰鬥員的全部外出", "在图鉴确认一名战斗员的全部外出", "戦闘員 1 人のお出かけを図鑑ですべて確認", "전투원 1명의 모든 외출을 도감에서 확인"),
    "policies": L5("Policies", "政策", "政策", "政策", "정책"),
    "grade": L5("Grade", "等級", "等级", "等級", "등급"),
    "share": L5("Base share at Administrative Index level {0}", "行政指數 {0} 級時的基礎比例", "行政指数 {0} 级时的基础比例", "行政指数レベル {0} の基本割合", "행정 지수 {0}레벨 기본 비율"),
    "slots": L5("Policy slots", "政策欄位", "政策栏位", "政策枠", "정책 슬롯"),
    "charge": L5("Minutes per new policy", "產生新政策所需分鐘", "产生新政策所需分钟", "新しい政策までの分", "새 정책까지 분"),
    "start_max": L5("{0} at start, {1} with research", "初始 {0}，研究後 {1}", "初始 {0}，研究后 {1}", "最初 {0}、研究で {1}", "처음 {0}, 연구 후 {1}"),
    "calamity": None,  # client tt_outgame@title@ref@town_13
    "cal": L5("Calamity", "災難", "灾难", "災害", "재난"),
    "days": L5("Days", "天數", "天数", "日数", "일수"),
    "goals": L5("Objectives: keep at or above", "目標：維持在以下數值以上", "目标：维持在以下数值以上", "目標：次の数値以上を維持", "목표: 이상 유지"),
    "store": L5("Hours stored at most", "最多儲存時數", "最多储存时数", "最大保存時間", "최대 저장 시간"),
    "yield": L5("Yields", "產出", "产出", "獲得物", "획득물"),
    "upto": L5("{0} at the start, up to {1}", "初始 {0}，最多 {1}", "初始 {0}，最多 {1}", "最初 {0}、最大 {1}", "처음 {0}, 최대 {1}"),
}
AREAS = ["area_admin", "area_resort", "area_commercial", "area_academy"]
TAX = {"area_admin": "town_tax_admin", "area_resort": "town_tax_resort", "area_commercial": "town_tax_commercial", "area_academy": "town_tax_academy"}
LOCKED = set(ints(TC["town_place_lock_init_id"]))


def ark_page(lang):
    title = word("tt_outgame@title@ref@town_01", lang, "方舟都市")
    rnode = lambda nid: research_label(nid, lang)
    rows = []
    for a in AREAS:
        cells = []
        for p in ints(AREA[a]["link_town_place_id"]):
            rid = PLACE[p]["link_town_research_id"]
            assert (rid == "-1") == (p not in LOCKED), p
            cells.append(f"{name(PLACE[p]['name'], lang)} ({LK['open'][lang] if rid == '-1' else rnode(rid)})")
        rows.append([area_name(a, lang), "<br>".join(cells)])
    body = [f"## {LK['areas'][lang]}", ""] + table([LK["area"][lang], LK["places"][lang]], rows)
    # Excursion
    exc = word("tt_outgame@title@ref@town_09", lang, "外出")
    vcm = TI["visit_char_max"]
    gb = {(r["reward_link_item_id"], r["reward_count"]) for r in GB.values()}
    assert len(gb) == 1 and {r["link_char_base_id"] for r in GB.values()} <= set(RELEASED)
    gi, gc = gb.pop()
    base = int(TC["town_visit_ticket_max"])
    extra = sum(int(ints(r["opt_1"])[0]) for r in TRL.values() if r["town_research_eff"] == "VISIT_TICKET_MAX__NUM")
    vlo, vhi = vcm[f"level_{TIM['level_visit_char_max']['init']}"], vcm[f"level_{TIM['level_visit_char_max']['max']}"]
    body += ["", f"## {exc}", ""] + table([L["item"][lang], L["value"][lang]], [
        [LK["ok"][lang], VISIT_OK], [LK["fail"][lang], VISIT_FAIL],
        [LK["passes"][lang].format(item(PASS, lang)), LK["start_max"][lang].format(base, base + extra)],
        [LK["appear"][lang], LK["start_max"][lang].format(vlo, vhi)],
        [LK["guide"][lang], f"{item(gi, lang)} ×{gc}"]])
    rows = []
    for a in AREAS:
        key = AREA[a]["link_town_area_reward_key"]
        rw = [AR[k] for k in sorted(AR, key=lambda k: int(k.rsplit("_", 1)[1])) if k.startswith(key + "_")]
        rows.append([area_name(a, lang), sep(lang).join(item(r["link_item_id"], lang) + (f" ×{r['count']}" if r["count"] != "1" else "") for r in rw)])
    body += ["", f"### {LK['gifts'][lang]}", ""] + table([LK["area"][lang], L["reward"][lang]], rows)
    # Production
    mt = TI["tax_max_time"]
    mlo, mhi = TIM["level_tax_max_time"]["init"], TIM["level_tax_max_time"]["max"]
    # The client's node texts 15_2-15_5 give the last four storage times in hours.
    hours = [re.search(r"(\d+) hours", plain(f"town_research_node_level@desc@15_{i}")).group(1) for i in range(2, 6)]
    assert hours == [mt[f"level_{int(mhi) - 3 + i}"] for i in range(4)], hours
    prod = word("tt_outgame@title@ref@town_08", lang, "区域生产奖励")
    body += ["", f"## {prod}", ""] + table([LK["area"][lang], LK["yield"][lang]], [[area_name(a, lang), item(TC[TAX[a]], lang)] for a in AREAS])
    body += ["", f"{LK['store'][lang]}: {LK['upto'][lang].format(mt['level_' + mlo], mt['level_' + mhi])}", ""]
    # Policies
    pol = word("tt_outgame@title@ref@town_03", lang, "政策")
    assert {r["policy_grade"] for r in POL.values()} == set(POL_GRADES)
    shares = {}
    for lv in range(1, 21):
        sh = tuple(TI[f"politics_policy_{g}_ratio"][f"level_{lv}"] for g in POL_GRADES)
        assert sum(float(x) for x in sh) == 100, lv
        shares.setdefault(sh, []).append(lv)
    heads = [LK["grade"][lang]] + [LK["share"][lang].format(f"{lv[0]}–{lv[-1]}") for lv in shares.values()]
    rows = [[grade_name(g, lang)] + [PCT(sh[i]) for sh in shares] for i, g in enumerate(POL_GRADES)]
    pc, ct = TI["policy_count"], TI["policy_charge_time"]
    pcm, ctm = TIM["level_policy_count"], TIM["level_policy_charge_time"]
    body += ["", f"## {pol}", ""] + table(heads, rows)
    body += [""] + table([L["item"][lang], L["value"][lang]], [
        [LK["slots"][lang], LK["start_max"][lang].format(pc["level_" + pcm["init"]], pc["level_" + pcm["max"]])],
        [LK["charge"][lang], LK["start_max"][lang].format(ct["level_" + ctm["init"]], ct["level_" + ctm["max"]])]])
    # Calamities
    assert "Retain {0} {1} or higher" == plain("ui_policy_project_objective")
    calt = word("tt_outgame@title@ref@town_13", lang, "灾难应对计划")
    rows = []
    for k in sorted(CAL, key=lambda k: int(k.split("_")[1])):
        r = CAL[k]
        goals = sep(lang).join(f"{index_name(i, lang)} {r[i]}" for i in INDICES if r[i] != "-1")
        rows.append([name(r["title"], lang), grade_name(r["grade"], lang), r["day_count"], goals])
    body += ["", f"## {calt}", ""] + table([LK["cal"][lang], LK["grade"][lang], LK["days"][lang], LK["goals"][lang]], rows) + [""]
    srcs = [src("unlock, story_map, story_map(story), town_research_node_level, town_place, town_area, town_area_reward, town_normal_visit, town_guidebook_reward, town_indicator, town_policy, town_policy_calamity, town_constant_meta"), text_src(lang), BW_SOURCE]
    aliases = [word("tt_outgame@title@ref@town_01", l2, "方舟都市") for l2 in LANGS] + ["Ark City", "Excursion", "外出", "お出かけ", "외출"]
    body += ["", "## " + L5("Unlock", "解鎖條件", "解锁条件", "解放条件", "해금 조건")[lang], "", story_gate("unlock_town", lang), ""]
    return page(title, LK["desc"][lang], LK["caveat"][lang], srcs, aliases, body[:-1], lang)


# ---- Facilities ----

CAT = T.rows("cafe@cafe_cat.db")
FOOD = T.rows("restaurant@restaurant.db")
SCS = T.rows("stagecs@stagecs.db")
LIMIT = T.rows("item_amount_limit@item_amount_limit.db")
RECHARGE = T.rows("currency_item_recharge@currency_item_recharge.db")
FD = T.rows("town_facilities_define@town_facilities_define.db")
LD = {
    "title": L5("Cafe and Diner", "咖啡廳與食堂", "咖啡厅与食堂", "カフェと食堂", "카페와 식당"),
    "desc": L5("The Garden Cafe recharges Aether once a day; the Starshine Diner sells {n} dishes that buff combatants in Chaos.",
               "方舟都市的庭院咖啡廳每天可補充一次埃忒耳，星光食堂販售 {n} 道在卡厄思中強化戰鬥員的料理。",
               "方舟都市的庭院咖啡厅每天可补充一次埃忒耳，星光食堂贩售 {n} 道在卡厄思中强化战斗员的料理。",
               "箱舟都市の庭園カフェは 1 日 1 回エーテルを補充し、星明かり食堂はカオスで戦闘員を強化する料理 {n} 品を出す。",
               "방주도시의 정원 카페는 하루 한 번 에테르를 충전하고, 별빛 식당은 카오스에서 전투원을 강화하는 요리 {n}종을 판다."),
    "caveat": L5("One dish is active at a time: a new order replaces the effect of the previous one.",
                 "同一時間只有一道料理生效：點新料理會取代前一道的效果。",
                 "同一时间只有一道料理生效：点新料理会取代前一道的效果。",
                 "有効な料理は 1 品だけで、新しく注文すると前の料理の効果は消える。",
                 "효과는 요리 하나만 유지되며, 새로 주문하면 이전 요리의 효과가 사라진다."),
    "drink": L5("Drinks per day", "每日飲品", "每日饮品", "1 日のドリンク", "하루 음료"),
    "eatin": L5("For Here", "內用", "内用", "店内", "매장"),
    "eatin_v": L5("recharges {0} at once", "立即補充{0}", "立即补充{0}", "{0}をすぐ補充", "{0} 즉시 충전"),
    "takeout": L5("To Go", "外帶", "外带", "持ち帰り", "포장"),
    "takeout_v": L5("{0} (restores {2} {3}), up to {1} held", "{0}（補充 {2} {3}），最多持有 {1} 個", "{0}（补充 {2} {3}），最多持有 {1} 个", "{0}（{3} {2} 回復）、最大 {1} 個所持", "{0}({3} {2} 회복), 최대 {1}개 보유"),
    "cats": L5("Cats", "貓咪", "猫咪", "猫", "고양이"),
    "gratitude": L5("Successful petting", "撫摸貓咪成功", "抚摸猫咪成功", "猫をなでて成功したとき", "고양이 쓰다듬기 성공"),
    "gratitude_v": L5("{0}: stage reward items +{1}%, once per run", "{0}：關卡獎勵道具 +{1}%，每次探索一次", "{0}：关卡奖励道具 +{1}%，每次探索一次", "{0}：ステージの報酬アイテム +{1}%、1 回の探索で 1 度", "{0}: 스테이지 보상 아이템 +{1}%, 탐사당 1회"),
    "dish": L5("Dish", "料理", "料理", "料理", "요리"),
    "price": L5("Price", "價格", "价格", "価格", "가격"),
    "effect": L5("Effect on all combatants", "對全體戰鬥員的效果", "对全体战斗员的效果", "全戦闘員への効果", "전체 전투원 효과"),
    "uses": L5("Chaos entries", "進入卡厄思次數", "进入卡厄思次数", "カオス突入回数", "카오스 진입 횟수"),
    "dmg": L5("{0} damage", "{0}傷害", "{0}伤害", "{0}ダメージ", "{0} 피해"),
}
# Words the client's dish texts use, and the stat each names. The texts are not shown; their numbers are.
FOOD_STATS = [("Critical Damage", "stat_cri_dmg_rate", "暴击伤害"), ("Health", "stat_hp", "生命值"), ("HP", "stat_hp", "生命值"),
              ("Defense", "stat_def", "防御力"), ("Attack", "stat_atk", "攻击力"),
              ("Passion Attribute", "ego_love", "热情"), ("Instinct Attribute", "ego_instinct", "本能")]


def food_effect(fid):
    """[(stat key, percent)] read from the English dish text, checked: every scs of the dish gives the same text,
    and each other language's text has the same percentages."""
    ids = ints(FOOD[fid]["link_stagecs_id"])
    descs = {SCS[i]["desc"] for i in ids}
    assert len(descs) == 1, fid
    key = descs.pop()
    t = plain(key)
    out = []
    for part in re.split(r",\s*| and ", t):
        m = re.search(r"(\d+)%", part)
        stat = next(((k, cn) for w, k, cn in FOOD_STATS if re.search(rf"\b{w}\b", part, re.I)), None)
        if m or stat:
            assert m and stat, (fid, part)
            out.append((stat, int(m.group(1))))
    assert out, fid
    want = sorted(v for _, v in out)
    for l2 in ("zht", "ja", "ko"):
        assert sorted(int(x) for x in re.findall(r"(\d+)\s*%", plain(key, l2))) == want, (fid, l2)
    return out


def facilities_page(lang):
    cafe, diner = word("tt_outgame@title@ref@town_11", lang, "庭院咖啡厅"), word("tt_outgame@title@ref@town_12", lang, "星光食堂")
    assert name(FD["1"]["name"], "en") == plain("tt_outgame@title@ref@town_11") and FD["1"]["open"] == "yes"
    # Help: "order one drink a day"; To Go: "You can hold up to 4 at a time" (checked against item_amount_limit of the to-go item).
    assert "one drink a day" in plain("tt_outgame@desc@014")
    hold = re.search(r"up to (\d+) at a time", plain("ui_facilities_cafe_coffee_takeout_desc")).group(1)
    meta = {key: row["value"] for key, row in T.rows("constant_metagame@constant_meta.db").items()}
    assert meta["eat_in_reward"] == AETHER
    to_go = meta["take_out_reward"]
    assert LIMIT[to_go]["amount_limit_count"] == hold
    restores, = [r["recharge_count"] for r in RECHARGE.values() if r["type"] == "ETHER" and r["recharge_type"] == "ITEM"
                 and r["recharge_link_item_id"] == AETHER and r["need_link_item_id"] == to_go]
    grat = re.search(r"increased by (\d+)% once per run", plain("ui_facilities_cafe_cat_reward_popup_desc_2")).group(1)
    cats = sep(lang).join(name(CAT[k]["cat_name"], lang) for k in sorted(CAT))
    body = [f"## {cafe}", ""] + table([L["item"][lang], L["value"][lang]], [
        [LD["drink"][lang], 1],
        [LD["eatin"][lang], LD["eatin_v"][lang].format(item(AETHER, lang) + " ×" + meta["eat_in_reward_count"])],
        [LD["takeout"][lang], LD["takeout_v"][lang].format(item(to_go, lang) + " ×" + meta["take_out_reward_count"], hold, restores, item(AETHER, lang))],
        [LD["cats"][lang], cats],
        [LD["gratitude"][lang], LD["gratitude_v"][lang].format(word("ui_facilities_cafe_cat_reward_popup_title", lang, "The Cat’s Gratitude"), grat)]])
    rows = []
    for fid in sorted(FOOD, key=lambda k: int(FOOD[k]["sort"])):
        f = FOOD[fid]
        effs = []
        for (k, cn), v in food_effect(fid):
            w = cn if LANGS[lang][1] is None else name(k, lang)
            effs.append((LD["dmg"][lang].format(w) if k.startswith("ego_") else w) + f" +{v}%")
        rows.append([name(f["name"], lang), f"{item(UNIT, lang)} ×{f['price']}", sep(lang).join(effs), f["buff_count"]])
    assert "{0} times" in plain("ui_facilities_restaurant_food_buff")
    scope = L5("Dish bonuses apply only in Chaos Mission, Chaos Manifestation and Codex.",
               "料理加成只適用於卡厄思任務、卡厄思顯現與法典。",
               "料理加成仅适用于卡厄思任务、卡厄思显现与法典。",
               "料理の効果はカオス任務、カオス具現化、コデックス限定。",
               "음식 효과는 카오스 임무, 카오스 구현, 코덱스에서만 적용된다.")
    body += ["", f"## {diner}", "", scope[lang], ""] + table([LD["dish"][lang], LD["price"][lang], LD["effect"][lang], LD["uses"][lang]], rows)
    body += [""]
    desc = LD["desc"][lang].format(n=len(FOOD))
    srcs = [src("constant_metagame, cafe_cat, restaurant, stagecs, item_amount_limit, currency_item_recharge, town_facilities_define"), text_src(lang), BW_SOURCE]
    aliases = [LD["title"][l2] for l2 in LANGS] + [word("tt_outgame@title@ref@town_11", l2, "庭院咖啡厅") for l2 in LANGS] + [word("tt_outgame@title@ref@town_12", l2, "星光食堂") for l2 in LANGS]
    return page(LD["title"][lang], desc, LD["caveat"][lang], srcs, aliases, body[:-1], lang)


# ---- Pages ----

PAGES = {
    "bonds": affinity_page,
    "bonds-gifts": gifts_page,
    "bonds-favorite-gifts": favorites_page,
    "bonds-counseling": counseling_page,
    "bonds-research": research_page,
    "bonds-ark-city": ark_page,
    "bonds-facilities": facilities_page,
}


def index_rows(lang):
    p = prefix(lang)
    facts = {
        "bonds-gifts": (LG["title"][lang], L5("{n} gifts", "{n} 種禮物", "{n} 种礼物", "{n} 種", "{n}종")[lang].format(n=len(GIFTS))),
        "bonds-favorite-gifts": (LF["title"][lang], L5("{n} combatants × {k}", "{n} 名戰鬥員 × {k}", "{n} 名战斗员 × {k}", "戦闘員 {n} 人 × {k}", "전투원 {n}명 × {k}")[lang].format(n=len(SETS), k=4)),
        "bonds-counseling": (LC["title"][lang], L5("{n} Counseling Records", "{n} 筆諮商紀錄", "{n} 笔咨询记录", "記録 {n} 件", "기록 {n}건")[lang].format(n=len(CA))),
        "bonds-research": (word("tt_outgame@title@ref@town_07", lang, "研究设施"), L5("{n} nodes, {r} ranks", "{n} 個節點、{r} 個階級", "{n} 个节点、{r} 个阶级", "ノード {n}、ランク {r}", "노드 {n}개, 랭크 {r}개")[lang].format(n=len(TR), r=len(TRL))),
        "bonds-ark-city": (word("tt_outgame@title@ref@town_01", lang, "方舟都市"), L5("{n} areas, {p} places", "{n} 個區域、{p} 個地點", "{n} 个区域、{p} 个地点", "エリア {n}、場所 {p}", "구역 {n}개, 장소 {p}개")[lang].format(n=len(AREAS), p=len(PLACE))),
        "bonds-facilities": (LD["title"][lang], L5("{n} dishes", "{n} 道料理", "{n} 道料理", "料理 {n} 品", "요리 {n}종")[lang].format(n=len(FOOD))),
    }
    assert set(facts) == set(PAGES) - {"bonds"}
    return [[f"[{facts[k][0]}]({p}/systems/{k}/)", facts[k][1]] for k in PAGES if k != "bonds"]


INDEX_TITLE = {lang: word("ui_text_friendship", lang, "好感度") for lang in LANGS}
INDEX_FACT = L5("40 levels, 20 gifts", "40 級、20 種禮物", "40 级、20 种礼物", "40レベル、プレゼント20種", "40레벨, 선물 20종")
INDEX_TABLES = "friendship_level, item_gift_material"
assert MAX_LEVEL == 40 and len(GIFTS) == 20


NAMES_ABOUT = ("The client's own strings that the bonds pages (pipeline/system_bonds.py) show, per client language, so that "
               "pipeline/check_prose.py reads them as game text. Written by pipeline/system_bonds.py; not edited by hand.")


def names_record():
    """{_about, names: [{en, zh-tw, ja, ko}]} for every client text key a page used; call after building the pages."""
    langs = {"en": "en", "zh-tw": "zht", "ja": "ja", "ko": "ko"}
    names = []
    for k in sorted(USED):
        row = {l: re.sub(r"<[^>]*>", "", T.text(tl)[k]).strip() for l, tl in langs.items() if T.text(tl).get(k)}
        names.append(row)
    return {"_about": NAMES_ABOUT, "build": PINS["build_number"], "names": names}


def main():
    for lang, (folder, _) in LANGS.items():
        d = (DOCS / folder if folder else DOCS) / "systems"
        d.mkdir(parents=True, exist_ok=True)
        for slug, f in PAGES.items():
            (d / f"{slug}.md").write_text(f(lang))
    (ROOT / "records" / "bonds-names.json").write_text(json.dumps(names_record(), ensure_ascii=False, indent=1) + "\n")
    print("wrote", len(PAGES), "bonds pages x", len(LANGS), "and records/bonds-names.json")


if __name__ == "__main__":
    main()
