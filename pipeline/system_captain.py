"""Captain pages (`systems/captain`, `systems/captain-*`) in every language, from the pinned build's tables.

  python3 -I pipeline/build_systems.py

`PAGES` maps a slug to a callable(lang) that returns the page's Markdown. `systems/captain` links every
other page. The sources name the build-166 tables. Task labels are checked against client text.
The unlock page reports conflicting configuration and lock prompts together. Aether Cell charge
time and capacity come from its item description in all four client languages.

Left out on purpose: the two daily tasks of type CHINA_SNS_LOGIN (WeChat, QQ; mainland sign-ins),
fields whose unit or meaning the tables do not state (simulation `exp` and `repeat_max_count`,
`account_skill.cost`, `combatant_preset.potential_level`, `world_level.account_level_exp`), drop rates
(the tables give only the items a stage shows), shops, and partners of the ★4 and ★3 standard pools
that no official notice names (their counts are given).
"""

import glob
import json
import re
import sys
from pathlib import Path

import build_pages as B
import build_systems as S
import enemy_names as EN
import growth as GROWTH
import tables as T

ROOT, LANGS, PINS = B.ROOT, B.LANGS, B.PINS
DOCS = B.DOCS


# ---------------------------------------------------------------- helpers

def tags(s):
    return re.sub(r"<[^>]*>", "", s.replace("<br>", " ")).strip() if s else s


def tx(lang):
    tl = LANGS[lang][1]
    return T.text(tl) if tl else None


def gw(key, lang):
    """A game word in the page's language; Simplified Chinese takes the English word (no mainland source)."""
    t = tx(lang)
    v = (S.ZHCN.get(key) or T.text("en").get(key)) if t is None else t.get(key)
    if not v:
        raise SystemExit(f"captain: no text for {key} in {lang}")
    v = re.sub(r"<[^>]*>", "", v.replace("<br>", " ")).strip()
    USED.setdefault(lang, set()).add(v)
    return v


VERIFIED_BUILD = 166
VERIFIED_ON = "2026-12-20"
assert PINS["build_number"] == VERIFIED_BUILD, "recheck Captain facts and verification date for the new build"


def page(*args):
    markdown = S.page(*args).rstrip() + "\n"
    return markdown.replace(f"lastVerified: {B.TODAY}\n", f"lastVerified: {VERIFIED_ON}\n", 1)


USED = {}  # every client string the pages show, per language (for check_prose's list of client text)


ITEM = {}
for _f in sorted(glob.glob(str(T.CACHE / "db__item_*@item.db.json"))):
    for _r in json.loads(Path(_f).read_text()):
        ITEM.setdefault(_r["id"], _r)


def item(iid, lang):
    r = ITEM.get(iid)
    if not r:
        raise SystemExit(f"captain: item {iid} not in the cached item tables")
    return gw(r["name"], lang)


def n(x):
    return f"{int(float(x)):,}"


SEMI = {"en": "; ", "zh-TW": "；", "zh-CN": "；", "ja": "；", "ko": "; "}
COLON = {"en": ": ", "zh-TW": "：", "zh-CN": "：", "ja": "：", "ko": ": "}
SEP = {"en": ", ", "zh-TW": "、", "zh-CN": "、", "ja": "、", "ko": ", "}


def rewards(pairs, lang):
    """[(item id, count)] -> 'Unit ×6,000, …' with unset slots (-1) skipped."""
    out = [f"{item(i, lang)} ×{n(c)}" for i, c in pairs if i not in ("-1", "", "none") and c not in ("-1", "0")]
    return SEP[lang].join(out)


def slots(row, item_key, count_key, k):
    return [(row[item_key.format(i)], row[count_key.format(i)]) for i in range(1, k + 1)]


def P(lang):
    return S.prefix(lang)


def table(head, rows):
    return ["| " + " | ".join(head) + " |", "|" + " --- |" * len(head)] + ["| " + " | ".join(str(c) for c in r) + " |" for r in rows]


def lab(k, lang, **kw):
    v = L[k][lang]
    return v.format(**kw) if kw else v


def aliases(key, extra=()):
    return [L[key][l2] for l2 in LANGS] + list(extra)


def srcs(tables, lang, extra=()):
    return [S.src(tables), S.text_src(lang)] + list(extra)


# ---------------------------------------------------------------- labels the site writes itself

L = {
    # titles
    "t_hub": {"en": "Captain", "zh-TW": "艦長", "zh-CN": "舰长", "ja": "艦長", "ko": "함장"},
    "t_level": {"en": "Captain level", "zh-TW": "艦長等級", "zh-CN": "舰长等级", "ja": "艦長レベル", "ko": "함장 레벨"},
    "t_tasks": {"en": "Daily and weekly tasks", "zh-TW": "每日與每週任務", "zh-CN": "每日与每周任务", "ja": "デイリー・ウィークリー任務", "ko": "일일·주간 임무"},
    "t_ach": {"en": "Achievements", "zh-TW": "成就", "zh-CN": "成就", "ja": "実績", "ko": "업적"},
    "t_sim": {"en": "Simulation", "zh-TW": "模擬", "zh-CN": "模拟", "ja": "シミュレーション", "ko": "시뮬레이션"},
    "t_unlock": {"en": "Unlock requirements", "zh-TW": "解鎖條件", "zh-CN": "解锁条件", "ja": "解禁条件", "ko": "해금 조건"},
    "t_sync": {"en": "Protos Synchronization", "zh-TW": "浮斯特同步", "zh-CN": "Protos Synchronization", "ja": "ファースト同期化", "ko": "퍼스트 동기화"},
    "t_aether": {"en": "Aether", "zh-TW": "埃忒耳", "zh-CN": "Aether", "ja": "エーテル", "ko": "에테르"},
    "t_pool": {"en": "Standard rescue pool", "zh-TW": "常駐救援卡池", "zh-CN": "常驻救援卡池", "ja": "常設救出の対象", "ko": "상시 구출 대상"},
    "t_promo": {"en": "Promotion rewards", "zh-TW": "升階獎勵", "zh-CN": "升阶奖励", "ja": "昇格報酬", "ko": "진급 보상"},
    "t_dismantle": {"en": "Partner dismantling", "zh-TW": "分解夥伴", "zh-CN": "伙伴分解", "ja": "パートナー分解", "ko": "파트너 분해"},
    # common column words
    "lv": {"en": "Captain Lv.", "zh-TW": "艦長等級", "zh-CN": "舰长等级", "ja": "艦長レベル", "ko": "함장 레벨"},
    "level": {"en": "Level", "zh-TW": "等級", "zh-CN": "等级", "ja": "レベル", "ko": "레벨"},
    "exp_next": {"en": "EXP to next level", "zh-TW": "升至下一級所需經驗值", "zh-CN": "升至下一级所需经验值", "ja": "次のレベルまでの経験値", "ko": "다음 레벨까지 경험치"},
    "exp_total": {"en": "Total EXP from level 1", "zh-TW": "自 1 級起累計經驗值", "zh-CN": "自 1 级起累计经验值", "ja": "レベル 1 からの累計経験値", "ko": "레벨 1부터 누적 경험치"},
    "reward": {"en": "Rewards", "zh-TW": "獎勵", "zh-CN": "奖励", "ja": "報酬", "ko": "보상"},
    "page": {"en": "Feature", "zh-TW": "功能", "zh-CN": "功能", "ja": "機能", "ko": "기능"},
    "fact": {"en": "Key values", "zh-TW": "主要數值", "zh-CN": "主要数值", "ja": "主な数値", "ko": "주요 수치"},
    "task": {"en": "Task", "zh-TW": "任務", "zh-CN": "任务", "ja": "任務", "ko": "임무"},
    "times": {"en": "Count", "zh-TW": "次數", "zh-CN": "次数", "ja": "回数", "ko": "횟수"},
    "points_at": {"en": "Points reached", "zh-TW": "累計點數", "zh-CN": "累计点数", "ja": "到達ポイント", "ko": "달성 포인트"},
    "name": {"en": "Name", "zh-TW": "名稱", "zh-CN": "名称", "ja": "名称", "ko": "이름"},
    "grade": {"en": "Grade", "zh-TW": "等級", "zh-CN": "等级", "ja": "グレード", "ko": "등급"},
    "chapter": {"en": "Chapter", "zh-TW": "章節", "zh-CN": "章节", "ja": "章", "ko": "챕터"},
    "unlocks": {"en": "Unlocks", "zh-TW": "解鎖內容", "zh-CN": "解锁内容", "ja": "解禁される内容", "ko": "해금 내용"},
    "requirement": {"en": "Requirement", "zh-TW": "條件", "zh-CN": "条件", "ja": "条件", "ko": "조건"},
    "also": {"en": "{0} (also {1})", "zh-TW": "{0}（另需{1}）", "zh-CN": "{0}（另需{1}）", "ja": "{0}（{1}も必要）", "ko": "{0} ({1}도 필요)"},
    "cap_lv": {"en": "Captain Lv. {0}", "zh-TW": "艦長等級 {0}", "zh-CN": "舰长等级 {0}", "ja": "艦長レベル {0}", "ko": "함장 레벨 {0}"},
    "ch": {"en": "Ch. {0} {1} {2}", "zh-TW": "第 {0} 章 {1} {2}", "zh-CN": "第 {0} 章 {1} {2}", "ja": "第{0}章 {1} {2}", "ko": "{0}장 {1} {2}"},
    "promo_mission": {"en": "Promotion Mission: {0}", "zh-TW": "升階任務：{0}", "zh-CN": "升阶任务：{0}", "ja": "昇格任務：{0}", "ko": "진급 임무: {0}"},
    "first_chaos": {"en": "First run of Chaos Manifestation: {0}", "zh-TW": "首次進行卡厄思顯現「{0}」", "zh-CN": "首次进行卡厄思显现「{0}」", "ja": "カオス顕現「{0}」の初回プレイ", "ko": "카오스 현현 ‘{0}’ 첫 진행"},
    "clear_diff": {"en": "clear difficulty {0}", "zh-TW": "通關難度 {0}", "zh-CN": "通关难度 {0}", "ja": "難易度 {0} をクリア", "ko": "난이도 {0} 클리어"},
    "basin_clear": {"en": "Clear Basin {0} of {1}", "zh-TW": "通關{1}第 {0} 流域", "zh-CN": "通关{1}第 {0} 流域", "ja": "{1}の第 {0} 流域をクリア", "ko": "{1} {0}번째 유역 클리어"},
    "from_start": {"en": "From the start", "zh-TW": "一開始即可使用", "zh-CN": "一开始即可使用", "ja": "最初から使用可能", "ko": "처음부터 사용 가능"},
    "sync_stage": {"en": "Stage {0}", "zh-TW": "第 {0} 階段", "zh-CN": "第 {0} 阶段", "ja": "ステージ {0}", "ko": "{0}단계"},
}

# Grades of an achievement (bronze to platinum); the client shows them as medal colours only.
GRADE = {"bronze": {"en": "Bronze", "zh-TW": "銅", "zh-CN": "铜", "ja": "ブロンズ", "ko": "브론즈"},
         "silver": {"en": "Silver", "zh-TW": "銀", "zh-CN": "银", "ja": "シルバー", "ko": "실버"},
         "gold": {"en": "Gold", "zh-TW": "金", "zh-CN": "金", "ja": "ゴールド", "ko": "골드"},
         "platinum": {"en": "Platinum", "zh-TW": "白金", "zh-CN": "白金", "ja": "プラチナ", "ko": "플래티넘"}}


# ---------------------------------------------------------------- tables

AL = T.rows("account_level@account_level.db")
ALR = T.rows("account_level_reward@account_level_reward.db")
GLR = T.rows("guide_level_reward@guide_level_reward.db")
CM = {k: v["value"] for k, v in T.rows("constant_metagame@constant_meta.db").items()}
MAX_LV = int(CM["maximum_account_level"])
LEVELS = sorted((int(k) for k in AL), key=int)
assert LEVELS == list(range(1, MAX_LV + 1)), "account_level does not run 1..maximum_account_level"
EXP = {lv: int(AL[str(lv)]["require_exp"]) for lv in LEVELS}
SP = {lv: int(AL[str(lv)]["skill_point_count"]) for lv in LEVELS}
assert all(AL[str(lv)]["fuel_reward_count"] == "0" for lv in LEVELS), "account_level now raises max Aether"
assert all(AL[str(lv)][f"reward_{i}_link_item_id"] == "-1" for lv in LEVELS for i in (1, 2, 3)), "account_level now carries rewards"
TOTAL_EXP = sum(EXP[lv] for lv in LEVELS if lv < MAX_LV)
TOTAL_SP = sum(SP.values())
assert CM["account_exp_item_id"] == "3900013"  # Coordinates of Record


def level_page(lang):
    head = [lab("level", lang), lab("exp_next", lang), lab("exp_total", lang), gw("ui_levelup_popup_reward_zero_skill_point", lang),
            gw("ui_levelup_popup_reward_item", lang)]
    rows, acc = [], 0
    for lv in LEVELS:
        r = ALR.get(str(lv))
        items = rewards(slots(r, "reward_{}_link_item_id", "reward_{}_count", 3), lang) if r else ""
        rows.append([lv, n(EXP[lv]) if lv < MAX_LV else "", n(acc), SP[lv] or "", items])
        acc += EXP[lv] if lv < MAX_LV else 0
    log = []
    for lv in LEVELS:
        r = GLR.get(f"level_reward_{lv:02d}")
        if r:
            log.append([lv, rewards(slots(r, "reward_{}_link_item_id", "reward_{}_count", 6), lang)])
    assert len(log) == MAX_LV - 1, "guide_level_reward does not cover levels 2..60"
    body = []
    for key, columns, entries in (("ui_levelup_popup_title", head, rows), ("guide_level", [lab("level", lang), lab("reward", lang)], log)):
        body += [f"## {gw(key, lang)}", ""]
        for start in range(1, MAX_LV + 1, 15):
            section = [r for r in entries if start <= r[0] < start + 15]
            body += [f"### {lab('level', lang)} {section[0][0]}–{section[-1][0]}", ""] + table(columns, section) + [""]
    desc = {"en": f"Captain level runs from 1 to {MAX_LV}; reaching {MAX_LV} takes {n(TOTAL_EXP)} EXP in total.",
            "zh-TW": f"艦長等級從 1 到 {MAX_LV}，升到 {MAX_LV} 級共需 {n(TOTAL_EXP)} 經驗值。",
            "zh-CN": f"舰长等级从 1 到 {MAX_LV}，升到 {MAX_LV} 级共需 {n(TOTAL_EXP)} 经验值。",
            "ja": f"艦長レベルは 1 から {MAX_LV} まで。{MAX_LV} までに経験値が計 {n(TOTAL_EXP)} 必要。",
            "ko": f"함장 레벨은 1부터 {MAX_LV}까지이며, {MAX_LV}까지 경험치가 총 {n(TOTAL_EXP)} 필요하다."}[lang]
    exp_item = item("3900013", lang)
    gl = gw("guide_level", lang)
    cav = {"en": f"Captain EXP comes as the item {exp_item}; the {gl} lists a second set of rewards for the same levels as the Level Up items.",
           "zh-TW": f"艦長經驗值以道具「{exp_item}」取得；「{gl}」另有一組獎勵，對應與升級道具相同的等級。",
           "zh-CN": f"舰长经验值以道具「{exp_item}」取得；「{gl}」另有一组奖励，对应与升级道具相同的等级。",
           "ja": f"艦長の経験値はアイテム「{exp_item}」で得る。「{gl}」にはレベルアップのアイテムと同じレベルに別の報酬がある。",
           "ko": f"함장 경험치는 아이템 ‘{exp_item}’(으)로 얻는다. ‘{gl}’에는 레벨 업 아이템과 같은 레벨에 별도 보상이 있다."}[lang]
    return page(lab("t_level", lang), desc, cav, srcs("account_level, account_level_reward, guide_level_reward, constant_meta", lang),
                  aliases("t_level", ["Captain Level", "account level", "艦長レベル", "함장 레벨", "账号等级"]), body, lang)


# ---------------------------------------------------------------- daily and weekly tasks

DA = T.rows("daily_achievement@daily_achievement.db")
WA = T.rows("guide_weekly@weekly_achievement.db")
GD = T.rows("guide_daily@guide_daily.db")
GW = T.rows("guide_weekly@guide_weekly.db")
GC = T.rows("guide_chapter@guide_chapter.db")
MAINLAND_ONLY = {"CHINA_SNS_LOGIN"}

# The site's label for each condition type, and a pattern the client's English task text must match.
TASK = {
    "DAILY_LOGIN": ({"en": "Log in", "zh-TW": "登入遊戲", "zh-CN": "登录游戏", "ja": "ログイン", "ko": "로그인"}, r"Log into the game|login days"),
    "LOGIN_DAY_STACK": ({"en": "Log in on separate days", "zh-TW": "累積登入天數", "zh-CN": "累计登录天数", "ja": "累計ログイン日数", "ko": "누적 로그인 일수"}, r"login days"),
    "VISIT": ({"en": "Go on Ark City Excursions", "zh-TW": "在方舟都市外出", "zh-CN": "在方舟都市外出", "ja": "アークシティで外出", "ko": "아크 시티 외출"}, r"Excursion"),
    "POLICY__GRADE": ({"en": "Approve Ark City Policies", "zh-TW": "批准方舟都市政策", "zh-CN": "批准方舟都市政策", "ja": "アークシティの政策を承認", "ko": "아크 시티 정책 승인"}, r"Polic"),
    "CAFE_DRINK": ({"en": "Order at the café", "zh-TW": "在咖啡廳點餐", "zh-CN": "在咖啡厅点餐", "ja": "カフェで注文", "ko": "카페에서 주문"}, r"café"),
    "USE_STAMINA": ({"en": "Spend Aether", "zh-TW": "消耗埃忒耳", "zh-CN": "消耗埃忒耳", "ja": "エーテルを消費", "ko": "에테르 소모"}, r"Aether"),
    "KILL_FACTION__ID_SPOT": ({"en": "Defeat monsters", "zh-TW": "擊殺怪物", "zh-CN": "击杀怪物", "ja": "モンスターを倒す", "ko": "몬스터 처치"}, r"Defeat .*Monster"),
    "EGO_BREAK": ({"en": "Ravage monsters", "zh-TW": "擊破怪物", "zh-CN": "击破怪物", "ja": "モンスターをブレイク", "ko": "몬스터 격파"}, r"Ravage"),
    "GUIDE_DAILY_POINT_STACK": ({"en": "Earn Daily Schedule progress", "zh-TW": "累計當日行程進度", "zh-CN": "累计当日行程进度", "ja": "本日のスケジュールの進捗を累計", "ko": "당일 일정 진행도 누적"}, r"Daily Schedule Progress"),
    "CLEAR_INGAME_CONTENTS__ID": ({"en": "Clear Chaos", "zh-TW": "完成卡厄思", "zh-CN": "完成卡厄思", "ja": "カオスをクリア", "ko": "카오스 클리어"}, r"Clear Chaos"),
    "CLEAR_SIMULATION__ID": ({"en": "Clear Simulation Challenges", "zh-TW": "完成模擬的挑戰", "zh-CN": "完成模拟的挑战", "ja": "シミュレーションの挑戦をクリア", "ko": "시뮬레이션 도전 클리어"}, r"Clear Challenges"),
    "CHAOS_ASSAULT_CLEAR": ({"en": "Clear Sortie", "zh-TW": "完成出擊", "zh-CN": "完成出击", "ja": "出撃をクリア", "ko": "출격 클리어"}, r"Clear Sortie"),
}


def task_rows(rows, lang):
    en = T.text("en")
    out, total = [], 0
    for r in rows.values():
        if r["condition_type"] in MAINLAND_ONLY:
            continue
        label, pat = TASK[r["condition_type"]]
        assert re.search(pat, en[r["desc"]]), f"task text changed: {r['id']} {en[r['desc']]}"
        assert "{0}" in en[r["desc"]] or r["count"] == "1", f"task count not in text: {r['id']}"
        assert r["item_1_count"] == r["point_count"] and r["reward_2_link_item_id"] == "-1", f"task reward is not its points: {r['id']}"
        out.append([label[lang], n(r["count"]), n(r["point_count"])])
        total += int(r["point_count"])
    return out, total


def tier_rows(rows, lang, k):
    out = []
    for r in sorted(rows.values(), key=lambda r: int(r["point_count"])):
        out.append([n(r["point_count"]), rewards(slots(r, "reward_{}_link_item_id", "item_{}_count", k), lang)])
    return out


def tasks_page(lang):
    d_rows, d_total = task_rows(DA, lang)
    w_rows, w_total = task_rows(WA, lang)
    d_max = max(int(r["point_count"]) for r in GD.values())
    w_max = max(int(r["point_count"]) for r in GW.values())
    assert d_total >= d_max and w_total == w_max, (d_total, d_max, w_total, w_max)
    dp, wp = gw("point_daily", lang), gw("point_weekly", lang)
    body = [f"## {gw('achievement_category_daily', lang)}", ""] + table([lab("task", lang), lab("times", lang), dp], d_rows) + ["",
            f"### {gw('guide_daily', lang)}", ""] + table([lab("points_at", lang), lab("reward", lang)], tier_rows(GD, lang, 2)) + ["",
            f"## {gw('achievement_category_weekly', lang)}", ""] + table([lab("task", lang), lab("times", lang), wp], w_rows) + ["",
            f"### {gw('point_weekly', lang)}", ""] + table([lab("points_at", lang), lab("reward", lang)], tier_rows(GW, lang, 2)) + ["",
            f"## {gw('guide_chapter', lang)}", ""]
    gc = [[gw(r["title"], lang), rewards(slots(r, "reward_{}_link_item_id", "item_{}_count", 3), lang)]
          for r in sorted(GC.values(), key=lambda r: int(r["id"].rsplit("_", 1)[1]))]
    body += table([lab("chapter", lang), lab("reward", lang)], gc) + [""]
    nd, nw = len(d_rows), len(w_rows)
    desc = {"en": f"{nd} daily tasks give up to {d_total} Daily Points and {nw} weekly tasks {w_total} Weekly Points, with rewards at set totals.",
            "zh-TW": f"{nd} 項每日任務最多給 {d_total} 每日點數，{nw} 項每週任務給 {w_total} 每週點數，點數達標即可領獎。",
            "zh-CN": f"{nd} 项每日任务最多给 {d_total} 每日点数，{nw} 项每周任务给 {w_total} 每周点数，点数达标即可领奖。",
            "ja": f"デイリー任務 {nd} 件で最大 {d_total}、ウィークリー任務 {nw} 件で {w_total} ポイント。到達ポイントごとに報酬。",
            "ko": f"일일 임무 {nd}개는 최대 {d_total} 일일 포인트, 주간 임무 {nw}개는 {w_total} 주간 포인트를 주며 달성 단계마다 보상이 있다."}[lang]
    cav = {"en": f"Daily tasks give {d_total} points but the last daily reward needs {d_max}; the weekly rewards need all {w_max} Weekly Points.",
           "zh-TW": f"每日任務共給 {d_total} 點，最後一檔每日獎勵只需 {d_max} 點；每週獎勵最後一檔需要全部 {w_max} 點。",
           "zh-CN": f"每日任务共给 {d_total} 点，最后一档每日奖励只需 {d_max} 点；每周奖励最后一档需要全部 {w_max} 点。",
           "ja": f"デイリー任務の合計は {d_total} ポイントで、最後のデイリー報酬は {d_max}。ウィークリー報酬の最後は {w_max} 全部が必要。",
           "ko": f"일일 임무는 합계 {d_total}포인트지만 마지막 일일 보상은 {d_max}이면 된다. 주간 보상 마지막 단계는 {w_max} 전부가 필요하다."}[lang]
    al = aliases("t_tasks", [gw("unlock@name@unlock_guide", l2) for l2 in ("en", "zh-TW", "ja", "ko")] + ["daily missions", "weekly missions", "dailies"])
    return page(lab("t_tasks", lang), desc, cav, srcs("daily_achievement, weekly_achievement, guide_daily, guide_weekly, guide_chapter", lang), al, body, lang)


# ---------------------------------------------------------------- achievements

ACH = T.rows("achievement@achievement.db")
ACH_ORDER = ["collection", "outgame", "ingame", "battle"]
NODES = {}
for _p in ("story_map(story)@story_map_node.db", "story_map@story_map_node.db", "story_map(battle)@story_map_node.db"):
    for _k, _v in T.rows(_p).items():
        NODES.setdefault(_k, _v)
CHAOS = T.rows("chaos@chaos.db")


def ach_ok(a):
    """Check the build references for story and Chaos exploration targets."""
    ct = a["condition_type"]
    link = a["opt_1_multiple_link"].strip("[]")
    if ct == "CLEAR_MAIN_STORY__ID":
        node = NODES.get(link)
        return bool(node) and node.get("no_use") == "NO"
    if ct == "CHAOS_EXPLORATION__ID_LEVEL":
        return a["opt_1_multiple_link"].strip("[]") in CHAOS
    return True


def ach_list():
    rows = [a for a in ACH.values() if ach_ok(a)]
    assert {a["category"] for a in rows} <= set(ACH_ORDER)
    assert all(a["grade"] in GRADE for a in rows)
    return rows


def ach_page(lang):
    rows = ach_list()
    body = []
    crystals = 0
    for cat in ACH_ORDER:
        sec = sorted((a for a in rows if a["category"] == cat), key=lambda a: int(a["id"].rsplit("_", 1)[1]))
        body += [f"## {gw('achievement_category_' + cat, lang)}", ""]
        t = []
        for a in sec:
            pairs = slots(a, "reward_{}_link_item_id", "item_{}_count", 2)
            crystals += sum(int(c) for i, c in pairs if i == "2000004")
            t.append([gw(a["name"], lang), GRADE[a["grade"]][lang], rewards(pairs, lang)])
        body += table([lab("name", lang), lab("grade", lang), lab("reward", lang)], t) + [""]
    cry = item("2000004", lang)
    k = len(rows)
    desc = {"en": f"{k} achievements in four categories give {n(crystals)} {cry} in total, some also a profile item.",
            "zh-TW": f"{k} 項成就分為四類，合計給 {n(crystals)} {cry}，部分另給個人資料道具。",
            "zh-CN": f"{k} 项成就分为四类，合计给「{cry}」{n(crystals)} 个，部分另给个人资料道具。",
            "ja": f"実績は 4 分類 {k} 件。合計 {n(crystals)} {cry}、一部はプロフィール用アイテムも。",
            "ko": f"업적은 4개 분류 {k}개이며 합계 {n(crystals)} {cry}, 일부는 프로필 아이템도 준다."}[lang]
    cav = {
        "en": "The total assumes completion of every achievement in build 166 and excludes daily and weekly tasks.",
        "zh-TW": "總額以完成 build 166 的全部成就計算，不含每日與每週任務獎勵。",
        "zh-CN": "总额按完成 build 166 的全部成就计算，不含每日和每周任务奖励。",
        "ja": "合計はビルド166の全実績達成時の値で、デイリー・ウィークリー任務の報酬を含まない。",
        "ko": "합계는 빌드 166의 모든 업적을 달성한 경우이며 일일·주간 임무 보상은 제외한다.",
    }[lang]
    return page(lab("t_ach", lang), desc, cav, srcs("achievement, item tables, story_map_node, chaos", lang), aliases("t_ach", ["achievement list"]), body, lang)


# ---------------------------------------------------------------- Simulation

SD = T.rows("simulation_content_define@simulation_content_define.db")
SC = T.rows("simulation_content_define@simulation_content_category.db")
SL = T.rows("simulation_content_define@simulation_content_list.db")
DR = T.rows("simulation_display_reward@simulation_display_reward.db")
UNLOCK = T.rows("unlock@unlock.db")
UCS = {}
for _p in ("unlock_condition_state@unlock_condition_state.db", "story_map@unlock_condition_state.db", "story_map(story)@unlock_condition_state.db"):
    for _k, _v in T.rows(_p).items():
        UCS.setdefault(_k, _v)
TITLES = T.rows("account_title@account_title.db")
SETS = json.loads((ROOT / "records" / "sets.json").read_text())["sets"]
assert len(SL) == 250 and len(SD) == 6
# The area names in the conditions of a first run (CHAOS_PLAY_ONCE).
AREA_SRC = EN.sources([CHAOS[s["condition_multiple_link"]]["title"] for s in UCS.values()
                       if s["condition_type"] == "CHAOS_PLAY_ONCE" and s["condition_multiple_link"] in CHAOS])


class NoWords(SystemExit):
    pass


def mission_name(title_id, lang):
    return gw(TITLES[title_id]["account_title_name"], lang)


def cond(cid, lang):
    """One unlock condition in words."""
    s = UCS.get(cid)
    if s is None:
        raise SystemExit(f"captain: unknown unlock condition {cid}")
    ct = s["condition_type"]
    if ct == "ACCOUNT_LEVEL":
        return lab("cap_lv", lang).format(s["condition_value"])
    if ct == "STORY_CLEAR" and cid in TITLES:
        return lab("promo_mission", lang).format(mission_name(cid, lang))
    if ct == "STORY_CLEAR":
        node = NODES[s["condition_multiple_link"]]
        assert node["no_use"] == "NO"
        return lab("ch", lang).format(node["ui_chapter"], gw(node["code_title"], lang), gw(node["name"], lang))
    if ct == "CHAOS_PLAY_ONCE":
        return lab("first_chaos", lang).format(EN.word(CHAOS[s["condition_multiple_link"]]["title"], lang))
    if ct == "HYPERSPACE_CONTENT_LIST_CLEAR":
        _, mode, num = s["condition_multiple_link"].split("_")
        return lab("basin_clear", lang).format(int(num), gw(f"hyperspace_content_define@title@hyperspace_{mode}", lang))
    if ct == "SIMULATION_CONTENT_CLEAR":
        return lab("clear_diff_kind", lang).format(s["condition_value"])
    if ct == "SIMULATION_CONTENT_LIST_CLEAR":
        return lab("clear_diff_stage", lang).format(s["condition_multiple_link"].rsplit("_", 1)[1])
    raise NoWords(f"captain: no words for condition type {ct} ({cid})")


def diff_req(r, lang):
    return SEP[lang].join(cond(c.strip(), lang) for c in r["difficulty_unlock_link_unlock_condition_state_id"].strip("[]").split(","))


def sim_rows(define_id):
    d = SD[define_id]
    cats = sorted((c for c in SC.values() if c["id"].startswith(d["link_simulation_content_category_key"] + "_")), key=lambda c: int(c["sort"]))
    out = []
    for c in cats:
        rows = sorted((r for r in SL.values() if r["id"].rsplit("_", 1)[0] == c["link_simulation_content_list_key"]), key=lambda r: int(r["difficulty"]))
        assert rows and all(r["link_simulation_content_define_id"] == define_id for r in rows)
        out.append(rows)
    return out


def shown(r, lang):
    dr = DR[r["link_simulation_display_reward_id"]]
    ids = [dr[f"display_{i}_link_item_id"] for i in range(1, 11) if dr[f"display_{i}_link_item_id"] != "-1"]
    for i in ids:
        ml = ITEM[i].get("multiple_link", "none")
        if ITEM[i].get("item_type") == "ITEM_PIECE_SET":
            assert ml in SETS, f"Simulation shows a set not on the global list: {ml}"
    names = list(dict.fromkeys(item(i, lang) for i in ids))
    return SEP[lang].join(names)


def groups(rows, lang):
    """Consecutive difficulties that show the same items, as (\"1–3\", items)."""
    out = []
    for r in rows:
        s = shown(r, lang)
        d = int(r["difficulty"])
        if out and out[-1][2] == s:
            out[-1][1] = d
        else:
            out.append([d, d, s])
    return [(f"{a}" if a == b else f"{a}–{b}", s) for a, b, s in out]


def sim_page(lang):
    head = [gw("unlock@name@unlock_simulation", lang), lab("stages", lang), lab("diffs", lang), gw("item@name@2000002", lang), lab("aether_over", lang),
            lab("limit", lang), lab("requirement", lang)]
    overview, sections = [], []
    diff_table = {}
    for did in sorted(SD, key=lambda k: int(SD[k]["sort"])):
        d = SD[did]
        stages = sim_rows(did)
        allr = [r for rows in stages for r in rows]
        st = {r["enter_stamina"] for r in allr}
        over = {r["limit_over_enter_stamina"] for r in allr}
        assert len(st) == 1 and len(over) == 1, did
        nd = {len(rows) for rows in stages}
        assert len(nd) == 1, did
        u = UNLOCK[d["link_unlock_id"]]
        conds = [c for c in u["link_unlock_condition_state_id"].strip("[]").split(",") if c]
        req = SEP[lang].join(cond(c, lang) for c in conds)
        limit = lab("per_week", lang).format(d["limit_count"]) if d["limit_type"] == "LIMIT_WEEK" else ""
        assert d["limit_type"] in ("NONE", "LIMIT_WEEK"), d["limit_type"]
        st, over = st.pop(), over.pop()
        assert limit or st == over, did
        overview.append([gw(d["title"], lang), len(stages), nd.pop(), st, over if limit else "", limit, req])
        # stage sections
        sec = [f"## {gw(d['title'], lang)}", ""]
        t = []
        for rows in stages:
            name = gw(rows[0]["title"], lang)
            extra = ""
            if rows[0]["link_unlock_id"] != "none":
                uu = UNLOCK[rows[0]["link_unlock_id"]]
                extra = SEP[lang].join(cond(c, lang) for c in uu["link_unlock_condition_state_id"].strip("[]").split(",") if c)
            for i, (rng, s) in enumerate(groups(rows, lang)):
                t.append([name if i == 0 else "", rng, s] + ([extra if i == 0 else ""] if any(r[0]["link_unlock_id"] != "none" for r in stages) else []))
        h = [lab("stage", lang), lab("difficulty", lang), lab("shown", lang)]
        if any(r[0]["link_unlock_id"] != "none" for r in stages):
            h.append(lab("requirement", lang))
        sec += table(h, t) + [""]
        sections += sec
        # difficulty requirements: the same for every stage of a mode; collected from the 10-difficulty modes
        sig = [[(r["difficulty"], r["difficulty_unlock_link_world_level_id"], diff_req(r, "en")) for r in rows] for rows in stages]
        assert all(x == sig[0] for x in sig), f"difficulty rules differ inside {did}"
        for r in stages[0]:
            e = diff_table.setdefault(int(r["difficulty"]), {"world": set(), "req": {}})
            e["world"].add(r["difficulty_unlock_link_world_level_id"])
            e["req"].setdefault(diff_req(r, lang), []).append(gw(d["title"], lang))
    # Difficulties 1–6 share their rules across modes; 7–10 (Memory Fragments, Challenges) need the previous one cleared.
    dt = []
    for k in sorted(diff_table):
        e = diff_table[k]
        assert len(e["world"]) == 1, k
        reqs = e["req"]
        cell = next(iter(reqs)) if len(reqs) == 1 else SEMI[lang].join(f"{SEP[lang].join(m)}{COLON[lang]}{q}" for q, m in reqs.items())
        dt.append([k, e["world"].pop(), cell])
    body = table(head, overview) + ["", f"## {lab('diff_title', lang)}", ""] + table([lab("difficulty", lang), lab("world", lang), lab("requirement", lang)], dt) + [""] + sections
    challenge = SD["content_boss"]
    challenge_stage = sim_rows("content_boss")[0][0]
    assert (challenge["limit_type"], challenge["limit_count"], challenge_stage["enter_stamina"],
            challenge_stage["limit_over_enter_stamina"]) == ("LIMIT_WEEK", "3", "0", "30")
    stage_count = sum(len(sim_rows(did)) for did in SD)
    options = len(SL)
    desc = {"en": f"Simulation grants materials across {stage_count} stages and {options} stage-difficulty combinations.",
            "zh-TW": f"模擬有 {stage_count} 個素材關卡，共 {options} 種關卡與難度組合。",
            "zh-CN": f"模拟有 {stage_count} 个素材关卡，共 {options} 种关卡与难度组合。",
            "ja": f"シミュレーションには素材を得られるステージが {stage_count} 種あり、難易度との組み合わせは全 {options} 通り。",
            "ko": f"시뮬레이션의 재료 스테이지는 {stage_count}개이며, 스테이지와 난이도 조합은 {options}개다."}[lang]
    cav = {"en": "Challenges cost 0 Aether for the first three entries each week and 30 per entry thereafter.",
           "zh-TW": "挑戰每週前 3 次不消耗埃忒耳，其後每次消耗 30。",
           "zh-CN": "挑战每周前 3 次不消耗 Aether，其后每次消耗 30。",
           "ja": "挑戦は毎週3回までエーテル消費が0、それ以降は1回につき30。",
           "ko": "도전은 매주 처음 3회 에테르 소모량이 0이며, 이후에는 1회에 30이다."}[lang]
    al = aliases("t_sim", ["Simulation stages", "material stages", "シミュレーション", "시뮬레이션"])
    return page(lab("t_sim", lang), desc, cav, srcs("simulation_content_define, simulation_content_category, simulation_content_list, simulation_display_reward, unlock, unlock_condition_state, story_map_node, account_title, chaos", lang, AREA_SRC), al, body, lang)


L.update({
    "stages": {"en": "Stages", "zh-TW": "關卡", "zh-CN": "关卡", "ja": "ステージ", "ko": "스테이지"},
    "diffs": {"en": "Difficulties", "zh-TW": "難度數", "zh-CN": "难度数", "ja": "難易度の数", "ko": "난이도 수"},
    "aether_over": {"en": "Aether beyond the limit", "zh-TW": "超過次數上限後的埃忒耳", "zh-CN": "超过次数上限后的 Aether", "ja": "上限超過後のエーテル", "ko": "한도 초과 후 에테르"},
    "limit": {"en": "Limit", "zh-TW": "次數上限", "zh-CN": "次数上限", "ja": "回数上限", "ko": "횟수 한도"},
    "per_week": {"en": "{0} per week", "zh-TW": "每週 {0} 次", "zh-CN": "每周 {0} 次", "ja": "週 {0} 回", "ko": "주 {0}회"},
    "stage": {"en": "Stage", "zh-TW": "關卡", "zh-CN": "关卡", "ja": "ステージ", "ko": "스테이지"},
    "difficulty": {"en": "Difficulty", "zh-TW": "難度", "zh-CN": "难度", "ja": "難易度", "ko": "난이도"},
    "shown": {"en": "Rewards shown", "zh-TW": "顯示的獎勵", "zh-CN": "显示的奖励", "ja": "表示される報酬", "ko": "표시되는 보상"},
    "clear_diff_kind": {"en": "Clear difficulty {0} in any stage of the same kind", "zh-TW": "在同類任一關卡通關難度 {0}", "zh-CN": "在同类任一关卡通关难度 {0}", "ja": "同じ種類のいずれかのステージで難易度 {0} をクリア", "ko": "같은 종류의 아무 스테이지에서 난이도 {0} 클리어"},
    "clear_diff_stage": {"en": "Clear difficulty {0} of the same stage", "zh-TW": "通關同一關卡的難度 {0}", "zh-CN": "通关同一关卡的难度 {0}", "ja": "同じステージの難易度 {0} をクリア", "ko": "같은 스테이지의 난이도 {0} 클리어"},
    "world": {"en": "World Lv.", "zh-TW": "世界等級", "zh-CN": "世界等级", "ja": "ワールドレベル", "ko": "월드 레벨"},
    "diff_title": {"en": "Difficulty requirements", "zh-TW": "難度解鎖條件", "zh-CN": "难度解锁条件", "ja": "難易度の解禁条件", "ko": "난이도 해금 조건"},
})


# ---------------------------------------------------------------- unlocks, Prayer

ASK = T.rows("account_skill@account_skill.db")
RESEARCH = T.rows("town_research_node_level@town_research_node_level.db")
RESEARCH_NODES = T.rows("town_research@town_research.db")
GATE_DISAGREEMENTS = ("unlock_hyperspace_content_1", "unlock_hyperspace_content_2",
                      "unlock_gacha", "unlock_supporter_disassemble", "unlock_guide")
SYN = T.rows("synchro@synchro.db")
PRESET = T.rows("combatant_preset@combatant_preset.db")
# Unlocks shown: those of a mode, menu or feature a player looks for. Left out: time-limited content
# (event, season pass, Perk lobby mode, Merit Battle), a feature the client marks as not yet available
# (auto_battle), and UI or tutorial switches without a name.
UNLOCK_SKIP = {"unlock_event", "unlock_season_pass", "unlock_lobby_mode_live_event", "unlock_auto_battle", "unlock_disaster_rank",
               "unlock_story_node_1_4", "unlock_story_node_1_5", "unlock_battle_node_1_4", "unlock_story_node_1_6_1", "unlock_abyss_01_01_1",
               "unlock_zero_skill_tab_2", "unlock_zero_skill_tab_3", "unlock_synchro", "unlock_simulation_boss",
               "unlock_simulation_growth", "unlock_story_chapter_2", "unlock_story_chapter_3",
               "unlock_story_chapter_4", "unlock_story_chapter_5", "unlock_chaos_embody_chaos_1"}
# Unlocks the client gives no name of their own: the name of the screen they open.
UNLOCK_NAME = {"unlock_disaster": "top_menu@scene_name@page_disaster_main", "unlock_tower": "ui_tower_title", "unlock_piece": "ui_piece"}


def unlock_name(u, lang):
    sim = gw("unlock@name@unlock_simulation", lang)
    for d in SD.values():
        if d["link_unlock_id"] == u["id"]:
            return f"{sim}{COLON[lang]}{gw(d['title'], lang)}"
    for r in SL.values():
        if r["link_unlock_id"] == u["id"]:
            return f"{sim}{COLON[lang]}{gw(r['title'], lang)}"
    for k in (UNLOCK_NAME.get(u["id"]), u["unlock_name"], f"unlock@name@{u['id']}"):
        if k and k != "none" and T.text("en").get(k):
            return gw(k, lang)
    return None


def unlock_rows(lang):
    by_level, by_other = {}, {}
    for u in UNLOCK.values():
        if u["id"] in UNLOCK_SKIP or u["id"] in GATE_DISAGREEMENTS or u["id"] == "unlock_battle_node_01_01_16":
            continue
        name = unlock_name(u, lang)
        if not name:
            continue
        conds = [c for c in u["link_unlock_condition_state_id"].strip("[]").split(",") if c]
        if not conds or any(c not in UCS for c in conds):
            continue
        try:
            [cond(c, lang) for c in conds]
        except NoWords:
            continue  # a tutorial step or other condition the page cannot name
        lvl = [c for c in conds if UCS[c]["condition_type"] == "ACCOUNT_LEVEL"]
        rest = [c for c in conds if c not in lvl]
        if lvl:
            v = int(UCS[lvl[0]]["condition_value"])
            assert v <= MAX_LV, (u["id"], v)
            entry = lab("also", lang).format(name, SEP[lang].join(cond(c, lang) for c in rest)) if rest else name
            by_level.setdefault(v, []).append(entry)
        else:
            key = SEP[lang].join(cond(c, lang) for c in rest)
            by_other.setdefault(key, {"order": min(cond_order(c) for c in rest), "names": []})["names"].append(name)
    sync = gw("ui_synchro", lang)
    for s in SYN.values():
        lv = s["link_unlock_condition_state_id"].strip("[]")
        by_level.setdefault(int(UCS[lv]["condition_value"]), []).append(f"{sync} {lab('sync_stage', lang).format(s['level'])}")
    return by_level, by_other


def cond_order(cid):
    """Story order of a condition: chapter, then the node's sort order; other kinds after the story."""
    s = UCS[cid]
    if s["condition_type"] == "CHAOS_PLAY_ONCE":
        return (0, 0)
    if s["condition_type"] == "STORY_CLEAR":
        node = NODES[s["condition_multiple_link"]]
        return (int(node["ui_chapter"]), int(node.get("sort_order") or 0))
    return (99, 0)


def promotion_missions(lang):
    rows = []
    for title in TITLES.values():
        condition = UCS[title["link_unlock_condition_state_id"]]
        node = NODES[condition["condition_multiple_link"]]
        story, account_level = node["enter_cond_link_unlock_condition_state_id"].split(" && ")
        assert UCS[account_level]["condition_type"] == "ACCOUNT_LEVEL"
        rows.append([mission_name(title["id"], lang), UCS[account_level]["condition_value"], cond(story, lang)])
    return sorted(rows, key=lambda row: int(row[1]))


def conflicting_gates(lang):
    rows = []
    for uid in GATE_DISAGREEMENTS:
        entry = UNLOCK[uid]
        gates = [cond(cid, lang) for cid in entry["link_unlock_condition_state_id"].strip("[]").split(",")]
        if uid.startswith("unlock_hyperspace"):
            number = {"unlock_hyperspace_content_1": 27, "unlock_hyperspace_content_2": 37}[uid]
            title_id = {"unlock_hyperspace_content_1": "account_title_03", "unlock_hyperspace_content_2": "account_title_04"}[uid]
            client_text = T.text(LANGS[lang][1] or "en")
            assert str(number) in client_text[f"unlock@lock_text@{uid}"]
            english = T.text("en")
            assert english[TITLES[title_id]["account_title_name"]] in english[f"unlock@lock_noti@{uid}"]
            notices = lab("different_prompts", lang).format(
                lab("cap_lv", lang).format(number), lab("promo_mission", lang).format(mission_name(title_id, lang)))
        else:
            # The story title in the lock notice is used separately from the node ID in unlock.
            client_text = T.text(LANGS[lang][1] or "en")
            story_name = "story_map_node@name@story_01_01_5"
            assert client_text[story_name] in client_text[f"unlock@lock_noti@{uid}"]
            notices = gw(story_name, lang)
        rows.append([unlock_name(entry, lang), SEP[lang].join(gates), notices])
    return rows


def unlock_page(lang):
    by_level, by_other = unlock_rows(lang)
    rows = [[lv, SEP[lang].join(v)] for lv, v in sorted(by_level.items())]
    other = [[k, SEP[lang].join(dict.fromkeys(v["names"]))] for k, v in sorted(by_other.items(), key=lambda kv: kv[1]["order"])]
    pray = gw("ui_account_skill_title", lang)
    prow = []
    for a in sorted(ASK.values(), key=lambda a: int(UCS[a["link_unlock_condition_state_id"].strip("[]")]["condition_value"]) if a["link_unlock_condition_state_id"].strip("[]") else 0):
        lv = a["link_unlock_condition_state_id"].strip("[]")
        requirements = [cond(lv, lang)] if lv else []
        if rank := a["link_town_research_node_level_id"]:
            research = RESEARCH[rank]
            assert research["town_research_eff"] == "UNLOCK_FIRST_SKILL__ID"
            assert research["opt_1_multiple_link"] == f"[{a['id']}]"
            requirements.append(lab("research_cost", lang).format(
                rewards([(research["need_link_item_id"], research["need_item_count"])], lang)))
            node = RESEARCH_NODES[research["link_town_research_id"]]
            if count := int(node["unlock_node_level_count"]):
                requirements.append(lab("research_ranks", lang).format(count))
            for predecessor in filter(None, node["prev_link_town_research_id"].strip("[]").split(",")):
                title = gw(RESEARCH[f"{predecessor.strip()}_1"]["title"], lang)
                requirements.append(lab("research_predecessor", lang).format(title))
        prow.append([gw(a["name"], lang), SEP[lang].join(requirements) or lab("from_start", lang)])
    body = [f"## {lab('by_level', lang)}", ""] + table([lab("lv", lang), lab("unlocks", lang)], rows) + ["",
            f"## {lab('by_story', lang)}", ""] + table([lab("requirement", lang), lab("unlocks", lang)], other) + ["",
            f"## {lab('promotions', lang)}", ""] + table([lab("name", lang), lab("lv", lang), lab("requirement", lang)], promotion_missions(lang)) + ["",
            f"## {pray}", ""] + table([lab("name", lang), lab("requirement", lang)], prow) + ["",
            f"## {lab('gate_conflicts', lang)}", ""] + table([lab("name", lang), lab("data_gate", lang), lab("lock_text", lang)], conflicting_gates(lang)) + [""]
    first = min(by_level)
    desc = {"en": f"Modes and menus unlock by Captain level, from {first} to {max(by_level)}, or by story progress.",
            "zh-TW": f"各模式與選單依艦長等級（{first} 至 {max(by_level)} 級）或故事進度解鎖。",
            "zh-CN": f"各模式与菜单依舰长等级（{first} 至 {max(by_level)} 级）或故事进度解锁。",
            "ja": f"各モードとメニューは艦長レベル（{first}～{max(by_level)}）またはストーリー進行で解禁される。",
            "ko": f"각 모드와 메뉴는 함장 레벨({first}~{max(by_level)}) 또는 스토리 진행으로 해금된다."}[lang]
    cav = {"en": "Three Prayers require research in Ark City in addition to the Captain level condition.",
           "zh-TW": "三種祈願除了艦長等級條件，還需要方舟都市的研究。",
           "zh-CN": "三种祈愿除了舰长等级条件，还需要方舟都市的研究。",
           "ja": "3つの祈願は、艦長レベルに加えてアークシティでの研究を必要とする。",
           "ko": "기원 3종에는 함장 레벨 조건과 함께 아크 시티 연구가 필요하다."}[lang]
    al = aliases("t_unlock", ["unlock levels", "content unlock", "Prayer", "祈願", "기원", "account skills"])
    return page(lab("t_unlock", lang), desc, cav, srcs("unlock, unlock_condition_state, story_map_node, account_title, account_skill, synchro, town_research, town_research_node_level, hyperspace_content_define, chaos", lang, AREA_SRC), al, body, lang)


L.update({
    "by_level": {"en": "By Captain level", "zh-TW": "依艦長等級", "zh-CN": "依舰长等级", "ja": "艦長レベル別", "ko": "함장 레벨별"},
    "by_story": {"en": "By story and missions", "zh-TW": "依故事與任務", "zh-CN": "依故事与任务", "ja": "ストーリー・任務別", "ko": "스토리·임무별"},
    "promotions": {"en": "Captain promotion missions", "zh-TW": "艦長升階任務", "zh-CN": "舰长升阶任务", "ja": "艦長の昇格任務", "ko": "함장 진급 임무"},
    "research_cost": {"en": "Ark City research ({0})", "zh-TW": "方舟都市研究（{0}）", "zh-CN": "方舟都市研究（{0}）", "ja": "アークシティでの研究（{0}）", "ko": "아크 시티 연구 ({0})"},
    "research_ranks": {"en": "{0} researched ranks", "zh-TW": "已完成 {0} 個研究階級", "zh-CN": "已完成 {0} 个研究等级",
                       "ja": "研究済みランクが合計{0}", "ko": "연구 완료 랭크 {0}개"},
    "research_predecessor": {"en": "research prerequisite: {0}", "zh-TW": "前置研究：{0}", "zh-CN": "前置研究：{0}",
                             "ja": "前提研究「{0}」", "ko": "선행 연구 {0}"},
    "gate_conflicts": {"en": "Conflicting unlock requirements", "zh-TW": "解鎖條件差異", "zh-CN": "解锁条件差异", "ja": "表記が異なる解禁条件", "ko": "서로 다른 해금 조건"},
    "data_gate": {"en": "Unlock table", "zh-TW": "解鎖資料表", "zh-CN": "解锁数据表", "ja": "解禁条件データ", "ko": "해금 데이터"},
    "different_prompts": {"en": "{0} on lock label, {1} in notice", "zh-TW": "鎖定標籤為{0}，通知為{1}", "zh-CN": "锁定标签为{0}，通知为{1}", "ja": "ロック表示は{0}、通知は{1}", "ko": "잠금 표시는 {0}, 안내 문구는 {1}"},
    "lock_text": {"en": "Lock prompts", "zh-TW": "鎖定提示", "zh-CN": "锁定提示", "ja": "ロック中の表示", "ko": "잠금 안내"},
})


# ---------------------------------------------------------------- Protos Synchronization

def sync_rows():
    en = T.text("en")
    out = []
    for s in sorted(SYN.values(), key=lambda s: int(s["level"])):
        cap = int(UCS[s["link_unlock_condition_state_id"].strip("[]")]["condition_value"])
        lv = int(PRESET[s["synchro_link_combatant_preset_id"]]["char_level"])
        text = re.sub(r"<[^>]*>", "", en[s["desc"]]).replace("<br>", "\n")
        hc = int(re.search(r"Reach Captain Level (\d+)", text).group(1))
        hl = int(re.search(r"Combatant Level: (\d+)", text).group(1))
        if (hc, hl) != (cap, lv):
            raise SystemExit(f"captain: synchro help and tables differ: {s['id']} {(hc, hl)} != {(cap, lv)}")
        out.append((int(s["level"]), cap, lv))
    return out


def sync_page(lang):
    rows = sync_rows()
    unl = UCS[UNLOCK["unlock_synchro"]["link_unlock_condition_state_id"].strip("[]")]["condition_value"]
    assert int(unl) == rows[0][1]
    t = [[lab("sync_stage", lang).format(s), c, lv] for s, c, lv in rows]
    body = table([lab("stage_col", lang), lab("lv", lang), lab("comb_lv", lang)], t) + [""]
    lo, hi = rows[0], rows[-1]
    desc = {"en": f"Protos Synchronization sets a registered combatant to level {lo[2]} to {hi[2]}, in {len(rows)} stages from Captain level {lo[1]}.",
            "zh-TW": f"浮斯特同步讓登錄的戰鬥員以固定等級作戰，分 {len(rows)} 階段，艦長 {lo[1]} 級解鎖，等級 {lo[2]} 至 {hi[2]}。",
            "zh-CN": f"Protos Synchronization 让登记的战斗员以固定等级作战，分 {len(rows)} 阶段，舰长 {lo[1]} 级解锁，等级 {lo[2]} 至 {hi[2]}。",
            "ja": f"ファースト同期化は登録した戦闘員を固定レベルにする機能。{len(rows)} 段階、艦長レベル {lo[1]} で解禁、レベル {lo[2]}～{hi[2]}。",
            "ko": f"퍼스트 동기화는 등록한 전투원을 고정 레벨로 맞추는 기능으로, {len(rows)}단계이며 함장 레벨 {lo[1]}에 해금되고 레벨은 {lo[2]}~{hi[2]}이다."}[lang]
    assert all(re.findall(r"[0-9]+", T.text(tl)["ui_warning_synchro_desc"]) == ["72"] for tl in ("en", "zht", "ja", "ko"))
    cav = {"en": "After removing a combatant, you must wait 72 hours before assigning another.",
           "zh-TW": "解除戰鬥員後，需等待 72 小時才能重新配置。",
           "zh-CN": "解除战斗员后，需要等待 72 小时才能重新配置。",
           "ja": "戦闘員の解除後、再編成には 72 時間かかる。",
           "ko": "전투원 해제 후 72시간이 지나야 다시 편성할 수 있다."}[lang]
    al = aliases("t_sync", ["Synchronization", "Protos Sync", "浮斯特同步", "ファースト同期化", "퍼스트 동기화", "同步"])
    return page(lab("t_sync", lang), desc, cav, srcs("synchro, combatant_preset, unlock, unlock_condition_state", lang), al, body, lang)


L.update({
    "stage_col": {"en": "Stage", "zh-TW": "階段", "zh-CN": "阶段", "ja": "段階", "ko": "단계"},
    "comb_lv": {"en": "Combatant level", "zh-TW": "戰鬥員等級", "zh-CN": "战斗员等级", "ja": "戦闘員レベル", "ko": "전투원 레벨"},
})


# ---------------------------------------------------------------- Aether and Crystal costs

RC = T.rows("currency_item_recharge@currency_item_recharge.db")
LIM = T.rows("item_amount_limit@item_amount_limit.db")
CUR = T.rows("currency_define@currency_define.db")
AETHER = "2000002"
assert CUR["stamina_currency"]["multiple_link"] == AETHER


def costs(r):
    return [int(r[f"need_{i}_count"]) for i in range(1, 9) if r.get(f"need_{i}_count", "-1") != "-1"]


def daily(r, lang):
    return lab("per_day", lang).format(r["limit_count"]) if r["limit_type"] == "LIMIT_DAY" and r["limit_count"] != "-1" else ""


def aether_page(lang):
    a = item(AETHER, lang)
    refill, crystal_steps, exch, exchange_caps = [], None, [], set()
    for r in RC.values():
        if AETHER not in (r["need_link_item_id"], r["recharge_link_item_id"]):
            continue
        got = item(r["recharge_link_item_id"], lang)
        if r["recharge_type"] == "AETHER_CELL":
            spend = item(r["display_need_link_item_id"], lang)
        else:
            spend = item(r["need_link_item_id"], lang)
        c = costs(r)
        if r["recharge_link_item_id"] == AETHER:
            if len(set(c)) > 1:
                crystal_steps = (r, c)
                cost = f"{min(c)}–{max(c)}"
            else:
                cost = n(c[0])
            refill.append([spend, cost, n(r["recharge_count"]), daily(r, lang)])
        elif r["need_link_item_id"] == AETHER:
            exchange_caps.add(r["recharge_link_item_id"])
            exch.append([got, n(r["recharge_count"]), n(c[0]), n(LIM[r["recharge_link_item_id"]]["amount_limit_count"]) if r["recharge_link_item_id"] in LIM else ""])
    assert crystal_steps, "no Crystal refill of Aether"
    r, steps = crystal_steps
    cry = item("2000004", lang)
    body = [f"## {lab('refill', lang)}", ""] + table([lab("spend", lang), lab("amount", lang), a, lab("limit_day", lang)], refill) + ["",
            f"### {lab('cry_steps', lang)}", ""] + table([lab("nth", lang), cry], [[i + 1, x] for i, x in enumerate(steps)]) + ["",
            f"## {lab('exchange', lang)}", ""] + table([lab("get", lang), lab("amount", lang), a, lab("hold", lang)], exch) + ["",
            f"## {lab('holdlim', lang)}", ""] + table([lab("item_col", lang), lab("hold", lang)], [[item(k, lang), n(v["amount_limit_count"])] for k, v in LIM.items() if k not in exchange_caps]) + [""]
    body += [f"## {item('3930007', lang)}", "",
             {"en": "Aether Cells accumulate only while normal Aether is full, at one per 18 minutes, up to 2,400. They can be spent once normal Aether drops below its cap.",
              "zh-TW": "一般埃忒耳滿額期間，每 18 分鐘補充 1 個埃忒耳槽，最多存放 2,400 個。一般埃忒耳低於上限才可使用埃忒耳槽。",
              "zh-CN": "普通 Aether 达到上限时，每 18 分钟补充 1 个 Aether Cell，最多储存 2,400 个。普通 Aether 低于上限时才可使用。",
              "ja": "通常のエーテルが上限に達している間は、18分ごとにエーテルセルが1個貯まり、最大2,400個まで保存できる。通常のエーテルが上限を下回ると使用できる。",
              "ko": "일반 에테르가 최대치일 때만 18분마다 에테르 셀 1개가 충전되며, 최대 2,400개까지 저장된다. 일반 에테르가 최대치 아래로 내려가면 사용할 수 있다."}[lang], ""]
    for locale in ("en", "zht", "ja", "ko"):
        text = T.text(locale)["item@desc@3930007"]
        assert "18" in text and "2,400" in text
    assert steps == [50, 50, 70, 70, 100, 100, 150, 150] and int(r["limit_count"]) == len(steps)
    total = sum(steps)
    k = len(steps)
    gain = int(r["recharge_count"])
    desc = {"en": f"Aether is the stamina of Simulation and other modes; {k} daily refills of {gain} cost {min(steps)} to {max(steps)} Crystals each.",
            "zh-TW": f"埃忒耳是模擬等模式消耗的體力；每天可用水晶補充 {k} 次，每次 {gain}，花費 {min(steps)} 至 {max(steps)} 水晶。",
            "zh-CN": f"Aether 是模拟等模式消耗的体力；每天可用水晶补充 {k} 次，每次 {gain}，花费 {min(steps)} 至 {max(steps)} 水晶。",
            "ja": f"エーテルはシミュレーションなどのスタミナ。クリスタルでの回復は 1 日 {k} 回、1 回 {gain}、{min(steps)}～{max(steps)} 個。",
            "ko": f"에테르는 시뮬레이션 등의 스태미나다. 크리스탈 충전은 하루 {k}회, 1회 {gain}, 크리스탈 {min(steps)}~{max(steps)}개가 든다."}[lang]
    if lang == "zh-CN":
        desc = f"「{a}」是模拟等模式消耗的体力；每天可用「{cry}」补充 {k} 次，每次 {gain}，每次 {min(steps)} 至 {max(steps)} 个。"
    cav = {"en": f"The Crystal price increases after every two refills. All {k} cost {total} Crystals.",
           "zh-TW": f"每補充兩次後，水晶價格提高。{k} 次合計 {total} 水晶。",
           "zh-CN": f"每补充两次后，用「{cry}」补充的价格提高。{k} 次合计 {total} 个。",
           "ja": f"クリスタルでの回復価格は2回ごとに上がり、{k} 回で計 {total} 個。",
           "ko": f"크리스탈 충전 가격은 2회마다 오르며 {k}회 합계 {total}개다."}[lang]
    al = aliases("t_aether", ["Aether refill", "stamina", "AP", "體力", "スタミナ", "스태미나", "埃忒耳"])
    return page(lab("t_aether", lang), desc, cav, srcs("currency_item_recharge, item_amount_limit, currency_define", lang), al, body, lang)


L.update({
    "refill": {"en": "Refills", "zh-TW": "補充", "zh-CN": "补充", "ja": "回復", "ko": "충전"},
    "spend": {"en": "Spent", "zh-TW": "消耗", "zh-CN": "消耗", "ja": "消費", "ko": "소모"},
    "amount": {"en": "Amount", "zh-TW": "數量", "zh-CN": "数量", "ja": "数量", "ko": "수량"},
    "limit_day": {"en": "Daily limit", "zh-TW": "每日上限", "zh-CN": "每日上限", "ja": "1 日の上限", "ko": "일일 한도"},
    "per_day": {"en": "{0} per day", "zh-TW": "每日 {0} 次", "zh-CN": "每日 {0} 次", "ja": "1 日 {0} 回", "ko": "하루 {0}회"},
    "cry_steps": {"en": "Crystal price by refill of the day", "zh-TW": "當天第幾次補充的水晶價格", "zh-CN": "当天第几次补充的 Crystals 价格", "ja": "当日の回数ごとのクリスタル価格", "ko": "당일 충전 횟수별 크리스탈 가격"},
    "nth": {"en": "Refill", "zh-TW": "次數", "zh-CN": "次数", "ja": "回数", "ko": "횟수"},
    "exchange": {"en": "Items bought with Aether", "zh-TW": "以埃忒耳兌換的道具", "zh-CN": "以 Aether 兑换的道具", "ja": "エーテルで交換するアイテム", "ko": "에테르로 교환하는 아이템"},
    "get": {"en": "Item", "zh-TW": "道具", "zh-CN": "道具", "ja": "アイテム", "ko": "아이템"},
    "item_col": {"en": "Item", "zh-TW": "道具", "zh-CN": "道具", "ja": "アイテム", "ko": "아이템"},
    "hold": {"en": "Hold limit", "zh-TW": "持有上限", "zh-CN": "持有上限", "ja": "所持上限", "ko": "보유 한도"},
    "holdlim": {"en": "Hold limits on purchases", "zh-TW": "購買時的持有上限", "zh-CN": "购买时的持有上限",
                "ja": "購入時の所持上限", "ko": "구매 시 보유 한도"},
})


# ---------------------------------------------------------------- standard rescue pool

GL = T.rows("gacha_list@gacha_list.db")
POOL = T.rows("gacha_pool@gacha_pool.db")
PARTNERS = B.PARTNERS
RELEASED = B.RELEASED
BWIKI_SRC = {"title": "卡厄思梦境 BWIKI：战斗员与伙伴名称（CC BY-NC-SA 3.0）", "url": "https://wiki.biligame.com/czn/"}


def pool(group):
    return [r["multiple_link"] for r in POOL.values() if r["group"] == group]


def pool_page(lang):
    gc, gs = GL["gacha_general"], GL["gacha_general_supporter"]
    assert gc["is_seasonal"] == gs["is_seasonal"] == "NO"
    for k in ("sr_combatant_pool_link_gacha_pool_group", "sr_supporter_pool_link_gacha_pool_group", "r_pool_link_gacha_pool_group"):
        assert gc[k] == gs[k], k
    ssr_c, ssr_s = pool(gc["ssr_pool_link_gacha_pool_group"]), pool(gs["ssr_pool_link_gacha_pool_group"])
    sr_c, sr_s, r_s = pool(gc["sr_combatant_pool_link_gacha_pool_group"]), pool(gc["sr_supporter_pool_link_gacha_pool_group"]), pool(gc["r_pool_link_gacha_pool_group"])
    # Fail closed: a pool whose every member an official notice names is listed by name; otherwise only its size.
    assert all(c in RELEASED for c in ssr_c) and all(c in RELEASED for c in sr_c), "unreleased combatant in the standard pool"
    assert all(p in PARTNERS for p in ssr_s), "unpublished ★5 partner in the standard pool"
    named_s = {"sr": all(p in PARTNERS for p in sr_s), "r": all(p in PARTNERS for p in r_s)}
    p = P(lang)
    star = B.L["star"][lang]
    cname = lambda c: f"[{B.names_of(c)[lang] or B.names_of(c)['en']}]({p}/combatants/{RELEASED[c]['slug']}/)"
    pname = lambda c: f"[{B.pnames(c)[lang] or B.pnames(c)['en']}]({p}/partners/{PARTNERS[c]['slug']}/)"
    rc, rs = tags(gw(gc["name"], lang)), tags(gw(gs["name"], lang))
    pools = [[star.format(n=5) + " " + lab("combatant", lang), len(ssr_c), rc],
             [star.format(n=5) + " " + lab("partner", lang), len(ssr_s), rs],
             [star.format(n=4) + " " + lab("combatant", lang), len(sr_c), f"{rc}{SEP[lang]}{rs}"],
             [star.format(n=4) + " " + lab("partner", lang), len(sr_s), f"{rc}{SEP[lang]}{rs}"],
             [star.format(n=3) + " " + lab("partner", lang), len(r_s), f"{rc}{SEP[lang]}{rs}"]]
    body = table([lab("pool", lang), lab("size", lang), lab("rescue", lang)], pools) + ["",
            f"## {star.format(n=5)} {lab('combatant', lang)}", "", SEP[lang].join(sorted((cname(c) for c in ssr_c), key=lambda s: s.lower())), "",
            f"## {star.format(n=5)} {lab('partner', lang)}", "", SEP[lang].join(sorted((pname(c) for c in ssr_s), key=lambda s: s.lower())), "",
            f"## {star.format(n=4)} {lab('combatant', lang)}", "", SEP[lang].join(sorted((cname(c) for c in sr_c), key=lambda s: s.lower())), ""]
    if named_s["sr"]:
        body += [f"## {star.format(n=4)} {lab('partner', lang)}", "", SEP[lang].join(sorted(pname(c) for c in sr_s)), ""]
    seasonal = sorted(c for c, r in RELEASED.items() if r.get("kind") == "seasonal")
    assert not set(seasonal) & set(ssr_c), "a seasonal combatant is in the standard pool"
    desc = {"en": f"The standard rescues draw ★5 from {len(ssr_c)} combatants or {len(ssr_s)} partners; both share the ★4 and ★3 pools.",
            "zh-TW": f"常駐救援的★5 從 {len(ssr_c)} 名戰鬥員或 {len(ssr_s)} 名夥伴中抽出，兩者共用★4 與★3 卡池。",
            "zh-CN": f"常驻救援的★5 从 {len(ssr_c)} 名战斗员或 {len(ssr_s)} 名伙伴中抽出，两者共用★4 与★3 卡池。",
            "ja": f"常設救出の★5 は戦闘員 {len(ssr_c)} 名またはパートナー {len(ssr_s)} 名から。★4・★3 の対象は共通。",
            "ko": f"상시 구출의 ★5는 전투원 {len(ssr_c)}명 또는 파트너 {len(ssr_s)}명 중에서 나오며, ★4·★3 대상은 공통이다."}[lang]
    types = T.rows("gacha_type@gacha_type.db")
    assert all(types[g["link_gacha_type_id"]]["gacha_cost_link_item_id"] == "2000016" and g["gacha_1_cost"] == "1"
               for g in (gc, gs))
    anchor = item("2000016", lang)
    cav = {"en": f"One draw in either standard rescue costs one {anchor}.",
           "zh-TW": f"兩種常駐救援每次單抽皆消耗 1 個{anchor}。",
           "zh-CN": f"两种常驻救援每次单抽均消耗 1 个「{anchor}」。",
           "ja": f"常設救出はどちらも単発1回につき{anchor}を1個消費する。",
           "ko": f"두 상시 구출 모두 1회 구출에 {anchor} 1개가 든다."}[lang]
    extra = [BWIKI_SRC]
    al = aliases("t_pool", ["standard banner", "permanent banner", "Normal Rescue", "常駐救援", "常設救出", "상시 구출", "常驻卡池"])
    return page(lab("t_pool", lang), desc, cav, srcs("gacha_list, gacha_pool, gacha_type", lang, extra), al, body, lang)


L.update({
    "combatant": {"en": "combatants", "zh-TW": "戰鬥員", "zh-CN": "战斗员", "ja": "戦闘員", "ko": "전투원"},
    "partner": {"en": "partners", "zh-TW": "夥伴", "zh-CN": "伙伴", "ja": "パートナー", "ko": "파트너"},
    "pool": {"en": "Pool", "zh-TW": "卡池", "zh-CN": "卡池", "ja": "対象", "ko": "대상"},
    "size": {"en": "Size", "zh-TW": "人數", "zh-CN": "人数", "ja": "人数", "ko": "인원"},
    "rescue": {"en": "Rescue", "zh-TW": "救援", "zh-CN": "救援", "ja": "救出", "ko": "구출"},
})


# ---------------------------------------------------------------- promotion rewards, partner dismantling

CLR = T.rows("char_level_reward@char_level_reward.db")
SDIS = T.rows("supporter_disassemble@supporter_disassemble.db")


def promo_page(lang):
    en = T.text("en")
    assert "{0}" in en["ui_char_level_reward_desc"] and "{1}" in en["ui_char_level_reward_desc"]
    rows = [[r["ascend"], r["level"], rewards(slots(r, "item_{}_link_item_id", "item_{}_count", 2), lang)]
            for r in sorted(CLR.values(), key=lambda r: int(r["ascend"]))]
    body = table([lab("promo_stage", lang), lab("lvcap", lang), lab("reward", lang)], rows)
    body += ["", f"- [{GROWTH.TITLE[lang]}]({S.prefix(lang)}/systems/growth/)", ""]
    units = sum(int(r["item_1_count"]) for r in CLR.values() if r["item_1_link_item_id"] == "2000001")
    anchors = sum(int(r["item_2_count"]) for r in CLR.values() if r["item_2_link_item_id"] == "2000016")
    u, a = item("2000001", lang), item("2000016", lang)
    desc = {"en": f"Combatant promotion stages 1 to {len(rows)} carry rewards totalling {n(units)} {u} and {anchors} {a}.",
            "zh-TW": f"戰鬥員升階第 1 至 {len(rows)} 階段附帶獎勵，合計 {n(units)} {u}與 {anchors} 個{a}。",
            "zh-CN": f"战斗员升阶第 1 至 {len(rows)} 阶段附带奖励，合计「{u}」{n(units)} 与「{a}」{anchors} 个。",
            "ja": f"戦闘員の昇格 1～{len(rows)} 段階の報酬は合計 {n(units)} {u}と{a} {anchors} 個。",
            "ko": f"전투원 진급 1~{len(rows)}단계 보상은 합계 {u} {n(units)}, {a} {anchors}개다."}[lang]
    cav = {"en": "The level cap is the combatant's maximum level once that promotion stage is reached.",
           "zh-TW": "等級上限是達到該升階階段後戰鬥員的最高等級。",
           "zh-CN": "等级上限是达到该升阶阶段后战斗员的最高等级。",
           "ja": "レベル上限は、その昇格段階に達した戦闘員の最大レベル。",
           "ko": "레벨 상한은 해당 진급 단계에 도달한 전투원의 최대 레벨이다."}[lang]
    return page(lab("t_promo", lang), desc, cav, srcs("char_level_reward", lang), aliases("t_promo", ["promotion rewards", "level reward"]), body, lang)


def dis_page(lang):
    rows = []
    for k in sorted(SDIS, key=int):
        r = SDIS[k]
        by = {g: [(r[f"{g}_disassemble_{i}_link_item_id"], r[f"{g}_disassemble_{i}_item_count"]) for i in (1, 2, 3)] for g in ("r", "sr", "ssr")}
        assert by["r"] == by["sr"] == by["ssr"], f"dismantling differs by rarity at {k}"
        rows.append([k, rewards(by["r"], lang)])
    assert [int(x[0]) for x in rows] == list(range(1, 61))
    body = table([lab("plevel", lang), lab("returns", lang)], rows) + [""]
    desc = {"en": "Dismantling a partner returns Support Data that grows with its level, the same for ★3, ★4 and ★5.",
            "zh-TW": "分解夥伴會返還支援資料，數量隨等級增加，★3、★4、★5 相同。",
            "zh-CN": "分解伙伴会返还支援数据，数量随等级增加，★3、★4、★5 相同。",
            "ja": "パートナーを分解するとレベルに応じたサポートデータが戻る。★3・★4・★5 で同じ。",
            "ko": "파트너를 분해하면 레벨에 따라 서포트 데이터가 돌아오며, ★3·★4·★5가 같다."}[lang]
    cav = {
        "en": "Level 1 and level 2 partners both return two Basic Support Data.",
        "zh-TW": "1 級與 2 級夥伴分解後都返還 2 個初階支援資料。",
        "zh-CN": "1 级与 2 级伙伴分解后都返还 2 个 Basic Support Data。",
        "ja": "レベル 1 と 2 のパートナーはどちらも分解でサポートデータ(下級)が 2 個戻る。",
        "ko": "1레벨과 2레벨 파트너는 분해 시 모두 하급 지원 데이터 2개를 돌려준다."
}[lang]
    al = aliases("t_dismantle", [gw("unlock@name@unlock_supporter_disassemble", l2) for l2 in ("en", "zh-TW", "ja", "ko")] + ["dismantle partner"])
    return page(lab("t_dismantle", lang), desc, cav, srcs("supporter_disassemble", lang), al, body, lang)


L.update({
    "promo_stage": {"en": "Promotion stage", "zh-TW": "升階階段", "zh-CN": "升阶阶段", "ja": "昇格段階", "ko": "진급 단계"},
    "lvcap": {"en": "Level cap", "zh-TW": "等級上限", "zh-CN": "等级上限", "ja": "レベル上限", "ko": "레벨 상한"},
    "plevel": {"en": "Partner level", "zh-TW": "夥伴等級", "zh-CN": "伙伴等级", "ja": "パートナーレベル", "ko": "파트너 레벨"},
    "returns": {"en": "Items returned", "zh-TW": "返還道具", "zh-CN": "返还道具", "ja": "戻るアイテム", "ko": "반환 아이템"},
})


# ---------------------------------------------------------------- hub

SUB = ["captain-level", "captain-tasks", "captain-achievements", "captain-simulation", "captain-unlocks",
       "captain-protos-synchronization", "captain-aether", "captain-standard-pool", "captain-promotion-rewards", "captain-partner-dismantling"]
TITLE = {"captain-level": "t_level", "captain-tasks": "t_tasks", "captain-achievements": "t_ach", "captain-simulation": "t_sim",
         "captain-unlocks": "t_unlock", "captain-protos-synchronization": "t_sync", "captain-aether": "t_aether",
         "captain-standard-pool": "t_pool", "captain-promotion-rewards": "t_promo", "captain-partner-dismantling": "t_dismantle"}


def hub_page(lang):
    p = P(lang)
    _, dt = task_rows(DA, lang)
    _, wt = task_rows(WA, lang)
    sync = sync_rows()
    r2 = next(r for r in RC.values() if r["recharge_link_item_id"] == AETHER and len(set(costs(r))) > 1)
    stages = sum(len(sim_rows(did)) for did in SD)
    facts = {
        "captain-level": {"en": f"levels 1–{MAX_LV}, {n(TOTAL_EXP)} EXP", "zh-TW": f"1–{MAX_LV} 級，共 {n(TOTAL_EXP)} 經驗值", "zh-CN": f"1–{MAX_LV} 级，共 {n(TOTAL_EXP)} 经验值",
                          "ja": f"レベル 1–{MAX_LV}、経験値計 {n(TOTAL_EXP)}", "ko": f"레벨 1–{MAX_LV}, 경험치 {n(TOTAL_EXP)}"},
        "captain-tasks": {"en": f"{dt} daily and {wt} weekly points", "zh-TW": f"每日 {dt}、每週 {wt} 點", "zh-CN": f"每日 {dt}、每周 {wt} 点",
                          "ja": f"デイリー {dt}・ウィークリー {wt} ポイント", "ko": f"일일 {dt}, 주간 {wt} 포인트"},
        "captain-achievements": {"en": f"{len(ach_list())} achievements", "zh-TW": f"{len(ach_list())} 項", "zh-CN": f"{len(ach_list())} 项", "ja": f"{len(ach_list())} 件", "ko": f"{len(ach_list())}개"},
        "captain-simulation": {"en": f"6 categories, {stages} stages", "zh-TW": f"6 類共 {stages} 關", "zh-CN": f"6 类共 {stages} 关",
                               "ja": f"6種類、全{stages}ステージ", "ko": f"6종, 스테이지 {stages}개"},
        "captain-unlocks": {"en": "modes by Captain level and story", "zh-TW": "依艦長等級與故事", "zh-CN": "依舰长等级与故事", "ja": "艦長レベルとストーリー別", "ko": "함장 레벨·스토리별"},
        "captain-protos-synchronization": {"en": f"{len(sync)} stages, Captain Lv. {sync[0][1]}–{sync[-1][1]}", "zh-TW": f"{len(sync)} 階段，艦長 {sync[0][1]}–{sync[-1][1]} 級",
                                           "zh-CN": f"{len(sync)} 阶段，舰长 {sync[0][1]}–{sync[-1][1]} 级", "ja": f"{len(sync)} 段階、艦長レベル {sync[0][1]}–{sync[-1][1]}",
                                           "ko": f"{len(sync)}단계, 함장 레벨 {sync[0][1]}–{sync[-1][1]}"},
        "captain-aether": {"en": f"{r2['limit_count']} Crystal refills a day", "zh-TW": f"每日水晶補充 {r2['limit_count']} 次", "zh-CN": f"每日 Crystals 补充 {r2['limit_count']} 次",
                           "ja": f"クリスタル回復 1 日 {r2['limit_count']} 回", "ko": f"크리스탈 충전 하루 {r2['limit_count']}회"},
        "captain-standard-pool": {"en": "23 ★5 combatants, 23 ★5 partners", "zh-TW": "★5 戰鬥員 23、★5 夥伴 23", "zh-CN": "★5 战斗员 23、★5 伙伴 23",
                                  "ja": "★5 戦闘員 23・パートナー 23", "ko": "★5 전투원 23, 파트너 23"},
        "captain-promotion-rewards": {"en": f"{len(CLR)} stages", "zh-TW": f"{len(CLR)} 個階段", "zh-CN": f"{len(CLR)} 个阶段", "ja": f"{len(CLR)} 段階", "ko": f"{len(CLR)}단계"},
        "captain-partner-dismantling": {"en": "levels 1–60", "zh-TW": "等級 1–60", "zh-CN": "等级 1–60", "ja": "レベル 1–60", "ko": "레벨 1–60"},
    }
    ssr_c = pool(GL["gacha_general"]["ssr_pool_link_gacha_pool_group"])
    ssr_s = pool(GL["gacha_general_supporter"]["ssr_pool_link_gacha_pool_group"])
    assert (len(ssr_c), len(ssr_s)) == (23, 23), "standard pool size changed: update the hub fact"
    body = table([lab("page", lang), lab("fact", lang)], [[f"[{lab(TITLE[k], lang)}]({p}/systems/{k}/)", facts[k][lang]] for k in SUB]) + [""]
    desc = {"en": f"The Captain is the player in Chaos Zero Nightmare; Captain level runs 1 to {MAX_LV} and unlocks modes.",
            "zh-TW": f"《卡厄思夢境》的玩家身分是艦長，艦長等級 1 至 {MAX_LV}，用來解鎖各模式。",
            "zh-CN": f"《卡厄思梦境》的玩家身份是舰长，舰长等级 1 至 {MAX_LV}，用来解锁各模式。",
            "ja": f"『カオスゼロナイトメア』のプレイヤーは艦長。艦長レベルは 1～{MAX_LV} で、各モードを解禁する。",
            "ko": f"《카오스 제로 나이트메어》의 플레이어는 함장이며, 함장 레벨 1~{MAX_LV}로 모드를 해금한다."}[lang]
    worlds = sorted(int(k) for k in T.rows("world_level@world_level.db"))
    assert worlds == list(range(1, 6))
    cav = {"en": "World level is separate from Captain level. Simulation difficulty requirements use World Lv. 1 to 5.",
           "zh-TW": "世界等級與艦長等級分開，模擬難度要求的世界等級為 1 至 5。",
           "zh-CN": "世界等级与舰长等级分开，模拟难度要求的世界等级为 1 至 5。",
           "ja": "ワールドレベルは艦長レベルと別で、シミュレーションの難易度条件に使われるのは1～5。",
           "ko": "월드 레벨은 함장 레벨과 별개이며, 시뮬레이션 난이도 조건에는 월드 레벨 1~5가 쓰인다."}[lang]
    al = aliases("t_hub", ["Captain", "account", "player level", "艦長", "함장", "舰长"])
    return page(lab("t_hub", lang), desc, cav,
                  srcs("account_level, daily_achievement, weekly_achievement, achievement, simulation_content_list, world_level, synchro, currency_item_recharge, gacha_list, gacha_pool, char_level_reward, supporter_disassemble", lang),
                  al, body, lang)


PAGES = {"captain": hub_page, "captain-level": level_page, "captain-tasks": tasks_page, "captain-achievements": ach_page,
         "captain-simulation": sim_page, "captain-unlocks": unlock_page, "captain-protos-synchronization": sync_page,
         "captain-aether": aether_page, "captain-standard-pool": pool_page, "captain-promotion-rewards": promo_page,
         "captain-partner-dismantling": dis_page}
assert set(SUB) | {"captain"} == set(PAGES)

INDEX_TITLE = L["t_hub"]
INDEX_FACT = {"en": "60 levels, 300 achievements", "zh-TW": "60 級、300 項成就", "zh-CN": "60 级、300 项成就", "ja": "60レベル、実績300件", "ko": "60레벨, 업적 300개"}
INDEX_TABLES = "account_level, achievement"
