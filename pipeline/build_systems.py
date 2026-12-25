"""Write the systems section (`systems/`) in every language from the decoded tables of the pinned build.

  python3 -I pipeline/build_systems.py

Pages: controls (controls.py), the damage formula (combat.py), leveling and promotions (growth.py), Memory Fragments (piece_option, piece_reinforce), Memory Fragment sets (piece_set_option, the
general sets `set_public_*`), rescue rates (gacha_pity, gacha_list, gacha_type) and Save Data points
(savedata_point_define). Numbers that the client's help text states are checked against the table
that holds them, and the build stops when they differ (AGENTS.md: help texts are not shown).
A field whose unit or meaning the tables do not state is not used (SOURCES.md lists them).
"""

from importlib import import_module
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_pages as B
import combat as COMBAT
import controls as CONTROLS
import growth as GROWTH
import tables as T
import wikitext as W

ROOT, DOCS, LANGS, PINS = B.ROOT, B.DOCS, B.LANGS, B.PINS
_bwp = ROOT / "cache" / "bwiki" / "pages.json"
BW_PIECES = (json.loads(_bwp.read_text()).get("pieces") or {}) if _bwp.exists() else {}
BW_PIECE_URL = "https://wiki.biligame.com/czn/%E8%AE%B0%E5%BF%86%E7%A2%8E%E7%89%87"
RARITIES = ["common", "uncommon", "rare", "legend", "unique"]
# Simplified Chinese words: BWIKI's rarity words (its card pages); the rest are the site's own labels.
ZHCN = {"rarity_common": "普通", "rarity_rare": "稀有", "rarity_legend": "传说", "rarity_unique": "神话", "ui_piece": "记忆碎片"}


def g(key, lang):
    """A game word in the page's language: the client's text; for Simplified Chinese BWIKI's word, else English."""
    tl = LANGS[lang][1]
    if tl is None:
        return ZHCN.get(key) or T.text("en").get(key)
    return T.text(tl).get(key)


L = {
    "idx_title": {"en": "Systems", "zh-TW": "系統", "zh-CN": "系统", "ja": "システム", "ko": "시스템"},
    "idx_desc": {"en": "Chaos Zero Nightmare systems include combatant growth, Affinity, the Archive and {n} Memory Fragment sets.",
                 "zh-TW": "《卡厄思夢境》的系統包含戰鬥員培養、好感度、收藏圖鑑與 {n} 種共用記憶碎片套裝。",
                 "zh-CN": "《卡厄思梦境》的系统包括战斗员培养、好感度、收藏图鉴和 {n} 种通用记忆碎片套装。",
                 "ja": "『カオスゼロナイトメア』のシステムには戦闘員の育成、好感度、図鑑、記憶の欠片の共用セット {n} 種がある。",
                 "ko": "《카오스 제로 나이트메어》의 시스템에는 전투원 육성, 호감도, 도감과 기억의 조각 공용 세트 {n}종이 있다."},
    "idx_caveat": {"en": "Values are those of the global client data build {b}; updates have changed some of them.",
                   "zh-TW": "數值取自國際服客戶端資料 build {b}；部分數值曾在更新中調整。",
                   "zh-CN": "数值取自国际服客户端数据 build {b}；部分数值曾在更新中调整。",
                   "ja": "数値はグローバル版クライアントデータ build {b} のもの。一部はアップデートで変わってきた。",
                   "ko": "수치는 글로벌 클라이언트 데이터 build {b}의 값이며, 일부는 업데이트에서 바뀌었다."},
    "page": {"en": "System", "zh-TW": "系統", "zh-CN": "系统", "ja": "システム", "ko": "시스템"},
    "fact": {"en": "Key values", "zh-TW": "主要數值", "zh-CN": "主要数值", "ja": "主な数値", "ko": "주요 수치"},
    "applies": {"en": "Chaos Zero Nightmare, global service; global client data build {b}",
                "zh-TW": "《卡厄思夢境》國際服；客戶端資料 build {b}",
                "zh-CN": "《卡厄思梦境》国际服；客户端数据 build {b}",
                "ja": "『カオスゼロナイトメア』グローバル版、クライアントデータ build {b}",
                "ko": "《카오스 제로 나이트메어》 글로벌 서비스, 클라이언트 데이터 build {b}"},
    # Memory Fragments
    "mf_desc": {"en": "A combatant equips six Memory Fragments, one per slot; the slot sets the main stat and the rarity its value.",
                "zh-TW": "戰鬥員可裝備六個記憶碎片，每個欄位一個；欄位決定主選項，稀有度決定數值。",
                "zh-CN": "战斗员可装备六个记忆碎片，每个栏位一个；栏位决定主属性，稀有度决定数值。",
                "ja": "戦闘員は記憶の欠片を枠ごとに 1 つ、計 6 つ装備し、枠がメインオプションを、レアリティがその値を決める。",
                "ko": "전투원은 기억의 조각을 슬롯마다 하나씩 6개 장착하며, 슬롯이 주 옵션을, 등급이 그 값을 정한다."},
    "mf_caveat": {"en": "Main stat values are those before enhancement; a substat takes one of the values listed for its rarity.",
                  "zh-TW": "主選項數值是強化前的數值；輔助選項取其稀有度所列數值之一。",
                  "zh-CN": "主属性数值是强化前的数值；副属性取其稀有度所列数值之一。",
                  "ja": "メインオプションの値は強化前のもの。サブオプションはレアリティごとの値のどれか 1 つをとる。",
                  "ko": "주 옵션 값은 강화 전의 값이며, 보조 옵션은 등급별로 나열된 값 중 하나를 갖는다."},
    "slot": {"en": "Slot", "zh-TW": "欄位", "zh-CN": "栏位", "ja": "枠", "ko": "슬롯"},
    "main": {"en": "Main stat", "zh-TW": None, "zh-CN": "主属性", "ja": None, "ko": None},
    "sub": {"en": "Substats", "zh-TW": None, "zh-CN": "副属性", "ja": None, "ko": None},
    "enh": {"en": "Enhancement", "zh-TW": "強化", "zh-CN": "强化", "ja": "強化", "ko": "강화"},
    "max_level": {"en": "Highest level", "zh-TW": "最高等級", "zh-CN": "最高等级", "ja": "最大レベル", "ko": "최대 레벨"},
    "per_level": {"en": "Materials per level", "zh-TW": "每級材料", "zh-CN": "每级材料", "ja": "レベルごとの素材", "ko": "레벨별 재료"},
    "rarity": B.L["rarity"],
    # Sets
    "set_title": {"en": "Memory Fragment sets", "zh-TW": "記憶碎片套裝", "zh-CN": "记忆碎片套装", "ja": "記憶の欠片のセット", "ko": "기억의 조각 세트"},
    "set_desc": {"en": "Chaos Zero Nightmare has {n} general Memory Fragment sets, each with a 2-piece or a 4-piece effect.",
                 "zh-TW": "《卡厄思夢境》有 {n} 種共用記憶碎片套裝，各有 2 件或 4 件套裝效果。",
                 "zh-CN": "《卡厄思梦境》有 {n} 种共用记忆碎片套装，各有 2 件或 4 件套装效果。",
                 "ja": "『カオスゼロナイトメア』の共用の記憶の欠片セットは {n} 種で、それぞれ 2 個か 4 個で効果が出る。",
                 "ko": "《카오스 제로 나이트메어》의 공용 기억의 조각 세트는 {n}종이며, 각각 2개 또는 4개 효과를 가진다."},
    "set_caveat": {"en": "Updates have changed set values (2025-11-15, 2026-02-04); the texts are those of build {b}.",
                   "zh-TW": "套裝數值曾在更新中調整（2025-11-15、2026-02-04）；文字是 build {b} 的版本。",
                   "zh-CN": "套装数值曾在更新中调整（2025-11-15、2026-02-04）；文字是国服版本，只在数值与 build {b} 相同时显示。",
                   "ja": "セットの数値はアップデートで変わってきた（2025-11-15、2026-02-04）。テキストは build {b} のもの。",
                   "ko": "세트 수치는 업데이트에서 바뀌었으며(2025-11-15, 2026-02-04) 텍스트는 build {b}의 것이다."},
    "set": {"en": "Set", "zh-TW": "套裝", "zh-CN": "套装", "ja": "セット", "ko": "세트"},
    "pieces": {"en": "Pieces", "zh-TW": "件數", "zh-CN": "件数", "ja": "必要数", "ko": "필요 수"},
    "effect": {"en": "Effect", "zh-TW": "效果", "zh-CN": "效果", "ja": "効果", "ko": "효과"},
    "n_pieces": {"en": "{n}", "zh-TW": "{n} 件", "zh-CN": "{n} 件", "ja": "{n}", "ko": "{n}"},
    # Rescue
    "gr_title": {"en": "Rescue rates and pity", "zh-TW": "救援機率與保底", "zh-CN": "救援概率与保底", "ja": "救出の確率と天井", "ko": "구출 확률과 천장"},
    "gr_desc": {"en": "Rescue is the game's gacha: a ★5 has a 1% base rate and is guaranteed by the {p}th rescue on most banners.",
                "zh-TW": "救援是遊戲的抽卡：★5 基礎機率 1%，多數卡池在第 {p} 抽必得。",
                "zh-CN": "救援是游戏的抽卡：★5 基础概率 1%，多数卡池在第 {p} 抽必得。",
                "ja": "救出はこのゲームのガチャで、★5 の基本確率は 1%、ほとんどの救出で {p} 回目までに確定する。",
                "ko": "구출은 이 게임의 가챠이며, ★5 기본 확률은 1%이고 대부분의 구출에서 {p}번째에 확정된다."},
    "gr_caveat": {"en": "All combatant rate-up rescues share one ★5 pity count; every other rescue counts on its own.",
                  "zh-TW": "所有戰鬥員機率提升救援共用一個 ★5 保底計數；其他救援各自計算。",
                  "zh-CN": "所有战斗员概率提升救援共用一个 ★5 保底计数；其他救援各自计算。",
                  "ja": "戦闘員のピックアップ救出はすべて ★5 の天井カウントを共有し、ほかの救出はそれぞれ別に数える。",
                  "ko": "모든 전투원 확률업 구출은 ★5 천장 횟수를 공유하며, 다른 구출은 각각 따로 센다."},
    "pity": {"en": "Pity", "zh-TW": "保底", "zh-CN": "保底", "ja": "天井", "ko": "천장"},
    "rescue": {"en": "Rescue", "zh-TW": "救援", "zh-CN": "救援", "ja": "救出", "ko": "구출"},
    "base5": {"en": "★5 base rate", "zh-TW": "★5 基礎機率", "zh-CN": "★5 基础概率", "ja": "★5 基本確率", "ko": "★5 기본 확률"},
    "hard": {"en": "★5 guaranteed at", "zh-TW": "★5 必得", "zh-CN": "★5 必得", "ja": "★5 確定", "ko": "★5 확정"},
    "soft": {"en": "Rate rises from", "zh-TW": "機率提升起點", "zh-CN": "概率提升起点", "ja": "確率上昇の開始", "ko": "확률 상승 시작"},
    "step": {"en": "Rise per rescue", "zh-TW": "每抽提升", "zh-CN": "每抽提升", "ja": "1 回ごとの上昇", "ko": "회당 상승"},
    "upshare": {"en": "Rate-up share of ★5", "zh-TW": "★5 為提升對象的機率", "zh-CN": "★5 为提升对象的概率", "ja": "★5 がピックアップ対象の確率", "ko": "★5 중 픽업 대상 확률"},
    "sr": {"en": "★4 or higher every", "zh-TW": "★4 以上保底", "zh-CN": "★4 以上保底", "ja": "★4 以上確定", "ko": "★4 이상 확정"},
    "nth": {"en": "{n}th", "zh-TW": "第 {n} 抽", "zh-CN": "第 {n} 抽", "ja": "{n} 回目", "ko": "{n}번째"},
    "every": {"en": "{n} rescues", "zh-TW": "每 {n} 抽", "zh-CN": "每 {n} 抽", "ja": "{n} 回ごと", "ko": "{n}회마다"},
    "rates": {"en": "Rates of the combatant rate-up rescue", "zh-TW": "戰鬥員機率提升救援的機率", "zh-CN": "战斗员概率提升救援的概率", "ja": "戦闘員ピックアップ救出の確率", "ko": "전투원 확률업 구출의 확률"},
    "grade": {"en": "Target", "zh-TW": "對象", "zh-CN": "对象", "ja": "対象", "ko": "대상"},
    "base": {"en": "Base rate", "zh-TW": "基礎機率", "zh-CN": "基础概率", "ja": "基本確率", "ko": "기본 확률"},
    "total": {"en": "Rate including pity", "zh-TW": "含保底的綜合機率", "zh-CN": "含保底的综合概率", "ja": "天井込みの確率", "ko": "천장 포함 확률"},
    "rateup5": {"en": "★5 rate-up target", "zh-TW": "★5 機率提升對象", "zh-CN": "★5 概率提升对象", "ja": "★5 ピックアップ対象", "ko": "★5 확률업 대상"},
    "rateup_hard": {"en": "A ★5 rate-up target is guaranteed by the {n}th rescue of a combatant rate-up rescue.",
                    "zh-TW": "戰鬥員機率提升救援在第 {n} 抽必得 ★5 機率提升對象。",
                    "zh-CN": "战斗员概率提升救援在第 {n} 抽必得 ★5 概率提升对象。",
                    "ja": "戦闘員ピックアップ救出では {n} 回目までに ★5 ピックアップ対象が確定する。",
                    "ko": "전투원 확률업 구출에서는 {n}번째에 ★5 확률업 대상이 확정된다."},
    "merit": {"en": "Reward after {n} rescues", "zh-TW": "累計 {n} 抽的獎勵", "zh-CN": "累计 {n} 抽的奖励", "ja": "累計 {n} 回の報酬", "ko": "누적 {n}회 보상"},
    "merit_row": {"en": "After {n} rescues in total on the Normal Rescue, one ★5 combatant of a fixed list can be chosen, once.",
                  "zh-TW": "常駐救援累計 {n} 抽後，可從固定名單中選擇一名 ★5 戰鬥員，限一次。",
                  "zh-CN": "常驻救援累计 {n} 抽后，可从固定名单中选择一名 ★5 战斗员，限一次。",
                  "ja": "常設救出を累計 {n} 回行うと、決まった一覧から ★5 戦闘員を 1 人選べる（1 回限り）。",
                  "ko": "상시 구출을 누적 {n}회 하면 정해진 목록에서 ★5 전투원 1명을 고를 수 있다(1회 한정)."},
    # Save Data
    "sd_title": {"en": "Save Data points", "zh-TW": "存檔資料點數", "zh-CN": "存档点数", "ja": "セーブデータのポイント", "ko": "세이브 데이터 포인트"},
    "sd_desc": {"en": "Save Data keeps a Chaos run's deck; its Faint Memories are counted in points against a limit of at least {m}.",
                "zh-TW": "存檔資料保存卡厄思中的牌組；其中的模糊的記憶以點數計算，上限至少 {m} 點。",
                "zh-CN": "存档保存卡厄思中的牌组；其中的模糊记忆以点数计算，上限至少 {m} 点。",
                "ja": "セーブデータはカオスのデッキを記録し、曖昧な記憶はポイントで数えられ、上限は最低 {m}。",
                "ko": "세이브 데이터는 카오스의 덱을 기록하며, 흐릿한 기억은 포인트로 계산되고 상한은 최소 {m}이다."},
    "sd_caveat": {"en": "Above a certain difficulty the limit rises in steps of {s} points; a Faint Memory beyond the limit is not recorded.",
                  "zh-TW": "達到一定難度後上限以 {s} 點為單位提高；超出上限的模糊的記憶不會記錄。",
                  "zh-CN": "达到一定难度后上限以 {s} 点为单位提高；超出上限的模糊记忆不会记录。",
                  "ja": "一定の難易度以上で上限は {s} ポイントずつ上がり、上限を超える曖昧な記憶は記録されない。",
                  "ko": "일정 난이도 이상에서 상한은 {s}포인트씩 오르며, 상한을 넘는 흐릿한 기억은 기록되지 않는다."},
    "points": {"en": "Points", "zh-TW": "點數", "zh-CN": "点数", "ja": "ポイント", "ko": "포인트"},
    "limit": {"en": "Limits", "zh-TW": "上限", "zh-CN": "上限", "ja": "上限", "ko": "상한"},
    "min_limit": {"en": "Lowest storage limit", "zh-TW": "最低儲存上限", "zh-CN": "最低储存上限", "ja": "最低の保存上限", "ko": "최저 저장 상한"},
    "nm": {"en": "{0}: limit raised by", "zh-TW": "{0}：上限提高", "zh-CN": "{0}：上限提高", "ja": "{0}：上限の増加", "ko": "{0}: 상한 증가"},
    "edit": {"en": "Editing allowed up to", "zh-TW": "可編輯的上限", "zh-CN": "可编辑的上限", "ja": "編集できる上限", "ko": "편집 가능 상한"},
    "max_copy": {"en": "Most duplicates in one Save Data", "zh-TW": "單一存檔的複製次數上限", "zh-CN": "单个存档的复制次数上限", "ja": "1 つのセーブデータのコピー回数上限", "ko": "세이브 데이터 하나의 복제 횟수 상한"},
    "max_remove": {"en": "Most removals in one Save Data", "zh-TW": "單一存檔的移除次數上限", "zh-CN": "单个存档的移除次数上限", "ja": "1 つのセーブデータの排除回数上限", "ko": "세이브 데이터 하나의 제거 횟수 상한"},
    "item": B.L["item"],
    "zero": {"en": "{0}, Epiphany Cards and their Epiphanies", "zh-TW": "{0}、靈光一閃卡牌及其靈光一閃", "zh-CN": "{0}、灵光一闪卡牌及其灵光一闪", "ja": "{0}、ヒラメキカードとそのヒラメキ", "ko": "{0}, 번뜩임 카드와 그 번뜩임"},
    "copy12": {"en": "{0}: 1st and 2nd duplicate", "zh-TW": "{0}：第 1、2 張", "zh-CN": "{0}：第 1、2 张", "ja": "{0}：1 枚目と 2 枚目", "ko": "{0}: 1·2번째"},
    "copy3": {"en": "{0}: 3rd duplicate", "zh-TW": "{0}：第 3 張", "zh-CN": "{0}：第 3 张", "ja": "{0}：3 枚目", "ko": "{0}: 3번째"},
    "removed_start": {"en": "{0} removed", "zh-TW": "移除的{0}", "zh-CN": "移除的{0}", "ja": "排除した{0}", "ko": "제거한 {0}"},
    "hammer": {"en": "Effect added by {0}", "zh-TW": "{0}附加的效果", "zh-CN": "{0}附加的效果", "ja": "{0}で付与した効果", "ko": "{0}로 부여한 효과"},
    "monster": {"en": "{0} ({1})", "zh-TW": "{0}（{1}）", "zh-CN": "{0}（{1}）", "ja": "{0}（{1}）", "ko": "{0} ({1})"},
}


def label(k, lang, game_key=None):
    v = L[k].get(lang)
    if v is None and game_key:
        v = g(game_key, lang)
    return v or L[k]["en"]


def prefix(lang):
    folder = LANGS[lang][0]
    return f"/{folder}" if folder else ""


def src(tables):
    return {"title": f"Client data build {PINS['build_number']}: {tables}", "url": PINS["host"] + PINS["build"] + "/main/manifest.ssra.zst"}


def page(title, desc, caveat, srcs, aliases, body, lang):
    applies = L["applies"][lang].format(b=PINS["build_number"])
    out = ["---", f"title: {B.yaml_str(title)}", f"description: {B.yaml_str(desc)}", f"appliesTo: {B.yaml_str(applies)}",
           f"caveat: {B.yaml_str(caveat)}", f"lastVerified: {B.TODAY}"]
    aliases = [a for a in dict.fromkeys(aliases) if a and a != title]
    if aliases:
        out += ["aliases:"] + [f"  - {B.yaml_str(a)}" for a in aliases]
    else:
        out.append("aliases: []")
    out += ["sources:"]
    for s in srcs:
        out += [f"  - title: {B.yaml_str(s['title'])}", f"    url: {s['url']}"]
    return "\n".join(out + ["---", ""] + body + [""])


def num(x):
    x = float(x)
    return str(int(x)) if x == int(x) else f"{x:g}"


def text_src(lang):
    return src(f"text/{LANGS[lang][1] or 'en'}/text.db")


def table(head, rows):
    return ["| " + " | ".join(head) + " |", "|" + " --- |" * len(head)] + ["| " + " | ".join(str(c) for c in r) + " |" for r in rows]


def tx(lang):
    """The client text of the page's language; Simplified Chinese pages take English names (AGENTS.md)."""
    return T.text(LANGS[lang][1] or "en")


def ids(v):
    return [x for x in (v or "").strip("[]").split(",") if x]


# ---- Memory Fragments ----

PO = T.rows("piece_option@piece_option.db")
PR = T.rows("piece_reinforce@piece_reinforce.db")


def values(v):
    return [num(x) for x in v.strip("[]").split(",") if x]


def mf_page(lang):
    title = g("ui_piece", lang)
    rar = [g(f"rarity_{r}", lang) for r in RARITIES]
    main_h = label("main", lang, "ui_piece_filter_option_main")
    sub_h = label("sub", lang, "ui_piece_filter_option_sub")
    body = [f"## {main_h}", "", "| " + " | ".join([L["slot"][lang], main_h] + rar) + " |", "|" + " --- |" * (2 + len(rar))]
    for r in sorted((r for r in PO.values() if r["group"].startswith("main_piece_")), key=lambda r: (r["group"], int(r["id"].rsplit("_", 1)[1]))):
        name = g(r["stat_name"], lang)
        body.append("| " + " | ".join([r["group"].rsplit("_", 1)[1], name] + [" / ".join(values(r[f"{x}_value"])) for x in RARITIES]) + " |")
    body += ["", f"## {sub_h}", "", "| " + " | ".join([sub_h] + rar) + " |", "|" + " --- |" * (1 + len(rar))]
    for r in sorted((r for r in PO.values() if r["group"] == "random_option"), key=lambda r: int(r["id"].rsplit("_", 1)[1])):
        cells = []
        for x in RARITIES:
            vs = values(r[f"{x}_value"])
            cells.append(vs[0] if len(vs) == 1 else f"{vs[0]}–{vs[-1]}")
        body.append("| " + " | ".join([g(r["stat_name"], lang)] + cells) + " |")
    items = {i: g(f"item@name@{i}", lang) for i in ("3200001", "3200002")}
    body += ["", f"## {L['enh'][lang]}", "", f"| {L['rarity'][lang]} | {L['max_level'][lang]} | {L['per_level'][lang]} |", "| --- | --- | --- |"]
    for x, rn in zip(RARITIES, rar):
        rows = sorted((r for r in PR.values() if r["rarity"] == f"RARITY_{x.upper()}"), key=lambda r: int(r["id"].rsplit("_", 1)[1]))
        steps = []
        for r in rows:
            cost = [(r[f"reinforce_{i}_link_item_id"], r[f"reinforce_{i}_item_cost"]) for i in range(1, 5) if r[f"reinforce_{i}_link_item_id"] != "-1"]
            if cost:
                lv = int(r["id"].rsplit("_", 1)[1])
                steps.append(f"+{lv + 1}: " + ", ".join(f"{items[i]} ×{c}" for i, c in cost))
        body.append(f"| {rn} | +{len(steps)} | {'<br>'.join(steps)} |")
    desc = L["mf_desc"][lang]
    srcs = [src("piece_option, piece_reinforce"), text_src(lang)]
    aliases = [g("ui_piece", l2) for l2 in LANGS]
    return page(title, desc, L["mf_caveat"][lang], srcs, aliases, body, lang)


# ---- Memory Fragment sets ----

PS = T.rows("piece_set_option@piece_set_option.db")
# Only the sets records/sets.json lists: one an update notice adds or a second source lists (fail closed).
SETS = json.loads((ROOT / "records" / "sets.json").read_text())["sets"]
PUBLIC = sorted((k for k in PS if k in SETS), key=lambda k: int(k.rsplit("_", 1)[1]))
assert all(PS[k]["set6_type"] in ("none", "-1") for k in PUBLIC), "a listed set has a 6-piece effect: change set_desc"


def set_texts(sid, lang):
    """[(pieces, lines)] of the set's effects in the page's language; a text the client or BWIKI cannot give is left out."""
    r = PS[sid]
    out = []
    for n in (2, 4, 6):
        if r[f"set{n}_type"] in ("none", "-1"):
            continue
        glob = B.clean(T.text("en").get(r[f"set{n}_description"]))
        tl = LANGS[lang][1]
        if tl:
            lines = B.clean(T.text(tl).get(r[f"set{n}_description"]))
        else:
            bw = BW_PIECES.get(sid.rsplit("_", 1)[1])
            try:
                lines = W.lines(bw["desc"]) if bw and bw.get("set") == n else None
            except W.Unknown:
                lines = None
            lines = lines if lines and B.same_values(lines, glob) else None
        out.append((n, lines))
    return out


def set_name(sid, lang):
    if LANGS[lang][1] is None:
        bw = BW_PIECES.get(sid.rsplit("_", 1)[1])
        if bw and bw.get("name") and any(t for _, t in set_texts(sid, lang)):
            return bw["name"]
    return T.text(LANGS[lang][1] or "en").get(PS[sid]["name"])


def sets_page(lang):
    title = L["set_title"][lang]
    body = [f"| {L['set'][lang]} | {L['pieces'][lang]} | {L['effect'][lang]} |", "| --- | --- | --- |"]
    for sid in PUBLIC:
        for n, lines in set_texts(sid, lang):
            text = B.md_escape(" / ".join(lines)).replace("|", "／") if lines else ""
            body.append(f"| {set_name(sid, lang)} | {L['n_pieces'][lang].format(n=n)} | {text} |")
    desc = L["set_desc"][lang].format(n=len(PUBLIC))
    srcs = [src("piece_set_option"), text_src(lang), {"title": "Prydwen: Memory Fragments Sets (read 2026-12-11)", "url": "https://www.prydwen.gg/chaos-zero-nightmare/memory-fragments"}]
    if BW_PIECES:  # the Simplified Chinese page shows BWIKI's names and texts; every language lists the same sources
        srcs.append({"title": "卡厄思梦境 BWIKI：记忆碎片（CC BY-NC-SA 3.0）", "url": BW_PIECE_URL})
    aliases = [L["set_title"][l2] for l2 in LANGS]
    return page(title, desc, L["set_caveat"][lang].format(b=PINS["build_number"]), srcs, aliases, body, lang)


# ---- Rescue ----

GP = T.rows("gacha_pity@gacha_pity.db")
GL = T.rows("gacha_list@gacha_list.db")
GT = T.rows("gacha_type@gacha_type.db")
# Rescue types, in the order shown; the name is the gacha type's text, else the text of the rescue that uses it.
RESCUES = ["gacha_type_pickup_combatant", "gacha_type_pickup_supporter", "gacha_type_general", "gacha_type_general_supporter",
           "general_flag_first_pity_1", "gacha_type_partner_reform", "gacha_type_first_select", "gacha_type_card_factor"]


def rescue_rows(tid):
    return [r for r in GL.values() if r["link_gacha_type_id"] == tid]


def rescue_name(tid, lang):
    tl = LANGS[lang][1] or "en"
    n = T.text(tl).get(GT[tid]["name"])
    if not n:
        rows = rescue_rows(tid)
        n = T.text(tl).get(rows[0]["name"]) if rows else None
    return re.sub(r"<[^>]*>", "", n) if n else n


def pct(v):
    return num(int(v) / 1000) + "%"


def help_numbers():
    """The numbers the client's rescue help states, checked against gacha_pity and gacha_list."""
    en = T.text("en")
    strip = lambda k: re.sub(r"<[^>]*>", "", en[k])
    p5 = strip("gacha_type_pickup_combatant_text_info_p2_c1")
    p4 = strip("gacha_type_pickup_combatant_text_info_p2_c2")
    shared = strip("gacha_type_pickup_combatant_text_info_p1_c1")
    alone = strip("gacha_type_general_text_info_p1_c1")
    merit = strip("ui_general_gacha_mileage_popup_desc")
    p3 = strip("ui_gacha_info_popup_desc_r_gacha_type_pickup_combatant")
    f = lambda pat, s: re.search(pat, s).group(1)
    h = {"base5": f(r"★5 Target appearing is ([\d.]+)%", p5), "total5": f(r"\(including pity\) is ([\d.]+)%", p5),
         "soft": f(r"from the (\d+)th Rescue increases", p5), "step": f(r"increases by ([\d.]+)%", p5),
         "hard": f(r"guaranteed on the (\d+)th Rescue, with", p5), "share": f(r"with a (\d+)% chance to obtain a ★5 Rate Up", p5),
         "hard_up": f(r"Rate Up Target is guaranteed on the (\d+)th", p5), "total_up": f(r"Rate Up Target appearing \(including pity\) is ([\d.]+)%", p5),
         "base4": f(r"★4 target appearing is ([\d.]+)%", p4), "total4": f(r"\(including pity\) of a ★4 target appearing is ([\d.]+)%", p4),
         "sr": f(r"Every (\d+) Rescues guarantees", shared), "merit": f(r"total of (\d+) rescues", merit),
         "base3": f(r"★3 Target appearing is ([\d.]+)%", p3), "total3": f(r"\(including pity\) is ([\d.]+)%", p3)}
    assert "share accumulation" in shared and "not shared" in alone, "pity sharing wording changed"
    pc, gl = GP["gacha_pity_pickup_combatant"], rescue_rows("gacha_type_pickup_combatant")[0]
    checks = [(h["base5"], num(int(gl["ssr_pool_pct"]) / 1000)), (h["soft"], pc["ssr_pity_increase_prob_time"]), (h["step"], num(int(pc["ssr_pity_increase_prob_pct"]) / 1000)),
              (h["hard"], pc["ssr_pity_max_time"]), (h["share"], num(int(pc["ssr_rate_up_pct"]) / 1000)), (h["sr"], pc["sr_pity_max_time"]),
              (h["hard_up"], str(2 * int(pc["ssr_pity_max_time"]))), (h["merit"], GP["gacha_pity_general"]["gacha_mileage"]),
              (h["base3"], num(int(gl["r_pool_pct"]) / 1000)), (num(100 - float(h["base5"]) - float(h["base4"])), h["base3"])]
    bad = [(a, b) for a, b in checks if num(a) != num(b)]
    if bad:
        raise SystemExit(f"build_systems: rescue help and tables differ: {bad}")
    return h


def rescue_page(lang):
    h = help_numbers()
    title = L["gr_title"][lang]
    heads = [L["rescue"][lang], L["base5"][lang], L["hard"][lang], L["soft"][lang], L["step"][lang], L["upshare"][lang], L["sr"][lang]]
    body = [f"## {L['pity'][lang]}", "", "| " + " | ".join(heads) + " |", "|" + " --- |" * len(heads)]
    for tid in RESCUES:
        rows = rescue_rows(tid)
        p = GP[rows[0]["link_gacha_pity_id"]]
        soft = p.get("ssr_pity_increase_prob_time", "-1")
        has_soft = soft not in ("-1", "0", "9999")
        up = p.get("ssr_rate_up_pct", "-1")
        cells = [rescue_name(tid, lang), pct(rows[0]["ssr_pool_pct"]) if rows[0]["ssr_pool_pct"] != "0" else "",
                 L["nth"][lang].format(n=p["ssr_pity_max_time"]), L["nth"][lang].format(n=soft) if has_soft else "",
                 pct(p["ssr_pity_increase_prob_pct"]) if has_soft else "", pct(up) if up not in ("-1", "0") else "",
                 L["every"][lang].format(n=p["sr_pity_max_time"])]
        body.append("| " + " | ".join(cells) + " |")
    body += ["", f"## {L['rates'][lang]}", "", f"| {L['grade'][lang]} | {L['base'][lang]} | {L['total'][lang]} |", "| --- | --- | --- |",
             f"| ★5 | {h['base5']}% | {h['total5']}% |", f"| {L['rateup5'][lang]} | | {h['total_up']}% |",
             f"| ★4 | {h['base4']}% | {h['total4']}% |", f"| ★3 | {h['base3']}% | {h['total3']}% |", "",
             L["rateup_hard"][lang].format(n=h["hard_up"]), "",
             f"## {L['merit'][lang].format(n=h['merit'])}", "", L["merit_row"][lang].format(n=h["merit"]), ""]
    desc = L["gr_desc"][lang].format(p=h["hard"])
    srcs = [src("gacha_pity, gacha_list, gacha_type"), text_src(lang)]
    aliases = [L["gr_title"][l2] for l2 in LANGS] + ["gacha", "抽卡", "ガチャ", "가챠"]
    return page(title, desc, L["gr_caveat"][lang], srcs, aliases, body, lang)


# ---- Save Data ----

SP = T.rows("savedata_point_define@savedata_point_define.db")


def sd_numbers():
    """Faint Memory points as the client's help states them, each checked against savedata_point_define (a tenth)."""
    en = T.text("en")
    hp = lambda i: re.sub(r"<[^>]*>", "", en[f"tt_pg@desc@savedata@{i:03d}"])
    f = lambda pat, s: int(re.search(pat, s).group(1))
    t13, t15, t16 = hp(13), hp(15), hp(16)
    m = re.search(r"calculated as (\d+), (\d+), and (\d+) points for Normal, Rare, and Legendary", t13)
    h = {"min": f(r"minimum storage limit is (\d+) points", hp(10)), "step": f(r"increases by (\d+)-point", hp(10)),
         "nightmare": f(r"increases by (\d+) points", hp(9)), "neutral": f(r"Neutral Cards are calculated as (\d+) points", t13),
         "mon": [int(x) for x in m.groups()], "divine": f(r"Divine Epiphanies count for (\d+) points", hp(14)),
         "copy3": f(r"count for (\d+) points", t15), "copy_free": f(r"up to (\d+) Duplicated Cards will not count", t15),
         "max_copy": f(r"only be up to (\d+) Duplicates", t15), "remove_start": f(r"Removed Starting Cards count for (\d+) points", t16),
         "max_remove": f(r"Removal can be done up to (\d+) times", t16), "taboo": f(r"Forbidden Cards are worth (\d+) points", hp(17)),
         "hammer": f(r"God's Hammer are calculated at (\d+) points", hp(18)), "edit": f(r"within the (\d+)-point", hp(20)),
         "persona": f(r"Persona Cards are calculated at (\d+) points", hp(21)), "desire": f(r"Desire Cards are counted as (\d+) points", hp(22))}
    v = lambda k: float(SP[k]["value"]) * 10
    copy = [int(x) * 10 for x in SP["cd_copy_revise_by_count"]["value"].strip("[]").split(",")]
    checks = [(h["neutral"], v("cd_get_job")), (h["mon"][0], v("cd_get_sort_monster_common")), (h["mon"][1], v("cd_get_sort_monster_rare")),
              (h["mon"][2], v("cd_get_sort_monster_legend")), (h["divine"], v("god_r_spark")), (h["remove_start"], v("cd_remove_start")),
              (h["taboo"], v("cd_get_taboo")), (h["hammer"], v("cd_relic_hammer")), (h["persona"], v("cd_get_eidolon")),
              (h["copy3"], copy[2]), (0, copy[0]), (0, copy[1]), (h["copy_free"], 2)]
    bad = [(a, b) for a, b in checks if float(a) != float(b)]
    if bad:
        raise SystemExit(f"build_systems: Save Data help and savedata_point_define differ: {bad}")
    return h


def sd_page(lang):
    h = sd_numbers()
    title = L["sd_title"][lang]
    G = lambda k: g(k, lang)
    rows = [(L["zero"][lang].format(G("start_card")), 0), (G("neutral_card"), h["neutral"])]
    rows += [(L["monster"][lang].format(G("monster_card"), G(f"rarity_{r}")), p) for r, p in zip(("common", "rare", "legend"), h["mon"])]
    rows += [(G("tt_pg@title@044"), h["divine"]), (G("ui_disaster_taboo_tooltip_title"), h["taboo"]), (G("tt_outgame@title@ref@savedata_021"), h["persona"]),
             (G("tt_outgame@title@ref@savedata_022"), h["desire"]), (L["copy12"][lang].format(G("tt_outgame@title@ref@savedata_015")), 0),
             (L["copy3"][lang].format(G("tt_outgame@title@ref@savedata_015")), h["copy3"]), (L["removed_start"][lang].format(G("start_card")), h["remove_start"]),
             (L["hammer"][lang].format(G("ui_relic_hammer")), h["hammer"])]
    body = [f"## {G('ui_savedata_lost_data')}", "", f"| {L['item'][lang]} | {L['points'][lang]} |", "| --- | --- |"]
    body += [f"| {a} | {b} |" for a, b in rows]
    body += ["", f"## {L['limit'][lang]}", "", f"| {L['item'][lang]} | {B.L['value'][lang]} |", "| --- | --- |",
             f"| {L['min_limit'][lang]} | {h['min']} |", f"| {L['nm'][lang].format(G('ui_dtmode_popup_title'))} | {h['nightmare']} |",
             f"| {L['edit'][lang]} | {h['edit']} |", f"| {L['max_copy'][lang]} | {h['max_copy']} |", f"| {L['max_remove'][lang]} | {h['max_remove']} |", ""]
    desc = L["sd_desc"][lang].format(m=h["min"])
    srcs = [src("savedata_point_define"), text_src(lang)]
    aliases = [L["sd_title"][l2] for l2 in LANGS] + [g("ui_savedata", l2) for l2 in LANGS]
    return page(title, desc, L["sd_caveat"][lang].format(s=h["step"]), srcs, aliases, body, lang)


def growth_page(lang):
    srcs = [src(GROWTH.TABLES), text_src(lang), GROWTH.NOTICE, GROWTH.CN["source"]]
    return page(GROWTH.TITLE[lang], GROWTH.description(lang), GROWTH.CAVEAT[lang], srcs,
                [*GROWTH.TITLE.values(), *GROWTH.ALIASES], GROWTH.body(lang, prefix(lang)), lang)


# ---- Index ----

SUBPAGES = ["controls", "combat", "growth", "memory-fragments", "memory-fragment-sets", "recruitment", "save-data"]


def sections():
    """One module per topic. A topic owns a landing page and all its detail pages."""
    for path in sorted(Path(__file__).parent.glob("system_*.py")):
        module = import_module(path.stem)
        root = path.stem.removeprefix("system_")
        assert root in module.PAGES and all(s == root or s.startswith(root + "-") for s in module.PAGES)
        yield root, module


def index_page(lang, topics):
    p = prefix(lang)
    h, s = help_numbers(), sd_numbers()
    facts = {
        "controls": (CONTROLS.TITLE[lang], CONTROLS.FACT[lang]),
        "combat": (COMBAT.TITLE[lang], COMBAT.FACT[lang]),
        "growth": (GROWTH.TITLE[lang], {"en": "Combatants up to Lv. 62, partners up to Lv. 60", "zh-TW": "戰鬥員最高 62 級，夥伴最高 60 級", "zh-CN": "战斗员最高 62 级，伙伴最高 60 级", "ja": "戦闘員は最大レベル62、パートナーは最大レベル60", "ko": "전투원 최대 62레벨, 파트너 최대 60레벨"}[lang]),
        "memory-fragments": (g("ui_piece", lang), {"en": "6 slots, 5 rarities", "zh-TW": "6 個欄位、5 種稀有度", "zh-CN": "6 个栏位、5 种稀有度", "ja": "6 枠、レアリティ 5 段階", "ko": "슬롯 6개, 등급 5단계"}[lang]),
        "memory-fragment-sets": (L["set_title"][lang], {"en": "{n} general sets", "zh-TW": "{n} 種共用套裝", "zh-CN": "{n} 种共用套装", "ja": "共用セット {n} 種", "ko": "공용 세트 {n}종"}[lang].format(n=len(PUBLIC))),
        "recruitment": (L["gr_title"][lang], {"en": "★5 base {b}%, guaranteed at the {n}th", "zh-TW": "★5 基礎 {b}%，第 {n} 抽必得", "zh-CN": "★5 基础 {b}%，第 {n} 抽必得", "ja": "★5 基本 {b}%、{n} 回目で確定", "ko": "★5 기본 {b}%, {n}번째 확정"}[lang].format(b=h["base5"], n=h["hard"])),
        "save-data": (L["sd_title"][lang], {"en": "limit at least {m} points", "zh-TW": "上限至少 {m} 點", "zh-CN": "上限至少 {m} 点", "ja": "上限は最低 {m}", "ko": "상한 최소 {m}"}[lang].format(m=s["min"])),
    }
    body = [f"| {L['page'][lang]} | {L['fact'][lang]} |", "| --- | --- |"]
    assert list(facts) == SUBPAGES
    for slug, module in topics:
        facts[slug] = (module.INDEX_TITLE[lang], module.INDEX_FACT[lang])
    body += [f"| [{facts[k][0]}]({p}/systems/{k}/) | {facts[k][1]} |" for k in facts]
    srcs = [src("piece_option, piece_reinforce, piece_set_option, gacha_pity, gacha_list, gacha_type, savedata_point_define, char_ascend, char_exp, proficiency"), text_src(lang), GROWTH.NOTICE]
    for _, module in topics:
        srcs += [src(module.INDEX_TABLES)]
    return page(L["idx_title"][lang], L["idx_desc"][lang].format(n=len(PUBLIC)), L["idx_caveat"][lang].format(b=PINS["build_number"]), srcs,
                [L["idx_title"][l2] for l2 in LANGS], body, lang)


def main():
    builders = {"controls": CONTROLS.page, "combat": COMBAT.page, "growth": growth_page, "memory-fragments": mf_page, "memory-fragment-sets": sets_page, "recruitment": rescue_page, "save-data": sd_page}
    assert list(builders) == SUBPAGES
    topics = list(sections())
    for _, module in topics:
        assert not builders.keys() & module.PAGES.keys()
        builders.update(module.PAGES)
    for lang, (folder, _) in LANGS.items():
        d = (DOCS / folder if folder else DOCS) / "systems"
        d.mkdir(parents=True, exist_ok=True)
        (d / "index.md").write_text(index_page(lang, topics))
        for k, f in builders.items():
            (d / f"{k}.md").write_text(f(lang))
    (ROOT / "src" / "systems.json").write_text(json.dumps(list(builders), indent=1) + "\n")
    print("wrote", len(builders) + 1, "system pages x", len(LANGS))


if __name__ == "__main__":
    main()
