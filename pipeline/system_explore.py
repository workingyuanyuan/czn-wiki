"""Chaos exploration and the permanent modes, written from the decoded tables of the pinned build.

  python3 -I pipeline/build_systems.py

`PAGES` maps a slug (`systems/explore`, `systems/explore-*`) to a callable(lang) that returns the page's
whole Markdown. Pages: the index; Exploration Archive levels and Exploration Records; one Star Memory page
per Chaos (its Unidentified Area events with each option's results, monsters, bosses, equipment, cards,
Fates and Level of Progress rewards); Chaos Manifestation; the Zero System (Codex difficulties, merging,
Upgrading); Sortie; Spiral Tower of Screams; Battle Missions (Normal, Hard, Abyss) with their star missions;
Save Data editing and Save Data missions.

Rules kept (AGENTS.md, SOURCES.md): help texts are not shown, their numbers are checked against the tables
(`check()` stops on a difference); event narratives, option labels and other flavour text are left out
(SHOW_OPTION_LABELS); a field whose meaning no table or help text states is not used; time-limited content
(events, rotations, the season tab of Sortie's tactical skills, event chapters) stays out; Save Data
missions are listed only for combatants in records/released.json. Simplified Chinese shows English game
words where the mainland service gives no name (BWIKI for cards).
"""

import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

import build_pages as B
import build_systems as S
import enemy_names as EN
import tables as T

ROOT, LANGS, PINS = B.ROOT, B.LANGS, B.PINS
LANG_ORDER = list(LANGS)
# Option labels are the game's own expression; the owner has not chosen to show them (../AGENTS.md).
SHOW_OPTION_LABELS = False


# ---------- words ----------

def tl(lang):
    return LANGS[lang][1]


def strip(s):
    return re.sub(r"<[^>]*>", "", s).replace("\u200b", "").strip() if s else s


def G(key, lang):
    """A game word in the page's language; Simplified Chinese takes English where the mainland gives none."""
    v = S.g(key, lang) if key else None
    return strip(v) if v else strip(T.text("en").get(key)) if key else None


def W(k, lang, **kw):
    v = L[k][lang]
    return v.format(**kw) if kw else v


def item(i, lang):
    row = ITEMS.get(i, {})
    if row.get("item_type", "").startswith("ITEM_PIECE_"):
        part = G(row["name"], lang)
        rarity = G(row["rarity"].lower(), lang)
        assert part and rarity, i
        return f"{part} ({rarity})"
    return G(f"item@name@{i}", lang) or G(row.get("name", ""), lang) or i


ITEMS = T.rows("item_*@item.db")


def item_kind(i, lang):
    """Own words for a background item, told apart by what its English description says it decorates."""
    d = T.text("en").get((ITEMS.get(i) or {}).get("desc") or "") or ""
    if ITEMS.get(i, {}).get("item_type") == "ITEM_STYLE":
        if "Save Data" in d:
            return L["bg_sd"][lang]
        if "ID Card" in d:
            return L["bg_id"][lang]
    return None


def items_cell(pairs, lang):
    pairs = [(i, c) for i, c in pairs if i not in ("-1", "", "none", None) and c not in ("-1", "0", "", None)]
    names = [item(i, lang) for i, _ in pairs]
    out = []
    for (i, c), n in zip(pairs, names):
        k = item_kind(i, lang) if names.count(n) > 1 else None
        out.append(f"{n} ({k}) ×{S.num(c)}" if k else f"{n} ×{S.num(c)}")
    return ", ".join(out)


def card_name(cid, lang):
    if cid in B.cards:
        return B.card_name(cid, tl(lang)) or B.card_name(cid, "en")
    return G(f"card@name@{cid}", lang) or cid


def rows(pattern):
    return T.rows(pattern)


def ids(v):
    return [x for x in (v or "").strip("[]").split(",") if x]


def table(head, body):
    return ["| " + " | ".join(head) + " |", "|" + " --- |" * len(head)] + ["| " + " | ".join(str(c) for c in r) + " |" for r in body]


def cell(s):
    return (s or "").replace("|", "／").replace("\n", " ")


def slugify(s):
    return re.sub(r"-+", "-", re.sub(r"[^a-z0-9]+", "-", s.lower().replace("'", "").replace("\u2019", ""))).strip("-")


def link(slug, lang):
    return f"{S.prefix(lang)}/{slug}/"


# ---------- tables ----------

UPDATES = json.loads((ROOT / "records" / "updates.json").read_text())["updates"]
SEASON_NOTICES = {int(row["season"].split("-")[-1]): row["notice"] for row in UPDATES if row.get("chaos")}
TOWER_NOTICE, = (row["notice"] for row in UPDATES if "top_menu@scene_name@page_tower_main" in row["modes"])
BASE_CHAOS = {"chaos_01", "chaos_02", "chaos_03", "chaos_04", "chaos_05"}
SEASON_CHAOS = {"chaos_06": 1, "chaos_07": 2, "chaos_08": 3, "chaos_09": 4, "chaos_10": 5}
CHAOS = sorted(
    (r for r in rows("chaos@chaos.db").values() if r["id"] in BASE_CHAOS or
     SEASON_CHAOS.get(r["id"]) in SEASON_NOTICES),
    key=lambda r: int(r["sort"]),
)
for chaos in CHAOS:
    season = SEASON_CHAOS.get(chaos["id"])
    if season is not None and chaos["link_savedata_season_id"] != f"savedata_s{season:02d}":
        raise ValueError(f"Changed Save Data season for {chaos['id']}")
EXP = rows("chaos_exploration@chaos_exploration.db")
DISC = rows("chaos_exploration@discovery.db")
COLL = rows("chaos_collection@chaos_collection.db")
C_ENC = rows("chaos_collection_encounter@chaos_collection_encounter.db")
C_MON = rows("chaos_collection_monster@chaos_collection_monster.db")
C_BOSS = rows("chaos_collection_boss@chaos_collection_boss.db")
C_REL = rows("chaos_collection_relic@chaos_collection_relic.db")
C_CARD = rows("chaos_collection_card@chaos_collection_card.db")
C_FATE = rows("chaos_collection_fate@chaos_collection_fate.db")
C_RW = rows("chaos_collection_reward@chaos_collection_reward.db")
ENC = rows("encounter(*)@encounter.db")
OPT = rows("encounter(*)@encounter_option.db")
EFF = rows("encounter(*)@encounter_option_eff.db")
ERW = rows("encounter_reward(*)@encounter_reward.db")
MON = rows("monster(*)@monster.db")
RELIC = rows("relic*@relic.db")
FATE = rows("fate*@fate.db")
TIER = rows("tier_monster_stat@tier_monster_stat.db")
UNLOCK = rows("story_map(story)@unlock_condition_state.db") | rows("unlock_condition_state@unlock_condition_state.db")
STORY_NODES = rows("story_map(story)@story_map_node.db")
TITLES = rows("account_title@account_title.db")
RELEASED = B.RELEASED

OPTS = defaultdict(list)
for o in OPT.values():
    OPTS[o.get("link_encounter_id")].append(o)


def level_of(tier):
    r = TIER.get(tier)
    return r["monster_level"] if r else ""


def unlock(cond_ids, lang):
    """Resolve one unlock condition or a client list of prerequisite clears."""
    out = []
    for c in ids(cond_ids) if cond_ids and cond_ids.startswith("[") else [cond_ids] if cond_ids else []:
        r = UNLOCK.get(c)
        if not r:
            continue
        if r["condition_type"] == "ACCOUNT_LEVEL":
            out.append(W("acc_lv", lang, n=r["condition_value"]))
        elif c in TITLES:
            out.append(G(TITLES[c]["account_title_name"], lang))
        elif r["condition_type"] == "ASSAULT_CONTENT_CLEAR":
            out.append(W("prev_clear", lang))
        elif r["condition_type"] == "STORY_CLEAR":
            node_id = r["condition_multiple_link"]
            if node_id in BND:
                ch = next(ch for ch in BCH.values() if node_id.startswith(ch["link_story_map_node_key"] + "_"))
                mode = next(mode_name(key, lang) for prefix, key in MODES if ch["id"].startswith(prefix))
                stage = f"{mode} {ch['number']}-{G(BND[node_id]['code_title'], lang)}"
            else:
                node = STORY_NODES[node_id]
                stage = G(node["name"], lang)
                if not stage:
                    raise ValueError(f"Unnamed story prerequisite {node_id}")
            out.append(W("clear_gate", lang, stage=stage))
    return ", ".join(x for x in out if x)


# ---------- labels the site writes ----------

L = {
    "applies": S.L["applies"],
    "acc_lv": {"en": "Account Lv. {n}", "zh-TW": "帳號 Lv.{n}", "zh-CN": "账号 Lv.{n}", "ja": "アカウント Lv.{n}", "ko": "계정 Lv.{n}"},
    "prev_clear": {"en": "previous level cleared", "zh-TW": "通關前一難度", "zh-CN": "通关前一难度", "ja": "前の難易度をクリア", "ko": "이전 난이도 클리어"},
    "chaos": {"en": "Chaos", "zh-TW": "卡厄思", "zh-CN": "卡厄思", "ja": "カオス", "ko": "카오스"},
    "size": {"en": "Size", "zh-TW": "規模", "zh-CN": "规模", "ja": "規模", "ko": "규모"},
    "sizes": {"CHAOS_S": {"en": "S", "zh-TW": "S", "zh-CN": "S", "ja": "S", "ko": "S"}, "CHAOS_M": {"en": "M", "zh-TW": "M", "zh-CN": "M", "ja": "M", "ko": "M"}, "CHAOS_XL": {"en": "XL", "zh-TW": "XL", "zh-CN": "XL", "ja": "XL", "ko": "XL"}},
    "season": {"en": "Season", "zh-TW": "賽季", "zh-CN": "赛季", "ja": "シーズン", "ko": "시즌"},
    "fact": S.L["fact"],
    "level": {"en": "Level", "zh-TW": "等級", "zh-CN": "等级", "ja": "レベル", "ko": "레벨"},
    "next": {"en": "Points to next level", "zh-TW": "升至下一級所需點數", "zh-CN": "升至下一级所需点数", "ja": "次のレベルまでのポイント", "ko": "다음 레벨까지 포인트"},
    "total": {"en": "Total points", "zh-TW": "累計點數", "zh-CN": "累计点数", "ja": "累計ポイント", "ko": "누적 포인트"},
    "reward": {"en": "Reward", "zh-TW": "獎勵", "zh-CN": "奖励", "ja": "報酬", "ko": "보상"},
    "rewards": {"en": "Rewards", "zh-TW": "獎勵", "zh-CN": "奖励", "ja": "報酬", "ko": "보상"},
    "type": {"en": "Type", "zh-TW": "類型", "zh-CN": "类型", "ja": "種類", "ko": "종류"},
    "name": B.L["name"],
    "rarity": B.L["rarity"],
    "points": {"en": "Exploration Points", "zh-TW": "探索點數", "zh-CN": "探索点数", "ja": "探査ポイント", "ko": "탐사 포인트"},
    "no": {"en": "No.", "zh-TW": "編號", "zh-CN": "编号", "ja": "No.", "ko": "번호"},
    "kinds": {"FATE": {"en": "Fate", "zh-TW": "命運", "zh-CN": "命运", "ja": "運命", "ko": "운명"},
              "CARD": {"en": "Card", "zh-TW": "卡牌", "zh-CN": "卡牌", "ja": "カード", "ko": "카드"},
              "RELIC": {"en": "Equipment", "zh-TW": "裝備", "zh-CN": "装备", "ja": "装備", "ko": "장비"}},
    "enc": {"en": "Unidentified Area events", "zh-TW": "區域事件", "zh-CN": "区域事件", "ja": "エリアのイベント", "ko": "미확인 구역 이벤트"},
    "event": {"en": "Event", "zh-TW": "事件", "zh-CN": "事件", "ja": "イベント", "ko": "이벤트"},
    "options": {"en": "Options and recorded outcomes", "zh-TW": "選項與紀錄結果", "zh-CN": "选项与记录结果", "ja": "選択肢と登録された結果", "ko": "선택지와 기록된 결과"},
    "conditional": {"en": "conditional", "zh-TW": "有條件", "zh-CN": "有条件", "ja": "条件付き", "ko": "조건부"},
    "random_option": {"en": "random option", "zh-TW": "隨機選項", "zh-CN": "随机选项", "ja": "ランダム選択肢", "ko": "무작위 선택지"},
    "monsters": {"en": "Monsters", "zh-TW": "怪物", "zh-CN": "怪物", "ja": "モンスター", "ko": "몬스터"},
    "bosses": {"en": "Bosses", "zh-TW": "首領", "zh-CN": "首领", "ja": "ボス", "ko": "보스"},
    "equipment": {"en": "Equipment", "zh-TW": "裝備", "zh-CN": "装备", "ja": "装備", "ko": "장비"},
    "cards": {"en": "Cards", "zh-TW": "卡牌", "zh-CN": "卡牌", "ja": "カード", "ko": "카드"},
    "fates": {"en": "Fates", "zh-TW": "命運", "zh-CN": "命运", "ja": "運命", "ko": "운명"},
    "progress_rw": {"en": "Level of Progress rewards", "zh-TW": "達成度獎勵", "zh-CN": "达成度奖励", "ja": "達成度報酬", "ko": "달성도 보상"},
    "category": {"en": "Category", "zh-TW": "分類", "zh-CN": "分类", "ja": "分類", "ko": "분류"},
    "threshold": {"en": "Level of Progress", "zh-TW": "達成度", "zh-CN": "达成度", "ja": "達成度", "ko": "달성도"},
    "dice": {"en": "dice target {n}", "zh-TW": "骰子目標 {n}", "zh-CN": "骰子目标 {n}", "ja": "ダイス目標 {n}", "ko": "주사위 목표 {n}"},
    "fail": {"en": "on failure", "zh-TW": "失敗時", "zh-CN": "失败时", "ja": "失敗時", "ko": "실패 시"},
    "attack": {"en": "Attack", "zh-TW": "攻擊", "zh-CN": "攻击", "ja": "攻撃", "ko": "공격"},
    "info": {"en": "Information", "zh-TW": "情報", "zh-CN": "情报", "ja": "情報", "ko": "정보"},
    "battle_start": {"en": "start battle", "zh-TW": "開始戰鬥", "zh-CN": "开始战斗", "ja": "戦闘開始", "ko": "전투 시작"},
    "event_end": {"en": "end event", "zh-TW": "結束事件", "zh-CN": "结束事件", "ja": "イベント終了", "ko": "이벤트 종료"},
    "event_repeat": {"en": "repeat event", "zh-TW": "重複事件", "zh-CN": "重复事件", "ja": "イベントを繰り返す", "ko": "이벤트 반복"},
    "clear_gate": {"en": "Clear {stage}", "zh-TW": "通關 {stage}", "zh-CN": "通关 {stage}", "ja": "{stage}クリア", "ko": "{stage} 클리어"},
    "pts_list": {"en": "{a} by star grade", "zh-TW": "依星級 {a}", "zh-CN": "依星级 {a}", "ja": "星ランク別 {a}", "ko": "성급별 {a}"},
    "count": {"en": "Entries", "zh-TW": "條目", "zh-CN": "条目", "ja": "項目数", "ko": "항목 수"},
    "difficulty": {"en": "Difficulty", "zh-TW": "難度", "zh-CN": "难度", "ja": "難易度", "ko": "난이도"},
    "unlock": {"en": "Unlock", "zh-TW": "解鎖條件", "zh-CN": "解锁条件", "ja": "解放条件", "ko": "해금 조건"},
    "enemy_lv": {"en": "Enemy level", "zh-TW": "敵人等級", "zh-CN": "敌人等级", "ja": "敵レベル", "ko": "적 레벨"},
    "cost": B.L["cost"],
    "floor": {"en": "Floor", "zh-TW": "樓層", "zh-CN": "楼层", "ja": "階層", "ko": "층"},
    "floors": {"en": "Floors", "zh-TW": "樓層", "zh-CN": "楼层", "ja": "階層", "ko": "층"},
    "wave": {"en": "Wave battle", "zh-TW": "波次戰鬥", "zh-CN": "波次战斗", "ja": "ウェーブ戦", "ko": "웨이브 전투"},
    "stage_kind": {"en": "Stage", "zh-TW": "關卡", "zh-CN": "关卡", "ja": "ステージ", "ko": "스테이지"},
    "chapter": {"en": "Chapter", "zh-TW": "章節", "zh-CN": "章节", "ja": "章", "ko": "챕터"},
    "stages": {"en": "Stages", "zh-TW": "關卡數", "zh-CN": "关卡数", "ja": "ステージ数", "ko": "스테이지 수"},
    "stars": {"en": "Stars", "zh-TW": "星數", "zh-CN": "星数", "ja": "スター数", "ko": "별 수"},
    "missions": {"en": "Star missions", "zh-TW": "星級任務", "zh-CN": "星级任务", "ja": "スターミッション", "ko": "별 임무"},
    "m_win": {"en": "win", "zh-TW": "勝利", "zh-CN": "胜利", "ja": "勝利", "ko": "승리"},
    "m_turn": {"en": "win within {n} turns", "zh-TW": "{n} 回合內勝利", "zh-CN": "{n} 回合内胜利", "ja": "{n} ターン以内に勝利", "ko": "{n}턴 이내 승리"},
    "per_star": {"en": "Reward per star", "zh-TW": "每顆星獎勵", "zh-CN": "每颗星奖励", "ja": "スター 1 つの報酬", "ko": "별당 보상"},
    "clear_rw": {"en": "Clear reward", "zh-TW": "通關獎勵", "zh-CN": "通关奖励", "ja": "クリア報酬", "ko": "클리어 보상"},
    "star_rw": {"en": "Star rewards", "zh-TW": "星數獎勵", "zh-CN": "星数奖励", "ja": "スター報酬", "ko": "별 보상"},
    "mode": {"en": "Mode", "zh-TW": "模式", "zh-CN": "模式", "ja": "モード", "ko": "모드"},
    "combatant": {"en": "Combatant", "zh-TW": "戰鬥員", "zh-CN": "战斗员", "ja": "戦闘員", "ko": "전투원"},
    "mission": {"en": "Mission {n}", "zh-TW": "任務 {n}", "zh-CN": "任务 {n}", "ja": "ミッション {n}", "ko": "임무 {n}"},
    "sm_chaos": {"en": "Complete a Chaos run with {c}", "zh-TW": "以{c}完成一次卡厄思", "zh-CN": "以{c}完成一次卡厄思", "ja": "{c}でカオスを 1 回完了", "ko": "{c}(으)로 카오스 1회 완료"},
    "sm_level": {"en": "Raise {c} to Lv. {n}", "zh-TW": "{c}達到 Lv.{n}", "zh-CN": "{c}达到 Lv.{n}", "ja": "{c}を Lv.{n} にする", "ko": "{c} Lv.{n} 달성"},
    "sm_sortie": {"en": "Clear {s} with {c} in the starting team", "zh-TW": "以初始隊伍中的{c}通關{s}", "zh-CN": "以初始队伍中的{c}通关{s}", "ja": "初期編成の{c}で{s}をクリア", "ko": "시작 편성의 {c}(으)로 {s} 클리어"},
    "edit": {"en": "Edit", "zh-TW": "編輯", "zh-CN": "编辑", "ja": "編集", "ko": "편집"},
    "core": {"en": "Core spent", "zh-TW": "消耗核心", "zh-CN": "消耗核心", "ja": "消費するコア", "ko": "소모 코어"},
    "buy": {"en": "Crystals per core", "zh-TW": "每個核心的水晶價格", "zh-CN": "每个核心的水晶价格", "ja": "コア 1 つのクリスタル", "ko": "코어 1개당 크리스탈"},
    "category_edit": {"en": "Group", "zh-TW": "分組", "zh-CN": "分组", "ja": "グループ", "ko": "그룹"},
    "god": {"en": "Divine Epiphany", "zh-TW": "神之靈光一閃", "zh-CN": "神之灵光一闪", "ja": "神のヒラメキ", "ko": "신의 번뜩임"},
    "skill": {"en": "Skill", "zh-TW": "技能", "zh-CN": "技能", "ja": "スキル", "ko": "스킬"},
    "levels": {"en": "Levels", "zh-TW": "等級數", "zh-CN": "等级数", "ja": "レベル数", "ko": "레벨 수"},
    "lv_cost": {"en": "Cost per level", "zh-TW": "每級消耗", "zh-CN": "每级消耗", "ja": "レベルごとの消費", "ko": "레벨당 소모"},
    "tab": {"en": "Tab", "zh-TW": "分頁", "zh-CN": "分页", "ja": "タブ", "ko": "탭"},
    "row": {"en": "Row", "zh-TW": "列", "zh-CN": "列", "ja": "列", "ko": "줄"},
    "row_open": {"en": "Unlock cost", "zh-TW": "解鎖消耗", "zh-CN": "解锁消耗", "ja": "解放コスト", "ko": "해금 비용"},
    "codex_lv": {"en": "Codex levels", "zh-TW": "法典等級", "zh-CN": "法典等级", "ja": "コデックスのレベル", "ko": "코덱스 레벨"},
    "materials": {"en": "Materials", "zh-TW": "材料", "zh-CN": "材料", "ja": "素材", "ko": "재료"},
    "clear_score": {"en": "Clear score", "zh-TW": "通關分數", "zh-CN": "通关分数", "ja": "クリアスコア", "ko": "클리어 점수"},
    "codex_rarity": {"en": "Codices by rarity", "zh-TW": "各稀有度的法典", "zh-CN": "各稀有度的法典", "ja": "レアリティ別のコデックス", "ko": "등급별 코덱스"},
    "area": {"en": "Area", "zh-TW": "區域", "zh-CN": "区域", "ja": "エリア", "ko": "구역"},
    "entry": {"en": "Entry cost", "zh-TW": "進入消耗", "zh-CN": "进入消耗", "ja": "入場コスト", "ko": "입장 비용"},
    "hardcore": {"en": "{h}: monsters gain ATK, DEF, HP and Tenacity, dice targets rise, Elite areas appear more often; score and rewards are higher.", "zh-TW": "{h}：怪物攻擊、防禦、HP 與韌性提高，骰子目標提高，菁英區域更常出現；分數與獎勵更高。", "zh-CN": "{h}：怪物攻击、防御、HP 与韧性提高，骰子目标提高，精英区域更常出现；分数与奖励更高。", "ja": "{h}：モンスターの攻撃・防御・HP・強靭度が上がり、ダイスの目標が上がり、エリートエリアが増える。スコアと報酬は高くなる。", "ko": "{h}: 몬스터의 공격·방어·HP·강인도가 오르고 주사위 목표가 오르며 엘리트 구역이 더 자주 나온다. 점수와 보상은 더 높다."},
    "drops": {"en": "Drops shown", "zh-TW": "顯示的掉落", "zh-CN": "显示的掉落", "ja": "表示されるドロップ", "ko": "표시 드롭"},
    "bg_sd": {"en": "Save Data background", "zh-TW": "存檔資料背景", "zh-CN": "存档背景", "ja": "セーブデータの背景", "ko": "세이브 데이터 배경"},
    "bg_id": {"en": "ID Card background", "zh-TW": "身分證背景", "zh-CN": "身份证背景", "ja": "IDカードの背景", "ko": "ID 카드 배경"},
    "tier_title": {"en": "Promotion title", "zh-TW": "升階稱號", "zh-CN": "升阶称号", "ja": "昇級称号", "ko": "승급 칭호"},
}


# ---------- encounter results ----------

# Own words for each reward kind of an Unidentified Area option; {n} amount, {x} the named thing.
RES = {
    "CREDIT_VALUE": {"en": "Credits {n}", "zh-TW": "信用點數 {n}", "zh-CN": "信用点数 {n}", "ja": "クレジット {n}", "ko": "크레딧 {n}"},
    "HP_PCT": {"en": "Health {n}%", "zh-TW": "HP {n}%", "zh-CN": "HP {n}%", "ja": "HP {n}%", "ko": "HP {n}%"},
    "MAX_HP_PCT": {"en": "max Health {n}%", "zh-TW": "最大 HP {n}%", "zh-CN": "最大 HP {n}%", "ja": "最大 HP {n}%", "ko": "최대 HP {n}%"},
    "STRESS_VALUE": {"en": "Stress of all combatants {n}", "zh-TW": "所有戰鬥員壓力 {n}", "zh-CN": "所有战斗员压力 {n}", "ja": "全戦闘員のストレス {n}", "ko": "모든 전투원 스트레스 {n}"},
    "STRESS_VALUE_RAND_1": {"en": "Stress of 1 random combatant {n}", "zh-TW": "隨機 1 名戰鬥員壓力 {n}", "zh-CN": "随机 1 名战斗员压力 {n}", "ja": "ランダムな戦闘員 1 人のストレス {n}", "ko": "무작위 전투원 1명 스트레스 {n}"},
    "EQUIPMENT_ID": {"en": "equipment: {x}", "zh-TW": "裝備：{x}", "zh-CN": "装备：{x}", "ja": "装備：{x}", "ko": "장비: {x}"},
    "EQUIPMENT_RANDOM": {"en": "random equipment", "zh-TW": "隨機裝備", "zh-CN": "随机装备", "ja": "ランダムな装備", "ko": "무작위 장비"},
    "EQUIPMENT_PRE_RANDOM": {"en": "equipment", "zh-TW": "裝備", "zh-CN": "装备", "ja": "装備", "ko": "장비"},
    "REINFORCE_EQUIPMENT_PRE_RANDOM": {"en": "refined equipment", "zh-TW": "重鑄過的裝備", "zh-CN": "重铸过的装备", "ja": "再鋳造された装備", "ko": "재련된 장비"},
    "REINFORCE_EQUIPMENT_HAVE_SELECT": {"en": "refine a chosen equipment", "zh-TW": "重鑄所選裝備", "zh-CN": "重铸所选装备", "ja": "選んだ装備を再鋳造", "ko": "선택한 장비 재련"},
    "COMBATANT_SPARK_SELECT": {"en": "Epiphany for a chosen combatant", "zh-TW": "所選戰鬥員靈光一閃", "zh-CN": "所选战斗员灵光一闪", "ja": "選んだ戦闘員にヒラメキ", "ko": "선택한 전투원 번뜩임"},
    "COMBATANT_SPARK_RANDOM": {"en": "Epiphany for a random combatant ×{n}", "zh-TW": "隨機戰鬥員靈光一閃 ×{n}", "zh-CN": "随机战斗员灵光一闪 ×{n}", "ja": "ランダムな戦闘員にヒラメキ ×{n}", "ko": "무작위 전투원 번뜩임 ×{n}"},
    "R_SPARK_RANDOM": {"en": "Epiphany on {n} random card(s)", "zh-TW": "隨機 {n} 張卡牌靈光一閃", "zh-CN": "随机 {n} 张卡牌灵光一闪", "ja": "ランダムなカード {n} 枚にヒラメキ", "ko": "무작위 카드 {n}장 번뜩임"},
    "R_SPARK_SELECT": {"en": "Epiphany on {n} chosen card(s)", "zh-TW": "所選 {n} 張卡牌靈光一閃", "zh-CN": "所选 {n} 张卡牌灵光一闪", "ja": "選んだカード {n} 枚にヒラメキ", "ko": "선택한 카드 {n}장 번뜩임"},
    "ADD_R_SPARK_GOD_RANDOM": {"en": "{x} on 1 random card", "zh-TW": "隨機 1 張卡牌：{x}", "zh-CN": "随机 1 张卡牌：{x}",
                               "ja": "ランダムなカード 1 枚に{x}", "ko": "무작위 카드 1장에 {x}"},
    "ADD_R_SPARK_GOD_SELECT": {"en": "{x} on 1 chosen card", "zh-TW": "所選 1 張卡牌：{x}", "zh-CN": "所选 1 张卡牌：{x}",
                               "ja": "選んだカード 1 枚に{x}", "ko": "선택한 카드 1장에 {x}"},
    "CARD_ID": {"en": "card: {x}", "zh-TW": "卡牌：{x}", "zh-CN": "卡牌：{x}", "ja": "カード：{x}", "ko": "카드: {x}"},
    "CARD_ID_CURSE": {"en": "forced card: {x}", "zh-TW": "強制獲得卡牌：{x}", "zh-CN": "强制获得卡牌：{x}", "ja": "強制獲得カード：{x}", "ko": "강제 획득 카드: {x}"},
    "CARD_RANDOM_DESIRE": {"en": "1 random Desire Card", "zh-TW": "隨機 1 張欲望卡牌", "zh-CN": "随机 1 张欲望卡牌", "ja": "ランダムな欲望カード 1 枚", "ko": "무작위 욕망 카드 1장"},
    "CARD_REMOVE_HAVE_SELECT": {"en": "remove {n} chosen card(s)", "zh-TW": "移除所選 {n} 張卡牌", "zh-CN": "移除所选 {n} 张卡牌", "ja": "選んだカード {n} 枚を除去", "ko": "선택한 카드 {n}장 제거"},
    "CARD_REMOVE_HAVE_RANDOM": {"en": "remove random cards", "zh-TW": "隨機移除卡牌", "zh-CN": "随机移除卡牌", "ja": "ランダムにカードを除去", "ko": "무작위 카드 제거"},
    "CARD_TRANSFORM_HAVE_SELECT": {"en": "convert a chosen card", "zh-TW": "轉換所選卡牌", "zh-CN": "转换所选卡牌", "ja": "選んだカードを変換", "ko": "선택한 카드 변환"},
    "CARD_TRANSFORM_HAVE_PRE_SELECT": {"en": "convert a chosen card", "zh-TW": "轉換所選卡牌", "zh-CN": "转换所选卡牌", "ja": "選んだカードを変換", "ko": "선택한 카드 변환"},
    "CARD_TRANSFORM_HAVE_SELECT_ID": {"en": "convert a chosen card into {x}", "zh-TW": "將所選卡牌轉換為{x}", "zh-CN": "将所选卡牌转换为{x}", "ja": "選んだカードを{x}に変換", "ko": "선택한 카드를 {x}(으)로 변환"},
    "CARD_COPY_HAVE_SELECT": {"en": "duplicate {n} chosen card(s)", "zh-TW": "複製所選 {n} 張卡牌", "zh-CN": "复制所选 {n} 张卡牌", "ja": "選んだカード {n} 枚を複製", "ko": "선택한 카드 {n}장 복제"},
    "CARD_COPY_HAVE_SELECT_TABOO": {"en": "duplicate {n} chosen card(s), Forbidden Cards included", "zh-TW": "複製所選 {n} 張卡牌（含禁忌卡牌）", "zh-CN": "复制所选 {n} 张卡牌（含禁忌卡牌）", "ja": "選んだカード {n} 枚を複製（禁忌カードを含む）", "ko": "선택한 카드 {n}장 복제(금기 카드 포함)"},
    "CARD_COPY_SELECT_3_1": {"en": "duplicate 1 of 3 random cards", "zh-TW": "隨機 3 張卡牌選 1 複製", "zh-CN": "随机 3 张卡牌选 1 复制", "ja": "ランダムなカード 3 枚から 1 枚を複製", "ko": "무작위 카드 3장 중 1장 복제"},
    "CARD_COPY_CHAR_SELECT_3_1": {"en": "choose a combatant, duplicate 1 of 3 of its cards", "zh-TW": "選擇戰鬥員，從其 3 張卡牌選 1 複製", "zh-CN": "选择战斗员，从其 3 张卡牌选 1 复制", "ja": "戦闘員を選び、そのカード 3 枚から 1 枚を複製", "ko": "전투원을 골라 그 카드 3장 중 1장 복제"},
    "FATE_ID": {"en": "Fate: {x}", "zh-TW": "命運：{x}", "zh-CN": "命运：{x}", "ja": "運命：{x}", "ko": "운명: {x}"},
    "STAGE_CS": {"en": "a battle effect", "zh-TW": "戰鬥效果", "zh-CN": "战斗效果", "ja": "戦闘効果", "ko": "전투 효과"},
    "NB_EFF": {"en": "a battle effect", "zh-TW": "戰鬥效果", "zh-CN": "战斗效果", "ja": "戦闘効果", "ko": "전투 효과"},
    "STAGE_PARAMETER_ADD": {"en": "an event counter {n}", "zh-TW": "事件計數 {n}", "zh-CN": "事件计数 {n}", "ja": "イベントカウンター {n}", "ko": "이벤트 카운터 {n}"},
    "EXTRA_AREA_ENTER": {"en": "enter a Dimensional Tunnel", "zh-TW": "進入次元隧道", "zh-CN": "进入次元隧道", "ja": "次元トンネルに入る", "ko": "차원 터널 진입"},
    "EXTRA_AREA_EXIT": {"en": "leave a Dimensional Tunnel", "zh-TW": "離開次元隧道", "zh-CN": "离开次元隧道", "ja": "次元トンネルを出る", "ko": "차원 터널 탈출"},
}
CARD_CHOICE = {
    "en": "choose 1 of {n} random cards ({x})", "zh-TW": "從隨機 {n} 張卡牌中選 1 張（{x}）",
    "zh-CN": "从随机 {n} 张卡牌中选 1 张（{x}）", "ja": "ランダムなカード {n} 枚から 1 枚選択（{x}）",
    "ko": "무작위 카드 {n}장 중 1장 선택({x})",
}
FULL_POOL_CHOICE = {
    "en": "choose 1 from the full pool ({x})", "zh-TW": "從全部{x}中選 1 張", "zh-CN": "从全部{x}中选 1 张",
    "ja": "全{x}から 1 枚選択", "ko": "전체 {x} 중 1장 선택",
}


def reward_pool(rw, kind, lang):
    ident = rw["reward_multiple_link"]
    tx = T.text(tl(lang) or "en")
    name = strip(tx.get(f"{kind}_filter@name@{ident}"))
    # This pinned equipment pool has no label. The generic outcome still states what it grants.
    if not name and (kind, ident) != ("relic", "dbid_equ_inv_u"):
        raise ValueError(f"Missing {kind} pool label for {rw['id']} ({lang})")
    return name


def epiphany_name(rw, lang):
    tx = T.text(tl(lang) or "en")
    # Only the colored Epiphany name is a term. The rest of the tooltip is a sentence.
    names = re.findall(r"<#FFB027>([^<>]+)</>", tx.get(rw["alter_tooltip"], ""))
    name = names[0].strip() if len(names) == 1 else None
    if not name:
        raise ValueError(f"Missing Epiphany name for {rw['id']} ({lang})")
    return name


SIGNED = {"CREDIT_VALUE", "HP_PCT", "MAX_HP_PCT", "STRESS_VALUE", "STRESS_VALUE_RAND_1", "STAGE_PARAMETER_ADD"}


def named(rtype, link, lang):
    if rtype == "EQUIPMENT_ID":
        r = RELIC.get(link)
        return G(r["name"], lang) if r else None
    if rtype in ("CARD_ID", "CARD_ID_CURSE", "CARD_TRANSFORM_HAVE_SELECT_ID"):
        return card_name(link, lang)
    if rtype == "FATE_ID":
        r = FATE.get(link)
        return G(r["name"], lang) if r else None
    return None


def result(eff_id, lang, unknown):
    """The results of one option effect in the page's language; a reward kind without own words is counted in `unknown`."""
    ef = EFF.get(eff_id or "")
    if not ef:
        return "—"
    out = []
    for i in range(5):
        if ef.get(f"reward{i}_type") != "REWARD_ID":
            continue
        rw = ERW.get(ef.get(f"reward{i}_multiple_link"))
        if not rw:
            unknown["missing reward row"] += 1
            continue
        t = rw["reward_type"]
        n = rw["amount_min"] if rw["amount_min"] == rw["amount_max"] else f"{rw['amount_min']}–{rw['amount_max']}"
        if t in ("CARD_SELECT_1_3", "CARD_SELECT_1_N"):
            pool = reward_pool(rw, "card", lang)
            wording = CARD_CHOICE
            if n == "99":
                # This tooltip describes the full pool, not a literal 99 cards.
                if rw["id"] != "get_sel_neutral_r_l_1_99" or "all Neutral Rare" not in (G(rw["alter_tooltip"], "en") or ""):
                    raise ValueError(f"Unverified full card pool for {rw['id']}")
                wording = FULL_POOL_CHOICE
            out.append(wording[lang].format(n=n, x=pool))
            continue
        if t in ("ADD_R_SPARK_GOD_RANDOM", "ADD_R_SPARK_GOD_SELECT"):
            if n != "1":
                raise ValueError(f"Unexpected Epiphany card count for {rw['id']}: {n}")
            out.append(RES[t][lang].format(x=epiphany_name(rw, lang)))
            continue
        if t not in RES:
            unknown[t] += 1
            continue
        if t in SIGNED and rw["amount_min"] == rw["amount_max"]:
            v = int(rw["amount_min"])
            n = f"+{v}" if v > 0 else f"−{-v}"
        link_id = rw["reward_multiple_link"]
        if t == "CARD_TRANSFORM_HAVE_SELECT_ID":
            link_id = rw.get("opt2_multiple_link") if rw.get("opt2_multiple_link") not in (None, "none") else link_id
        x = named(t, link_id, lang)
        if "{x}" in RES[t][lang] and not x:
            unknown[t + " (unnamed)"] += 1
            continue
        wording = RES[t][lang].format(n=n, x=x)
        if t in ("CARD_COPY_SELECT_3_1", "CARD_COPY_CHAR_SELECT_3_1"):
            pool = reward_pool(rw, "card", lang)
        elif t in ("EQUIPMENT_PRE_RANDOM", "EQUIPMENT_RANDOM", "REINFORCE_EQUIPMENT_PRE_RANDOM"):
            pool = reward_pool(rw, "relic", lang)
        else:
            pool = None
        if pool:
            if t == "EQUIPMENT_PRE_RANDOM":
                wording = pool
            else:
                wrapper = "（{}）" if lang in ("zh-TW", "zh-CN", "ja") else " ({})"
                wording += wrapper.format(pool)
        out.append(wording)
    for field in ("overview_eff_desc", "add_eff_desc"):
        event = ef[field].removeprefix("encounter_option_eff_")
        if event in ("battle_start", "event_end", "event_repeat"):
            outcome = W(event, lang)
            if outcome not in out:
                out.append(outcome)
    return "; ".join(out) or "—"


def options_cell(enc_id, lang, unknown):
    lines = []
    for o in sorted(OPTS[enc_id], key=lambda o: int(o.get("order") or 0)):
        kind = o["option_type"]
        if kind == "END":
            continue
        if kind == "INFORM":
            lines.append(W("info", lang))
            continue
        head = W("attack", lang) if kind == "ATTACK" else str(o["order"])
        if SHOW_OPTION_LABELS and kind != "ATTACK":
            lab = G(o.get("simple_flavor_text"), lang)
            head = f"{head} {lab}" if lab else head
        res = result(o.get("success_link_encounter_option_eff_id"), lang, unknown)
        fail = o.get("fail_link_encounter_option_eff_id")
        if o.get("dice_value") not in (None, "", "-1", "0") and fail not in (None, "", "none"):
            res = f"{W('dice', lang, n=o['dice_value'])}: {res}; {W('fail', lang)}: {result(fail, lang, unknown)}"
        notes = []
        if o["appear_link_encounter_trigger_id"] != "[]" or o["select_link_nb_condition_id"] != "[]":
            notes.append(W("conditional", lang))
        if o["select_type"] in ("RANDOM", "RANDOM_1"):
            notes.append(W("random_option", lang))
        qualifier = f" ({', '.join(notes)})" if notes else ""
        lines.append(f"{head}{qualifier}. {res}")
    # Keep range markers out of GFM strikethrough and separate choices in plain text.
    return "<br> ".join(cell(x).replace("~", "～") for x in lines)


# ---------- common page parts ----------

def text_src(lang):
    return S.text_src(lang)


def page(title, desc, caveat, tables, aliases, body, lang, extra_sources=()):
    srcs = [S.src(tables), text_src(lang), *extra_sources]
    return S.page(title, desc, caveat, srcs, aliases, body, lang).rstrip() + "\n"


def chaos_name(c, lang):
    return strip(EN.word(c["title"], lang))


def enemy_link(r, lang):
    key = MON[r["link_monster_id"]]["name"]
    return f"[{cell(strip(EN.word(key, lang)))}]({EN.path(key, lang)})"


def zone_slug(c):
    return "systems/explore-" + slugify(T.text("en")[c["title"]])


# ---------- checks against help text ----------

def check():
    """Numbers the client's help and UI texts state, against the tables that hold them; stops on a difference."""
    en = T.text("en")
    bad = []
    # Sortie: entry cost and hardcore bonus as the UI states them
    meta = {r["id"]: r.get("value") for r in rows("assault_constant_meta@assault_constant_meta.db").values()}
    if meta["assault_currency_enter_id"] != "2000002":
        bad.append(("sortie entry item", meta["assault_currency_enter_id"]))
    # Spiral Tower: weekly limit
    td = rows("tower_define@tower_define.db")["spiral_tower_01"]
    if td["limit_type"] != "LIMIT_WEEK":
        bad.append(("tower limit type", td["limit_type"]))
    tm = {r["id"]: r.get("value") for r in rows("tower_constant_meta@tower_constant_meta.db").values()}
    if f"Area {tm['floor_type_challenge']}" not in en["ui_tower_exploration_msg_reset_lock"] or f"Area {tm['floor_type_challenge']}" not in strip(en["ui_tower_team_popup_content"]):
        bad.append(("tower challenge floor", tm["floor_type_challenge"]))
    if "for the first time" not in en["ui_tower_reward_popup_content"]:
        bad.append(("tower reward wording", "changed"))
    # Save Data missions: the mission titles carry the same level and kind as savedata_mission
    for m in rows("savedata_entity@savedata_mission.db").values():
        t = strip(en.get(m["id"] + "_title") or "")
        if m["condition_type"] == "CHAR_LEVEL_UP__ID_LEVEL" and ids(m["opt_2"])[0] not in t:
            bad.append((m["id"], t))
        if m["condition_type"] == "ASSAULT_CLEAR_START_OWNCHAR__ID" and "Sortie" not in t:
            bad.append((m["id"], t))
        if m["condition_type"] == "CONTENT_CLEAR_OWNCHAR__OWNCHAR_CONTENT" and "Chaos" not in t:
            bad.append((m["id"], t))
    # Battle Missions: the turn limits the mission names state
    cond = rows("story_map_condition@story_map_condition.db")
    for n in rows("story_map(battle)@story_map_node.db").values():
        for i in (1, 2, 3):
            c = cond.get(n.get(f"mission_{i}_link_story_map_condition_id") or "")
            if c and c["condition_type"] == "CLEAR_STORY_SAVEDATA_BATTLE__TURN_ID":
                t = strip(en.get(c["condition_name"]) or "")
                if f"{ids(c['opt_1'])[0]} turns" not in t:
                    bad.append((c["id"], t))
    # Zero System: the difficulty titles carry the level_number of zero_orb_chaos_level
    for r in rows("zero_orb_chaos_level@zero_orb_chaos_level.db").values():
        if strip(en.get(r["chaos_level_title"]) or "").split()[-1] != r["level_number"]:
            bad.append((r["id"], en.get(r["chaos_level_title"])))
    # Sortie: the help names the effects of Hardcore that the page lists
    hc = " ".join(strip(en[f"ui_assault_hardcore_guide_{i}_content"]) for i in (2, 3, 4))
    if not all(w in hc for w in ("Tenacity", "Attack, Defense, and Health", "dice roll is increased", "Elite Battle Areas is increased")):
        bad.append(("hardcore help", "wording changed"))
    # Dice: the help says a roll meeting or exceeding the target succeeds
    if "meets or exceeds the target number" not in strip(en["tt_pg@desc@050"]):
        bad.append(("dice help", "wording changed"))
    # Exploration: the help says Exploration Records unlock at Exploration Archive levels
    if "Exploration Records" not in strip(en["ui_exploration_tooltip_desc_2"]):
        bad.append(("exploration help", "wording changed"))
    if "180-point Faint Memory" not in strip(en["tt_pg@desc@savedata@020"]):
        bad.append(("Save Data editing point limit", "wording changed"))
    if bad:
        raise SystemExit(f"explore: help text and tables differ: {bad[:10]}")


# ---------- Exploration Archive levels ----------

def zone_levels(c):
    return sorted((r for r in EXP.values() if r["id"].startswith(c["link_chaos_exploration_key"] + "_")), key=lambda r: int(r["level"]))


def levels_page(lang):
    sig = {json.dumps([(r["next_point"], r["reward_link_item_id"], r["reward_item_count"]) for r in zone_levels(c)]) for c in CHAOS}
    assert len(sig) == 1, "the Chaos have different level tables: write one table per Chaos"
    lv = zone_levels(CHAOS[0])
    title = L["lv_title"][lang]
    body = [f"## {W('lv_h', lang)}", ""]
    acc = 0
    trs = []
    for r in lv:
        trs.append([r["level"], r["next_point"] if r != lv[-1] else "", acc, items_cell([(r["reward_link_item_id"], r["reward_item_count"])], lang)])
        acc += int(r["next_point"])
    body += table([W("level", lang), W("next", lang), W("total", lang), G("ui_chaos_exploration_reward", lang)], trs)
    body += ["", f"## {G('ui_chaos_exploration_discovery_reward', lang)}", ""]
    trs = []
    for c in CHAOS:
        for r in zone_levels(c):
            d = DISC.get(r.get("link_discovery_id") or "")
            if not d:
                continue
            k, x = d["discovery_type"], d["discovery_multiple_link"]
            nm = G(RELIC[x]["name"], lang) if k == "RELIC" and x in RELIC else G(FATE[x]["name"], lang) if k == "FATE" and x in FATE else card_name(x, lang) if k == "CARD" else None
            trs.append([f"[{chaos_name(c, lang)}]({link(zone_slug(c), lang)})", r["level"], L["kinds"][k][lang], cell(nm)])
    body += table([W("chaos", lang), W("level", lang), W("type", lang), W("name", lang)], trs)
    total = sum(int(r["next_point"]) for r in lv[:-1])
    ndisc = sum(1 for c in CHAOS for r in zone_levels(c) if r.get("link_discovery_id") in DISC)
    desc = W("lv_desc", lang, n=len(lv), c=len(CHAOS))
    cav = W("lv_cav", lang, t=total, d=ndisc)
    aliases = [L["lv_title"][l2] for l2 in LANGS] + [G("ui_chaos_exploration_discovery_reward", l2) for l2 in LANGS]
    return page(title, desc, cav, "chaos, chaos_exploration, discovery, relic, fate, card, item", aliases, body, lang,
                EN.sources([c["title"] for c in CHAOS]))


L.update({
    "lv_title": {"en": "Exploration Archive levels", "zh-TW": "探索度等級", "zh-CN": "探索度等级", "ja": "探査度レベル", "ko": "탐사도 레벨"},
    "lv_h": {"en": "Levels and rewards", "zh-TW": "等級與獎勵", "zh-CN": "等级与奖励", "ja": "レベルと報酬", "ko": "레벨과 보상"},
    "lv_desc": {"en": "Each of the {c} Chaos has a {n}-level Exploration Archive, raised by Exploration Points from Star Memory.", "zh-TW": "{c} 個卡厄思各有 {n} 級探索度，以星辰記憶收集獲得的探索點數提升。", "zh-CN": "{c} 个卡厄思各有 {n} 级探索度，以星辰记忆收集获得的探索点数提升。", "ja": "{c} のカオスにはそれぞれ {n} レベルの探査度があり、星の記憶の収集で得る探査ポイントで上がる。", "ko": "카오스 {c}곳은 각각 {n}레벨의 탐사도가 있으며, 별의 기억 수집으로 얻는 탐사 포인트로 오른다."},
    "lv_cav": {"en": "All Chaos share one level table ({t} points to the last level); their {d} Exploration Records differ.",
               "zh-TW": "所有卡厄思共用同一張等級表（升至最高級共 {t} 點）；{d} 項探索紀錄各不相同。",
               "zh-CN": "所有卡厄思共用同一张等级表（升至最高级共 {t} 点）；{d} 项探索纪录各不相同。",
               "ja": "レベル表は全カオス共通（最大レベルまで {t} ポイント）で、探査記録 {d} 件はカオスごとに異なる。",
               "ko": "레벨 표는 모든 카오스가 같고(최고 레벨까지 {t}포인트), 탐사 기록 {d}건은 카오스마다 다르다."},
})


# ---------- one Star Memory page per Chaos ----------

def coll_rows(table_rows, c):
    key = c["link_chaos_collection_key"] + "_"
    return sorted((r for r in table_rows.values() if r["id"].startswith(key)), key=lambda r: int(r["id"].rsplit("_", 1)[1]))


def zone_page(c, lang):
    unknown = Counter()
    name = chaos_name(c, lang)
    body = []
    enc = coll_rows(C_ENC, c)
    body += [f"## {W('enc', lang)}", ""]
    trs = []
    for r in enc:
        e = ENC[r["link_encounter_id"]]
        trs.append([int(r["id"].rsplit("_", 1)[1]), cell(G(e["name"], lang)), r["point"], options_cell(e["id"], lang, unknown)])
    for i in range(0, len(trs), 12):
        section = trs[i:i + 12]
        body += [f"### {W('enc', lang)} {section[0][0]}–{section[-1][0]}", ""]
        body += table([W("no", lang), W("event", lang), W("points", lang), W("options", lang)], section) + [""]
    mons = [r for r in coll_rows(C_MON, c) if r["hide"] == "NO"]
    if mons:
        body += ["", f"## {W('monsters', lang)}", ""]
        body += table([W("name", lang), W("points", lang)], [[enemy_link(r, lang), r["point"]] for r in mons])
    boss = [r for r in coll_rows(C_BOSS, c) if r["hide"] == "NO"]
    if boss:
        body += ["", f"## {W('bosses', lang)}", ""]
        body += table([W("name", lang), W("points", lang)], [[enemy_link(r, lang), r["point"]] for r in boss])
    rel = coll_rows(C_REL, c)
    if rel:
        pts = {r["point"] for r in rel}
        body += ["", f"## {W('equipment', lang)}", ""]
        if len(pts) == 1:
            p = " / ".join(ids(next(iter(pts))))
            body += table([W("name", lang), W("rarity", lang)], [[cell(G(RELIC[r["link_relic_id"]]["name"], lang)), S.g("rarity_" + RELIC[r["link_relic_id"]]["rarity"].split("_", 1)[1].lower(), lang) or ""] for r in rel if r["link_relic_id"] in RELIC])
            body += ["", f"- {W('points', lang)}: {W('pts_list', lang, a=p)}"]
        else:
            body += table([W("name", lang), W("points", lang)], [[cell(G(RELIC[r["link_relic_id"]]["name"], lang)), " / ".join(ids(r["point"]))] for r in rel if r["link_relic_id"] in RELIC])
    cards = coll_rows(C_CARD, c)
    if cards:
        body += ["", f"## {W('cards', lang)}", ""] + [f"- {cell(card_name(r['link_card_id'], lang))}" for r in cards]
    fates = coll_rows(C_FATE, c)
    if fates:
        body += ["", f"## {W('fates', lang)}", ""] + [f"- {cell(G(FATE[r['link_fate_id']]['name'], lang))}" for r in fates if r["link_fate_id"] in FATE]
    # Level of Progress rewards: 9999 marks a reward that cannot be reached, so a category with only those has none
    rw = defaultdict(list)
    for r in C_RW.values():
        if r["id"].startswith(c["link_chaos_collection_key"] + "_") and r["total_star_count"] != "9999":
            rw[r["id"].rsplit("_", 1)[0].split("_", 2)[2]].append(r)
    if rw:
        cat = {"encounter": W("enc", lang), "monster": W("monsters", lang), "boss": W("bosses", lang), "relic": W("equipment", lang)}
        body += ["", f"## {W('progress_rw', lang)}", ""]
        trs = []
        for k in ("encounter", "monster", "boss", "relic"):
            for r in sorted(rw.get(k, []), key=lambda r: int(r["total_star_count"])):
                trs.append([cat[k], r["total_star_count"], items_cell([(r[f"reward_{i}_link_item_id"], r[f"item_{i}_count"]) for i in range(1, 5)], lang)])
        body += table([W("category", lang), W("threshold", lang), W("rewards", lang)], trs)
    body += ["", W("zone_notation", lang)]
    title = W("zone_title", lang, c=name)
    desc = W("zone_desc", lang, c=name, e=len(enc), m=len(mons), b=len(boss), r=len(rel))
    cav = W("zone_cav", lang)
    aliases = [W("zone_title", l2, c=chaos_name(c, l2)) for l2 in LANGS]
    zone_page.unknown.update(unknown)
    return page(title, desc, cav, "chaos_collection, chaos_collection_encounter, chaos_collection_monster, chaos_collection_boss, chaos_collection_relic, chaos_collection_card, chaos_collection_fate, chaos_collection_reward, encounter, encounter_option, encounter_option_eff, encounter_reward, monster, relic, fate, card, item", aliases, body, lang,
                EN.sources([c["title"], *(MON[r["link_monster_id"]]["name"] for r in mons + boss)]))


zone_page.unknown = Counter()

L.update({
    "zone_notation": {"en": "Option numbers are ordering values within an event. A dash marks a branch with no specified reward or action.", "zh-TW": "選項號碼是事件內的識別序號。破折號表示分支沒有指定的獎勵或動作。", "zh-CN": "选项号码是事件内的识别序号。破折号表示分支没有指定的奖励或动作。", "ja": "選択肢の番号はイベント内の識別番号。ダッシュは報酬や行動の指定がない分岐を表す。", "ko": "선택지 번호는 이벤트 내 식별 번호다. 대시는 보상이나 행동이 지정되지 않은 분기를 뜻한다."},
    "zone_title": {"en": "{c} Star Memory", "zh-TW": "{c}星辰記憶", "zh-CN": "{c}星辰记忆", "ja": "{c}の星の記憶", "ko": "{c} 별의 기억"},
    "zone_desc": {"en": "{c}'s Star Memory records {e} events, {m} monsters, {b} bosses and {r} equipment.", "zh-TW": "{c}的星辰記憶有 {e} 個區域事件、{m} 種怪物、{b} 名首領與 {r} 件裝備。", "zh-CN": "{c}的星辰记忆有 {e} 个区域事件、{m} 种怪物、{b} 名首领与 {r} 件装备。", "ja": "{c}の星の記憶にはエリアのイベント {e}、モンスター {m}、ボス {b}、装備 {r} が載る。", "ko": "{c}의 별의 기억에는 미확인 구역 이벤트 {e}개, 몬스터 {m}종, 보스 {b}명, 장비 {r}개가 있다."},
    "zone_cav": {"en": "Some options appear only under conditions; a dice option succeeds when the roll meets or exceeds its target.",
                 "zh-TW": "部分選項只在特定條件下出現；擲骰選項在點數達到或超過目標時成功。",
                 "zh-CN": "部分选项只在特定条件下出现；掷骰选项在点数达到或超过目标时成功。",
                 "ja": "一部の選択肢は条件を満たしたときだけ現れる。ダイスの選択肢は出目が目標以上で成功する。",
                 "ko": "일부 선택지는 조건을 만족할 때만 나타나며, 주사위 선택지는 눈이 목표 이상이면 성공한다."},
})


# ---------- Chaos Manifestation ----------

EMB = rows("embody_chaos_define@embody_chaos_define.db")
EMB_L = rows("embody_chaos_list@embody_chaos_list.db")
EMB_R = rows("embody_chaos_reward@embody_chaos_reward.db")


def manifestation_page(lang):
    body = []
    for d in sorted(EMB.values(), key=lambda r: int(r["sort"])):
        c = next(x for x in CHAOS if x["id"] == d["link_chaos_id"])
        body += [f"## {chaos_name(c, lang)}", "", f"- [{W('zone_title', lang, c=chaos_name(c, lang))}]({link(zone_slug(c), lang)})", ""]
        trs = []
        for r in sorted((x for x in EMB_L.values() if x["link_embody_chaos_define_id"] == d["id"]), key=lambda r: int(r["level"])):
            # embody_chaos_reward and the display counts are left out: no table or help text states when they are given
            shown = ", ".join(dict.fromkeys(item(r[f"display_{i}_link_item_id"], lang) for i in range(1, 6) if r.get(f"display_{i}_link_item_id") not in (None, "", "-1")))
            trs.append([r["level"], unlock(r["link_unlock_condition_state_id"], lang), level_of(r["link_tier_monster_stat_id"]), cell(shown)])
        body += table([W("difficulty", lang), W("unlock", lang), W("enemy_lv", lang), W("drops", lang)], trs) + [""]
    title = G("top_menu@scene_name@scene_ai_zero_chaos", lang)
    n = len(EMB)
    counts = Counter(r["link_embody_chaos_define_id"] for r in EMB_L.values())
    assert set(counts) == EMB.keys() and len(set(counts.values())) == 1
    desc = W("emb_desc", lang, n=n, d=next(iter(counts.values())))
    aliases = [G("top_menu@scene_name@scene_ai_zero_chaos", l2) for l2 in LANGS]
    return page(title, desc, W("emb_cav", lang), "embody_chaos_define, embody_chaos_list, tier_monster_stat, unlock_condition_state, story_map_node, item", aliases, body, lang,
                EN.sources([next(c["title"] for c in CHAOS if c["id"] == d["link_chaos_id"]) for d in EMB.values()]))


L.update({
    "emb_desc": {"en": "Chaos Manifestation replays {n} Chaos, each at {d} difficulties with its own enemy level and rewards.",
                 "zh-TW": "卡厄思顯現可重複挑戰 {n} 個卡厄思，各有 {d} 個難度，敵人等級與獎勵各不相同。",
                 "zh-CN": "卡厄思显现可重复挑战 {n} 个卡厄思，各有 {d} 个难度，敌人等级与奖励各不相同。",
                 "ja": "カオス具現化では {n} のカオスを繰り返し挑戦でき、それぞれ {d} 段階の難易度で敵レベルと報酬が異なる。",
                 "ko": "카오스 구현에서는 카오스 {n}곳을 반복 도전할 수 있으며, 각각 난이도 {d}단계마다 적 레벨과 보상이 다르다."},
    "emb_cav": {"en": "The first difficulty of each Chaos requires story clears.", "zh-TW": "各卡厄思的第一個難度需要通關劇情。", "zh-CN": "各卡厄思的第一个难度需要通关剧情。", "ja": "各カオスの最初の難易度はストーリーのクリアで解放される。", "ko": "각 카오스의 첫 난이도는 스토리를 클리어하면 열린다."},
})


# ---------- Zero System ----------

ZC = {k: v for k, v in rows("zero_orb_codex@zero_orb_codex.db").items() if v["no_use"] == "NO"}
ZD = {k: v for k, v in rows("zero_orb_codex@zero_orb_difficulty_level.db").items() if v["no_use"] == "NO"}
ZS = {k: v for k, v in rows("zero_orb_synthesis@zero_orb_synthesis.db").items() if v["no_use"] == "NO"}
ZL = {k: v for k, v in rows("zero_orb_chaos_level@zero_orb_chaos_level.db").items() if v["no_use"] == "NO"}
ZK = {k: v for k, v in rows("zero_orb_skill_update@zero_orb_skill.db").items() if v["no_use"] == "NO"}
ZB = {k: v for k, v in rows("zero_orb_skill_update@zero_orb_skill_bundle.db").items() if v["no_use"] == "NO"}
ZT = rows("zero_orb_skill_update@zero_orb_skill_tab.db")
ZM = {r["id"]: r.get("value") for r in rows("zero_orb_constant_meta@zero_orb_constant_meta.db").values()}


def rng(v):
    a = ids(v)
    return f"{a[0]}–{a[-1]}" if len(a) > 1 else (a[0] if a else "")


def zero_page(lang):
    body = [f"## {W('difficulty', lang)}", ""]
    trs = []
    for r in sorted(ZL.values(), key=lambda r: -int(r["level_number"])):
        lv = ids(r["codex_level"])
        lo, hi = int(lv[0]), int(lv[-1])
        scores = sorted({int(d["clear_score"]) for d in ZD.values() if lo <= int(d["codex_level"]) <= hi})
        trs.append([r["level_number"], f"{lo}–{hi}", f"{scores[0]}–{scores[-1]}" if len(scores) > 1 else (scores[0] if scores else "")])
    trs.sort(key=lambda t: int(t[0]))
    body += table([W("difficulty", lang), W("codex_lv", lang), W("clear_score", lang)], trs)
    body += ["", f"## {G('top_menu@scene_name@overlay_zero_item_manage', lang)}", ""]
    lvmap = {r["chaos_level"]: r["level_number"] for r in ZL.values()}
    trs = []
    for r in sorted(ZS.values(), key=lambda r: int(ids(r["codex_level_range"])[0])):
        difficulty = lvmap[r["synthesis_chaos_level"]]
        gate = UNLOCK.get(r["link_unlock_condition_state_id"])
        qualifier = ""
        if gate:
            target = lvmap[gate["condition_multiple_link"]]
            assert int(target) == int(difficulty)
            requirement = strip(T.text("en")[gate["unlock_condition_popup_desc"]])
            suffix = re.fullmatch(r"Clear Codex Difficulty (\d+)(?: or Seasonal Chaos Stage (\d+))?", requirement)
            if not suffix or suffix[1] != target:
                raise ValueError(f"Unexpected Codex merge unlock {requirement}")
            payload = W("codex_gate", lang, n=target)
            if suffix[2]:
                payload = W("codex_alt_gate", lang, target=payload, stage=suffix[2])
            qualifier = payload
        materials = items_cell([(r["material_1_link_item_id"], r["material_1_count"]),
                                (r["material_2_link_item_id"], r["material_2_count"])], lang)
        trs.append([difficulty, rng(r["codex_level_range"]), materials, qualifier])
    body += table([W("difficulty", lang), W("codex_lv", lang), W("materials", lang), W("unlock", lang)], trs)
    body += ["", f"## {W('codex_rarity', lang)}", ""]
    cnt = Counter(r["rarity"] for r in ZC.values())
    order = ["RARITY_COMMON", "RARITY_UNCOMMON", "RARITY_RARE", "RARITY_LEGEND", "RARITY_UNIQUE"]
    body += table([W("rarity", lang), W("count", lang)], [[S.g("rarity_" + k.split("_", 1)[1].lower(), lang), cnt[k]] for k in order if cnt[k]])
    # Upgrading: tabs, their rows (bundles), each skill's levels and cost; the item is zero_upgrade_require_item
    up_item = ZM["zero_upgrade_require_item"]
    body += ["", f"## {G('top_menu@scene_name@page_zero_skill_update', lang)}", ""]
    trs = []
    for t in sorted(ZT.values(), key=lambda r: int(r["skill_tab_grade"])):
        for bi, b in enumerate(ids(t["skill_tab_link_zero_orb_skill_bundle_id"]), 1):
            bd = ZB.get(b)
            if not bd:
                continue
            for si in range(1, 9):
                key = bd.get(f"skill_{si}_link_zero_orb_skill_key")
                if key in (None, "", "-1", "none"):
                    continue
                lv = sorted((k for k in ZK.values() if k["id"].startswith(key + "_")), key=lambda k: int(k["level"]))
                if not lv:
                    continue
                nm = G(lv[0]["update_skill_title"], lang)
                costs = [k["update_skill_level_up_item_count"] for k in lv]
                cost = costs[0] if len(set(costs)) == 1 else " / ".join(costs)
                trs.append([G(t["skill_tab_title"], lang), bi, cell(nm), len(lv), cost, bd.get("release_item_count") if si == 1 and bd.get("release_item_count") not in (None, "", "-1", "0") else ""])
    body += table([W("tab", lang), W("row", lang), W("skill", lang), W("levels", lang), f"{W('lv_cost', lang)} ({item(up_item, lang)})", f"{W('row_open', lang)} ({item(up_item, lang)})"], trs)
    title = G("top_menu@scene_name@scene_ai_zero_main", lang)
    lo, hi = ids(ZM["level_min_max"])
    desc = W("zero_desc", lang, a=lo, b=hi, n=len(ZL))
    aliases = [G("top_menu@scene_name@scene_ai_zero_main", l2) for l2 in LANGS] + [G("top_menu@scene_name@scene_ai_zero_codex", l2) for l2 in LANGS]
    return page(title, desc, W("zero_cav", lang), "zero_orb_codex, zero_orb_difficulty_level, zero_orb_synthesis, zero_orb_chaos_level, zero_orb_skill, zero_orb_skill_bundle, zero_orb_skill_tab, zero_orb_constant_meta, unlock_condition_state, item", aliases, body, lang)


L.update({
    "codex_gate": {"en": "Clear Codex difficulty {n}", "zh-TW": "通關法典難度 {n}", "zh-CN": "通关法典难度 {n}", "ja": "コデックス難易度 {n} をクリア", "ko": "코덱스 난이도 {n} 클리어"},
    "codex_alt_gate": {"en": "{target} or seasonal Chaos stage {stage}", "zh-TW": "{target}或賽季卡厄思第 {stage} 關", "zh-CN": "{target}或赛季卡厄思第 {stage} 关", "ja": "{target}、またはシーズンカオスステージ {stage} をクリア", "ko": "{target} 또는 시즌 카오스 스테이지 {stage} 클리어"},
    "zero_desc": {"en": "The Zero System runs Codex explorations at Codex levels {a} to {b}, grouped in {n} difficulties.",
                  "zh-TW": "零號系統以法典進行探索，法典等級 {a} 至 {b}，分為 {n} 個難度。",
                  "zh-CN": "零号系统以法典进行探索，法典等级 {a} 至 {b}，分为 {n} 个难度。",
                  "ja": "ゼロシステムはコデックスで探索を行い、コデックスのレベルは {a}〜{b}、難易度は {n} 段階。",
                  "ko": "제로 시스템은 코덱스로 탐사하며, 코덱스 레벨은 {a}~{b}, 난이도는 {n}단계다."},
    "zero_cav": {"en": "Starting an exploration consumes the Codex.",
                 "zh-TW": "開始探索時會消耗法典。",
                 "zh-CN": "开始探索时会消耗法典。",
                 "ja": "探索開始時にコデックスを消費する。",
                 "ko": "탐사를 시작하면 코덱스가 소모된다."},
})


# ---------- Sortie ----------

AL = rows("chaos_assault_list@chaos_assault_list.db")
AR = rows("chaos_assault_reward@chaos_assault_reward.db")
AM = {r["id"]: r.get("value") for r in rows("assault_constant_meta@assault_constant_meta.db").values()}
AK = {k: v for k, v in rows("assault_tactical_skill_upgrade@assault_tactical_skill.db").items() if v["no_use"] == "NO"}
ABD = {k: v for k, v in rows("assault_tactical_skill_upgrade@assault_tactical_skill_bundle.db").items() if v["no_use"] == "NO"}
ATAB = rows("assault_tactical_skill_upgrade@assault_tactical_skill_tab.db")
# The default tab is permanent.
A_TAB = "assault_tactical_skill_tab_1"


def sortie_page(lang):
    lvls = sorted(AL.values(), key=lambda r: int(r["level"]))
    body = [f"## {W('difficulty', lang)}", ""]
    trs = [[G(r["title"], lang), unlock(r["link_unlock_condition_state_id"], lang), level_of(r["link_tier_monster_stat_id"])] for r in lvls]
    body += table([W("difficulty", lang), W("unlock", lang), W("enemy_lv", lang)], trs)
    # hardcore_atk/def/hp and hardcore_reward_ratio are left out: no table or help text states their unit
    body += ["", f"- {W('hardcore', lang, h=G('ui_assault_contents_mode_hardcore', lang))}"]
    body += [f"- {W('entry', lang)}: {item(AM['assault_currency_enter_id'], lang)} ×{AM['assault_currency_enter_cost']}", ""]
    body += [f"## {W('rewards', lang)}", ""]
    areas = {"area0": G("ui_assault_map_area_0", lang), "area1": G("ui_assault_map_area_1", lang), "area2": G("ui_assault_map_area_2", lang)}
    trs = []
    for r in lvls:
        for rid in sorted(x for x in AR if x.startswith(r["link_chaos_assault_reward_key"] + "_")):
            x = AR[rid]
            if x["reward_type"] not in areas:
                continue
            # reward_nr_* is left out: no table or help text states when it is given
            pairs = [(x[f"reward_{i}_link_item_id"], x[f"reward_{i}_count"]) for i in range(1, 5)]
            trs.append([G(r["title"], lang), areas[x["reward_type"]], items_cell(pairs, lang)])
    body += table([W("difficulty", lang), W("area", lang), W("rewards", lang)], trs)
    tab = ATAB[A_TAB]
    a_item = AM["zero_upgrade_require_item"]  # the tactical skill material (assault_constant_meta)
    body += ["", f"## {G(tab['skill_tab_title'], lang)}", ""]
    trs = []
    for bi, b in enumerate(ids(tab["skill_tab_link_assault_tactical_skill_bundle_id"]), 1):
        bd = ABD.get(b)
        if not bd:
            continue
        for si in range(1, 9):
            key = bd.get(f"skill_{si}_link_assault_tactical_skill_key")
            if key in (None, "", "-1", "none"):
                continue
            lv = sorted((k for k in AK.values() if k["id"].startswith(key + "_")), key=lambda k: int(k["level"]))
            if not lv:
                continue
            costs = [k["update_skill_level_up_item_count"] for k in lv]
            cost = costs[0] if len(set(costs)) == 1 else " / ".join(costs)
            trs.append([bi, cell(G(lv[0]["update_skill_title"], lang)), len(lv), cost, bd.get("release_item_count") if si == 1 and bd.get("release_item_count") not in (None, "", "-1", "0") else ""])
    body += table([W("row", lang), W("skill", lang), W("levels", lang), f"{W('lv_cost', lang)} ({item(a_item, lang)})", f"{W('row_open', lang)} ({item(a_item, lang)})"], trs)
    title = G("top_menu@scene_name@page_chaos_assault_main", lang)
    desc = W("sortie_desc", lang, n=len(lvls), a=G(lvls[0]["title"], lang), b=G(lvls[-1]["title"], lang))
    aliases = [G("top_menu@scene_name@page_chaos_assault_main", l2) for l2 in LANGS]
    return page(title, desc, W("sortie_cav", lang), "chaos_assault_list, chaos_assault_reward, assault_constant_meta, assault_tactical_skill, assault_tactical_skill_bundle, assault_tactical_skill_tab, tier_monster_stat, unlock_condition_state, item", aliases, body, lang)


L.update({
    "sortie_desc": {"en": "Sortie is a Chaos mode with {n} difficulties ({a} to {b}), three areas and a tactical skill tree.", "zh-TW": "出擊是分 {n} 個難度（{a} 至 {b}）的卡厄思模式，分三個區域，並有戰術技能樹。", "zh-CN": "出击是分 {n} 个难度（{a} 至 {b}）的卡厄思模式，分三个区域，并有战术技能树。", "ja": "出撃は {a}〜{b} の {n} 段階の難易度をもつカオスのモードで、3 つのエリアと戦術スキルツリーがある。", "ko": "출격은 {a}~{b}의 난이도 {n}단계로 된 카오스 모드로, 구역 세 곳과 전술 스킬 트리가 있다."},
    "sortie_cav": {"en": "Risk Modifiers and the season's tactical skill tab change with Sortie's schedule.",
                   "zh-TW": "風險修正與賽季戰術技能分頁隨出擊排程更換。",
                   "zh-CN": "风险修正与赛季战术技能分页随出击排程更换。",
                   "ja": "リスク補正とシーズンの戦術スキルタブは出撃のスケジュールに応じて変わる。",
                   "ko": "위험 보정과 시즌 전술 스킬 탭은 출격 일정에 따라 바뀐다."},
})


# ---------- Spiral Tower of Screams ----------

TD = rows("tower_define@tower_define.db")
TS = rows("tower_stage_list@tower_stage_list.db")
TM = {r["id"]: r.get("value") for r in rows("tower_constant_meta@tower_constant_meta.db").values()}


def tower_part(floor, lang):
    f = int(floor)
    k = "challenge" if f >= int(TM["floor_type_challenge"]) else "interior" if f >= int(TM["floor_type_central"]) else "outskirts"
    return L["tower_parts"][k][lang]


def tower_page(lang):
    tid = TM["permanent_tower"]
    t = TD[tid]
    st = sorted((r for r in TS.values() if r["link_tower_define_id"] == tid), key=lambda r: int(r["floor_number"]))
    # floors in runs of one part and one enemy level (difficulty_level is left out: its meaning on a floor is unstated)
    groups = []
    for r in st:
        k = (tower_part(r["floor_number"], lang), level_of(r["link_tier_monster_stat_id"]))
        if groups and groups[-1][0] == k:
            groups[-1][1].append(r)
        else:
            groups.append((k, [r]))
    body = [f"## {W('floors', lang)}", ""]
    body += table([W("floors", lang), W("tower_part", lang), W("enemy_lv", lang)],
                  [[f"{g[0]['floor_number']}–{g[-1]['floor_number']}" if len(g) > 1 else g[0]["floor_number"], k[0], k[1]] for k, g in groups])
    body += ["", f"## {W('first_rw', lang)}", ""]
    trs = [[r["floor_number"], items_cell([(r.get(f"reward_{i}_link_item_id"), r.get(f"reward_{i}_count")) for i in range(1, 4)], lang)] for r in st if r.get("reward_1_link_item_id") not in (None, "", "-1")]
    for part in dict.fromkeys(tower_part(r[0], lang) for r in trs):
        body += [f"### {part}", ""]
        body += table([W("floor", lang), W("rewards", lang)], [r for r in trs if tower_part(r[0], lang) == part]) + [""]
    body += ["", f"- {W('weekly_attempts', lang, n=t['limit_count'])}", ""]
    title = G("top_menu@scene_name@page_tower_main", lang)
    desc = W("tower_desc", lang, n=len(st))
    aliases = [G("top_menu@scene_name@page_tower_main", l2) for l2 in LANGS]
    return page(title, desc, W("tower_cav", lang, c=TM["floor_type_challenge"]), "tower_define, tower_stage_list, tower_constant_meta, tier_monster_stat, item", aliases, body, lang, [TOWER_NOTICE])


L.update({
    "tower_parts": {"outskirts": {"en": "Outskirts", "zh-TW": "外圍", "zh-CN": "外围", "ja": "外郭", "ko": "외곽"},
                    "interior": {"en": "Interior", "zh-TW": "核心", "zh-CN": "核心", "ja": "中心部", "ko": "중심부"},
                    "challenge": {"en": "Challenge", "zh-TW": "挑戰", "zh-CN": "挑战", "ja": "チャレンジ", "ko": "도전"}},
    "tower_part": {"en": "Part", "zh-TW": "區段", "zh-CN": "区段", "ja": "区分", "ko": "구간"},
    "first_rw": {"en": "First-clear rewards", "zh-TW": "首次通關獎勵", "zh-CN": "首次通关奖励", "ja": "初回クリア報酬", "ko": "최초 클리어 보상"},
    "weekly_attempts": {"en": "{n} challenge attempts per week", "zh-TW": "每週可挑戰 {n} 次", "zh-CN": "每周可挑战 {n} 次", "ja": "挑戦は週 {n} 回まで", "ko": "주간 도전 횟수는 {n}회"},
    "tower_desc": {"en": "Spiral Tower of Screams is a permanent tower of {n} battle floors, opened on the global service on 2026-01-14.",
                   "zh-TW": "哀嚎螺旋塔是共 {n} 層戰鬥的常駐高塔，國際服於 2026-01-14 開放。",
                   "zh-CN": "哀嚎螺旋塔是共 {n} 层战斗的常驻高塔，国际服于 2026-01-14 开放。",
                   "ja": "絶叫の螺旋塔は {n} 階層の戦闘からなる常設の塔で、グローバル版では 2026-01-14 に開放された。",
                   "ko": "절규의 나선탑은 {n}층의 전투로 된 상시 탑으로, 글로벌 서비스에서 2026-01-14에 열렸다."},
    "tower_cav": {"en": "A floor's reward is given on its first clear; after clearing floor {c}, the team formation stays fixed until Waypoint Recall resets progress to floor {c}.",
                  "zh-TW": "樓層獎勵在首次通關時發放；通關第 {c} 層後隊伍編成固定，使用返回航點可重設至第 {c} 層。",
                  "zh-CN": "楼层奖励在首次通关时发放；通关第 {c} 层后队伍编成固定，使用返回航点可重置至第 {c} 层。",
                  "ja": "階層報酬は初回クリア時にもらえる。{c} 階クリア後は編成が固定され、ウェイポイント帰還で {c} 階に戻ると変更できる。",
                  "ko": "층 보상은 최초 클리어 때 받으며, {c}층 클리어 후 편성이 고정되며, 웨이포인트 귀환으로 {c}층에 돌아가면 변경할 수 있다."},
})


# ---------- Battle Missions ----------

BCH = rows("story_map(battle)@story_map_chapter.db")
BND = rows("story_map(battle)@story_map_node.db")
BSIM = rows("story_map_simulation@story_map_simulation.db")
BRW = rows("story_map_reward@story_map_reward.db")
BSTAR = rows("story_map_collect_star_reward@story_map_collect_star_reward.db")
BCOND = rows("story_map_condition@story_map_condition.db")
MODES = [("battle_chapter_1_", "ingame_difficulty_basic"), ("battle_chapter_hd_1_", "ingame_difficulty_hard"), ("battle_chapter_ab_1_", "ui_common_abyss")]


def mode_name(k, lang):
    v = G(k, lang)
    return v.title() if v and v.isupper() else v


def chapter_name(ch, lang):
    n = G(ch["name"], lang) if ch["name"] != "none" else None
    return n or W("chapter_n", lang, n=ch["number"])


def mission_text(cid, lang):
    c = BCOND.get(cid or "")
    if not c:
        return None
    if c["condition_type"] == "CLEAR_STORY_SAVEDATA_BATTLE__ID":
        return W("m_win", lang)
    if c["condition_type"] == "CLEAR_STORY_SAVEDATA_BATTLE__TURN_ID":
        return W("m_turn", lang, n=ids(c["opt_1"])[0])
    return None


def has_missions(n):
    return all(n.get(f"mission_{i}_link_story_map_condition_id") in BCOND for i in (1, 2, 3))


def chapter_nodes(ch):
    """A chapter's battles: the main ones in map order, then the side battles that Ark City policies open."""
    ns = [n for n in BND.values() if n["id"].startswith(ch["link_story_map_node_key"] + "_") and n["no_use"] == "NO" and n["node_type"] != "STORY_NODE_TYPE_ACCOUNT_TITLE"]
    return sorted(ns, key=lambda n: (n["main_episode"] != "YES", int(n["sort_order"]), int(n["id"].rsplit("_", 1)[1])))


def battle_page(lang):
    body = []
    for prefix_, mkey in MODES:
        chs = sorted((c for c in BCH.values() if c["id"].startswith(prefix_)), key=lambda c: int(c["order"]))
        body += [f"## {mode_name(mkey, lang)}", ""]
        trs = []
        for ch in chs:
            nodes = chapter_nodes(ch)
            stars = sorted((r for r in BSTAR.values() if r["id"].startswith(ch["link_story_map_collect_star_reward_key"] + "_")), key=lambda r: int(r["total_star_count"]))
            star_cells = "<br> ".join(f"{r['total_star_count']}: {items_cell([(r[f'reward_{i}_link_item_id'], r[f'reward_{i}_count']) for i in range(1, 4)], lang)}" for r in stars)
            trs.append([ch["number"], cell(chapter_name(ch, lang)), unlock(ch["open_link_unlock_condition_state_id"], lang), len(nodes), sum(3 for n in nodes if has_missions(n)), star_cells])
        body += table([W("chapter", lang), W("name", lang), W("unlock", lang), W("stages", lang), W("stars", lang), W("star_rw", lang)], trs) + [""]
        for ch in chs:
            trs = []
            body += [f"### {mode_name(mkey, lang)} · {W('chapter_n', lang, n=ch['number'])}", ""]
            for n in chapter_nodes(ch):
                sim = BSIM.get(n["node_multiple_link"], {})
                ms = [mission_text(n.get(f"mission_{i}_link_story_map_condition_id"), lang) for i in (1, 2, 3)]
                pr = {(n.get(f"mission_{i}_link_item_id"), n.get(f"mission_{i}_item_count")) for i in (1, 2, 3)}
                per = items_cell(list(pr), lang) if len(pr) == 1 else " / ".join(items_cell([p], lang) for p in [(n.get(f"mission_{i}_link_item_id"), n.get(f"mission_{i}_item_count")) for i in (1, 2, 3)])
                rw = BRW.get(n.get("link_story_map_reward_id") or "", {})
                clear = items_cell([(rw.get(f"reward_{i}_link_item_id"), rw.get(f"reward_{i}_count")) for i in range(8)], lang)
                trs.append([f"{ch['number']}-{G(n['code_title'], lang)}", level_of(sim.get("link_tier_monster_stat_id")), " / ".join(m for m in ms if m), per, clear])
            body += table([W("stage_kind", lang), W("enemy_lv", lang), W("missions", lang), W("per_star", lang), W("clear_rw", lang)], trs) + [""]
    title = G("story_node_type_simulation", lang)
    all_nodes = [n for ch in BCH.values() for n in chapter_nodes(ch)]
    desc = W("battle_desc", lang, n=len(all_nodes), s=sum(has_missions(n) for n in all_nodes))
    aliases = [G("story_node_type_simulation", l2) for l2 in LANGS] + [mode_name("ui_common_abyss", l2) for l2 in LANGS]
    return page(title, desc, W("battle_cav", lang), "story_map_chapter, story_map_node, story_map_simulation, story_map_reward, story_map_collect_star_reward, story_map_condition, tier_monster_stat, unlock_condition_state, account_title, item", aliases, body, lang)


L.update({
    "chapter_n": {"en": "Chapter {n}", "zh-TW": "第 {n} 章", "zh-CN": "第 {n} 章", "ja": "第 {n} 章", "ko": "{n}챕터"},
    "battle_desc": {"en": "Battle Missions span {n} Normal, Hard and Abyss stages, with three star missions in {s} stages.", "zh-TW": "戰鬥任務分普通、困難與深淵，共 {n} 關，其中 {s} 關有三項星級任務。", "zh-CN": "战斗任务分普通、困难与深渊，共 {n} 关，其中 {s} 关有三项星级任务。", "ja": "戦闘任務はノーマル、ハード、アビスに全 {n} ステージあり、うち {s} ステージにはスターミッションが 3 つある。", "ko": "전투 임무는 일반, 하드, 심연에 {n}개 스테이지가 있으며, 그중 {s}개에 별 임무가 3개씩 있다."},
    "battle_cav": {"en": "Each star mission's reward is given once.", "zh-TW": "每項星級任務的獎勵只發放一次。", "zh-CN": "每项星级任务的奖励只发放一次。", "ja": "スターミッションの報酬は 1 回だけ受け取れる。", "ko": "별 임무 보상은 한 번만 받는다."},
})


# ---------- Save Data editing and missions ----------

SE = rows("savedata_edit_currency@savedata_edit_currency.db")
SEC = rows("savedata_edit_currency@savedata_edit_category.db")
SEG = rows("savedata_edit_currency@savedata_edit_god_spark.db")
RECH = rows("currency_item_recharge@currency_item_recharge.db")
SM = rows("savedata_entity@savedata_mission.db")
SENT = rows("savedata_entity@savedata_entity.db")
GODS = {"NIHILUM": "nihilum", "DIALLOS": "dialos", "SECRED": "secred", "CIRCEN": "circen", "VITOR": "vitor"}


def savedata_page(lang):
    body = [f"## {G('ui_savedata_edit', lang)}", ""]
    trs = []
    for r in sorted(SE.values(), key=lambda r: (SEC.get(r.get("link_savedata_edit_category_id") or "", {}).get("sort", "9"), int(r["sort"]))):
        cat = SEC.get(r.get("link_savedata_edit_category_id") or "")
        name = G(r["title"], lang)
        if not cat or not name or r.get("currency_link_item_id") in (None, "", "-1"):
            continue
        rc = RECH.get(r.get("link_currency_item_recharge_id") or "")
        steps = [rc[f"need_{i}_count"] for i in range(1, 40) if rc and rc.get(f"need_{i}_count") not in (None, "", "-1")] if rc else []
        if rc and rc["recharge_link_item_id"] != r["currency_link_item_id"]:
            steps = []
        assert len(set(steps)) <= 1, "core prices change by purchase: give the steps"
        if steps and rc["need_link_item_id"] != "2000004":
            raise ValueError(f"Non-Crystal recharge cost for {r['id']}")
        buy = steps[0] if steps else ""
        trs.append([G(cat["title"], lang), cell(name), f"{item(r['currency_link_item_id'], lang)} ×{r['currency_cost']}", buy])
    n_edits = len(trs)
    body += table([W("category_edit", lang), W("edit", lang), W("core", lang), W("buy", lang)], trs)
    body += ["", f"### {W('god', lang)}", ""]
    trs = []
    for r in SEG.values():
        k = GODS.get(r["link_r_spark_god_type_define_id"])
        nm = G(f"ui_savedata_edit_god_spark_{k}", lang) if k else None
        if nm:
            trs.append([cell(nm), f"{item(r['currency_link_item_id'], lang)} ×{r['currency_cost']}"])
    n_edits += len(trs)
    body += table([W("edit", lang), W("core", lang)], trs)
    body += ["", W("sd_point_limit", lang, link=link("systems/save-data", lang))]
    body += ["", f"## {W('sd_missions', lang)}", ""]
    by = defaultdict(dict)
    for m in SM.values():
        _, cid, n = m["id"].split("_")
        if cid in RELEASED:
            by[cid][int(n)] = m
    options = {
        "content_story_chaos_mission": W("sd_story_chaos", lang),
        "content_story_chaos_mission_n": W("sd_story_chaos", lang),
        "content_chaos_embody_chaos": G("top_menu@scene_name@scene_ai_zero_chaos", lang),
        "content_chaos_zero": G("top_menu@scene_name@scene_ai_zero_main", lang),
        "content_disaster_chaos": G("top_menu@scene_name@page_disaster_main", lang),
    }
    eligible = {tuple(ids(r["opt_2_multiple_link"])) for r in SM.values()
                if r["condition_type"] == "CONTENT_CLEAR_OWNCHAR__OWNCHAR_CONTENT"}
    modes, = eligible
    body += [W("sd_eligible", lang, modes=", ".join(dict.fromkeys(options[k] for k in modes))), ""]
    sortie = G("top_menu@scene_name@page_chaos_assault_main", lang)
    trs = []
    for cid in sorted(by, key=lambda c: B.names_of(c)["en"] or c):
        nm = B.names_of(cid)[lang] or B.names_of(cid)["en"]
        cells = []
        for n in (1, 2, 3):
            m = by[cid].get(n)
            if not m:
                cells.append("")
            elif m["condition_type"] == "CONTENT_CLEAR_OWNCHAR__OWNCHAR_CONTENT":
                cells.append(W("sm_chaos", lang, c=nm))
            elif m["condition_type"] == "CHAR_LEVEL_UP__ID_LEVEL":
                cells.append(W("sm_level", lang, c=nm, n=ids(m["opt_2"])[0]))
            elif m["condition_type"] == "ASSAULT_CLEAR_START_OWNCHAR__ID":
                cells.append(W("sm_sortie", lang, c=nm, s=sortie))
        trs.append([f"[{nm}]({S.prefix(lang)}/combatants/{RELEASED[cid]['slug']}/)"] + cells)
    body += table([W("combatant", lang)] + [W("mission", lang, n=n) for n in (1, 2, 3)], trs)
    n_missions = sum(len(v) for v in by.values())
    entities_per_mission = Counter(r["link_savedata_mission_id"] for r in SENT.values())
    assert all(entities_per_mission[r["id"]] == 1 for v in by.values() for r in v.values())
    title = W("sde_title", lang)
    desc = W("sde_desc", lang, e=n_edits, n=n_missions)
    aliases = [W("sde_title", l2) for l2 in LANGS] + [G("ui_savedata_edit", l2) for l2 in LANGS]
    return page(title, desc, W("sde_cav", lang), "savedata_edit_currency, savedata_edit_category, savedata_edit_god_spark, currency_item_recharge, savedata_mission, savedata_entity, item", aliases, body, lang)


L.update({
    "sd_point_limit": {"en": "Editing must stay within 180 [Faint Memory points]({link}) and the duplication and removal limits.", "zh-TW": "編輯不得超出 180 [點模糊記憶]({link})與複製及移除次數上限。", "zh-CN": "编辑不得超出 180 [点模糊记忆]({link})与复制及移除次数上限。", "ja": "編集時は[曖昧な記憶]({link})の 180 ポイントと複製・除去の上限を超えられない。", "ko": "편집 시 [희미한 기억]({link}) 180포인트 및 복제·제거 횟수 한도를 넘길 수 없다."},
    "sd_story_chaos": {"en": "story Chaos", "zh-TW": "劇情卡厄思", "zh-CN": "剧情卡厄思", "ja": "ストーリーカオス", "ko": "스토리 카오스"},
    "sd_eligible": {"en": "The Chaos clear mission accepts {modes}.", "zh-TW": "卡厄思通關任務適用於 {modes}。", "zh-CN": "卡厄思通关任务适用于 {modes}。", "ja": "カオスのクリア任務の対象は {modes}。", "ko": "카오스 클리어 임무의 대상은 {modes}다."},
    "sd_missions": {"en": "Save Data missions", "zh-TW": "存檔資料任務", "zh-CN": "存档任务", "ja": "セーブデータのミッション", "ko": "세이브 데이터 임무"},
    "sde_title": {"en": "Save Data editing and missions", "zh-TW": "存檔資料編輯與任務", "zh-CN": "存档编辑与任务", "ja": "セーブデータの編集とミッション", "ko": "세이브 데이터 편집과 임무"},
    "sde_desc": {"en": "Save Data editing spends cores on {e} kinds of edit; {n} Save Data missions each grant a Save Data.", "zh-TW": "存檔資料編輯以核心進行 {e} 種編輯；{n} 個存檔資料任務各給一份存檔資料。", "zh-CN": "存档编辑以核心进行 {e} 种编辑；{n} 个存档任务各给一份存档。", "ja": "セーブデータ編集はコアを使う {e} 種類。セーブデータのミッション {n} 件はそれぞれセーブデータを 1 つ与える。", "ko": "세이브 데이터 편집은 코어를 쓰는 {e}종이며, 세이브 데이터 임무 {n}개는 각각 세이브 데이터를 준다."},
    "sde_cav": {"en": "Each edit spends one core of its kind; a core can also be bought for the listed Crystals.",
                "zh-TW": "每次編輯消耗一個對應核心；核心也可用所列數量的水晶購買。",
                "zh-CN": "每次编辑消耗一个对应核心；核心也可用所列数量的水晶购买。",
                "ja": "編集 1 回で対応するコアを 1 つ使う。コアは表のクリスタルでも買える。",
                "ko": "편집 1회에 해당 코어 1개를 쓰며, 코어는 표의 크리스탈로도 살 수 있다."},
})


# ---------- index ----------

SUB = [("systems/explore-levels", "lv_title"), ("systems/explore-manifestation", None), ("systems/explore-zero-system", None), ("systems/explore-sortie", None),
       ("systems/explore-tower", None), ("systems/explore-battle-missions", None), ("systems/explore-save-data-editing", "sde_title")]
SUB_KEY = {"systems/explore-manifestation": "top_menu@scene_name@scene_ai_zero_chaos", "systems/explore-zero-system": "top_menu@scene_name@scene_ai_zero_main",
           "systems/explore-sortie": "top_menu@scene_name@page_chaos_assault_main", "systems/explore-tower": "top_menu@scene_name@page_tower_main",
           "systems/explore-battle-missions": "story_node_type_simulation"}


def sub_title(slug, lang):
    k = dict(SUB)[slug]
    return W(k, lang) if k else G(SUB_KEY[slug], lang)


def index_page(lang):
    body = [f"## {W('chaos', lang)}", ""]
    trs = []
    for c in CHAOS:
        s = SEASON_CHAOS.get(c["id"], "")
        trs.append([f"[{chaos_name(c, lang)}]({link(zone_slug(c), lang)})", L["sizes"][c["chaos_size"]][lang], s, len(coll_rows(C_ENC, c))])
    body += table([W("chaos", lang), W("size", lang), W("season", lang), W("enc", lang)], trs)
    body += ["", f"## {W('modes', lang)}", ""]
    body += table([W("mode", lang)], [[f"[{sub_title(s, lang)}]({link(s, lang)})"] for s, _ in SUB])
    title = W("idx_title", lang)
    desc = W("idx_desc", lang, n=len(CHAOS), e=sum(len(coll_rows(C_ENC, c)) for c in CHAOS))
    aliases = [W("idx_title", l2) for l2 in LANGS] + [G("ui_journal", l2) for l2 in LANGS]
    return page(title, desc, W("idx_cav", lang, b=PINS["build_number"]), "chaos, chaos_collection_encounter", aliases, body, lang,
                [*SEASON_NOTICES.values(), *EN.sources([c["title"] for c in CHAOS])])


L.update({
    "modes": {"en": "Modes", "zh-TW": "模式", "zh-CN": "模式", "ja": "モード", "ko": "모드"},
    "idx_title": {"en": "Exploration and modes", "zh-TW": "探索與模式", "zh-CN": "探索与模式", "ja": "探索とモード", "ko": "탐사와 모드"},
    "idx_desc": {"en": "Chaos Zero Nightmare has {n} Chaos to explore, {e} Unidentified Area events and permanent modes.", "zh-TW": "《卡厄思夢境》有 {n} 個可探索的卡厄思、{e} 個區域事件與常駐模式。", "zh-CN": "《卡厄思梦境》有 {n} 个可探索的卡厄思、{e} 个区域事件与常驻模式。", "ja": "『カオスゼロナイトメア』には探索できるカオスが {n}、エリアのイベントが {e}、恒常モードがある。", "ko": "《카오스 제로 나이트메어》에는 탐사할 카오스 {n}곳, 미확인 구역 이벤트 {e}개, 상시 모드가 있다."},
    "idx_cav": {"en": "Chaos 6 to 10 are the Chaos of Galactic Disaster seasons 1 to 5.", "zh-TW": "第 6 至 10 個卡厄思是銀河災難第 1 至 5 賽季的卡厄思。", "zh-CN": "第 6 至 10 个卡厄思是银河灾难第 1 至 5 赛季的卡厄思。", "ja": "6〜10 番目のカオスは銀河災害シーズン 1〜5 のカオス。", "ko": "6~10번째 카오스는 은하 재난 시즌 1~5의 카오스이다."},
})


# ---------- registry ----------

PAGES = {"systems/explore": index_page, "systems/explore-levels": levels_page}
for _c in CHAOS:
    PAGES[zone_slug(_c)] = (lambda c: lambda lang: zone_page(c, lang))(_c)
PAGES.update({"systems/explore-manifestation": manifestation_page, "systems/explore-zero-system": zero_page, "systems/explore-sortie": sortie_page,
              "systems/explore-tower": tower_page, "systems/explore-battle-missions": battle_page, "systems/explore-save-data-editing": savedata_page})

check()
PAGES = {slug.removeprefix("systems/"): fn for slug, fn in PAGES.items()}

INDEX_TITLE = L["idx_title"]
INDEX_FACT = {"en": "10 Chaos zones, 360 encounters", "zh-TW": "10 個卡厄思、360 個事件", "zh-CN": "10 个卡厄思、360 个事件", "ja": "カオス10種、イベント360件", "ko": "카오스 10종, 이벤트 360개"}
INDEX_TABLES = "chaos, chaos_collection_encounter"
