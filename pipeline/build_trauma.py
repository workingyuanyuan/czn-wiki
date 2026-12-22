"""Generate the permanent Trauma Code campaign maps from the pinned client."""
import json
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_pages as B
import build_systems as S
import build_updates as U
import tables as T
from pagetext import cell


def labels(en, tw, cn, ja, ko):
    return {"en": en, "zh-TW": tw, "zh-CN": cn, "ja": ja, "ko": ko}


def text(key, lang):
    return T.text(B.LANGS[lang][1] or "en")[key].replace("\u200b", "").strip()


MODE = {lang: text("ui_trauma_code_enter_btn", lang) for lang in B.LANGS}
ALIASES = [*MODE.values(), "創傷代碼", "创伤代码", "精神创伤代码"]
INDEX_DESC = labels(
    "Trauma Code in Chaos Zero Nightmare has {n} combatant stories, each with a hidden ending.",
    "《卡厄思夢境》的創傷單元碼有 {n} 名戰鬥員的個人劇情，每篇都有隱藏結局。",
    "《卡厄思梦境》的 Trauma Code 有 {n} 名战斗员的个人剧情，每篇都有隐藏结局。",
    "『カオスゼロナイトメア』のトラウマコードには戦闘員{n}人の物語があり、それぞれに隠しエンディングがある。",
    "《카오스 제로 나이트메어》 트라우마 코드에는 전투원 {n}명의 이야기가 있고 각각 히든 엔딩이 있다.")
DESC = labels(
    "{name}’s Trauma Code story, {chapter}, has {n} endings, including one hidden ending.",
    "「{chapter}」是{name}的創傷單元碼，共有 {n} 個結局，其中 1 個是隱藏結局。",
    "“{chapter}”是{name}的个人剧情，含 1 个隐藏结局在内共 {n} 个结局。",
    "「{chapter}」は{name}のトラウマコードで、隠しエンディング1つを含む全{n}種類の結末がある。",
    "「{chapter}」{topic} {name}의 트라우마 코드로 히든 엔딩 1개를 포함해 엔딩이 {n}개다.")
NOTE = labels(
    "After taking one branch, finish an ending on that branch to open the other choices.",
    "選定一條分支後，先達成該分支的任一結局，才能改選其他選項。",
    "选定一条分支后，先达成该分支的任一结局，才能改选其他选项。",
    "分岐を選んだ後は、その先のエンディングを1つクリアすると他の選択肢を選べる。",
    "분기를 선택한 뒤 해당 분기에 연결된 엔딩 하나를 완료하면 다른 선택지를 고를 수 있다.")
LUKE = labels(
    "The English hint for #03 reverses the token choice. Giving the token opens #03, as the Traditional Chinese hint and the choice result indicate.",
    "英文提示把第 3 話的標誌選項寫反了。繁中提示與選項效果一致，給予標誌才能進入第 3 話。",
    "英文提示把第 3 话的信物选项写反了。繁中提示与选项效果一致，交出信物才能进入第 3 话。",
    "第3話の英語のヒントは選択肢が逆になっている。繁体字のヒントと選択結果の通り、証を渡すと第3話に進む。",
    "3화의 영어 안내는 선택지를 반대로 설명한다. 번체 중국어 안내와 선택 결과에 따르면 징표를 건네야 3화로 진행한다.")
NARJA = labels(
    "The map hints for #05 and #06 are reversed. The unlock pop-ups match the results of the choices in #04.",
    "地圖上第 5、6 話的提示互相顛倒。解鎖時的彈窗與第 4 話的選項結果一致。",
    "地图上第 5、6 话的提示互相颠倒。解锁时的弹窗与第 4 话的选项结果一致。",
    "マップの第5話と第6話のヒントは逆になっている。解放時のポップアップは第4話の選択結果と一致する。",
    "지도에서 5화와 6화의 안내가 서로 바뀌어 있다. 해금 팝업은 4화의 선택 결과와 일치한다.")
CAST = labels("Combatant", "戰鬥員", "战斗员", "戦闘員", "전투원")
STORY = labels("Story", "劇情", "剧情", "ストーリー", "스토리")
EP = labels("Episode", "話數", "话数", "話数", "회차")
EPISODES = labels("Episodes", "劇情分支", "剧情分支", "エピソード", "에피소드")
END = labels("Endings", "結局", "结局", "エンディング", "엔딩")
HIDDEN = labels("Hidden ending", "隱藏結局", "隐藏结局", "隠しエンディング", "히든 엔딩")
ENTRY = labels("Entry requirement", "進入條件", "进入条件", "開始条件", "진입 조건")
START = labels("Start", "起點", "起点", "開始", "시작")
CLEAR = labels("Clear {x}", "通關 {x}", "通关 {x}", "{x}をクリア", "{x} 클리어")
AND = labels(" and ", "及", "和", "と", " 및 ")
QUOTE = labels("“{}”", "「{}」", "“{}”", "「{}」", "「{}」")
EXTRA = labels(
    "For {luke} and {narja}, the {date} update also required Captain Level 10 and one {item} per story.",
    "{date} 新增的{luke}與{narja}篇另需艦長等級達 10 級，每篇消耗 1 個{item}。",
    "{date} 新增的{luke}与{narja}篇另需舰长等级达到 10 级，每篇消耗 1 个{item}。",
    "{date}に追加された{luke}編と{narja}編は、艦長レベル10に加え、各編の解放に{item}が1個必要。",
    "{date}에 추가된 {luke} 및 {narja} 편은 함장 레벨 10이 필요하며 각 편을 해금할 때 {item} 1개를 소모한다.")
BATTLE = labels("Battle missions", "戰鬥任務", "战斗任务", "戦闘任務", "전투 임무")
REWARDS = labels("Stage rewards", "關卡獎勵", "关卡奖励", "ステージ報酬", "스테이지 보상")
PER_STORY = labels("Per episode or ending", "每話或每個結局", "每话或每个结局", "各話・各エンディング", "에피소드 또는 엔딩당")
PER_BATTLE = labels("Per battle, before objectives", "每場戰鬥，不含目標獎勵", "每场战斗，不含目标奖励", "各戦闘（目標報酬を除く）", "전투당 (목표 보상 제외)")
MISSION = labels("Mission", "任務", "任务", "任務", "임무")
ACCESS = labels("Unlock and synchronization", "解鎖與同步", "解锁与同步", "解放と同期化", "해금과 동기화")
COST = labels("Unlock item", "解鎖道具", "解锁道具", "解放アイテム", "해금 아이템")
BUY = labels("Purchase location", "購買地點", "购买地点", "購入場所", "구매처")
OPEN = labels("Main Story requirement", "主線條件", "主线条件", "メインストーリー条件", "메인 스토리 조건")
SHOP = labels("Shop in Ark City", "方舟都市的商店", "方舟都市的商店", "箱舟都市のショップ", "방주도시 상점")
NEED = labels("Synchronization requirement", "同步條件", "同步条件", "同期化条件", "동기화 조건")
CLAIM = labels("Claim all battle mission rewards", "領取所有戰鬥任務達成獎勵", "领取所有战斗任务达成奖励", "すべての戦闘任務の達成報酬を獲得", "모든 전투 임무 달성 보상 획득")
SYNC = labels("Reward for synchronizing at 100%", "進度 100% 時的同步獎勵", "进度 100% 时的同步奖励", "進捗度100%での同期化報酬", "진행도 100% 동기화 보상")
GOALS = labels(
    "Each battle has three objectives worth {n} Crystals each. Win with {name} on the team, win within {a} turns and win within {b} turns.",
    "每場戰鬥有三個目標，每項可得 {n} 水晶。分別是讓{name}上陣並獲勝、在 {a} 回合內獲勝、在 {b} 回合內獲勝。",
    "每场战斗有三个目标，每项可得 {n} 水晶。分别是让{name}上阵并获胜、在 {a} 回合内获胜、在 {b} 回合内获胜。",
    "各戦闘には3つの目標があり、達成するごとにクリスタルを{n}個獲得できる。{name}を編成して勝利、{a}ターン以内に勝利、{b}ターン以内に勝利の3つ。",
    "각 전투의 목표는 {name} 편성 후 승리, {a}턴 이내 승리, {b}턴 이내 승리로 총 3개다. 목표마다 크리스탈 {n}개를 받는다.")


# BWIKI's Item/data revision, matched by item ID and icon.
CN_ITEMS = json.loads((B.ROOT / "records/trauma-zh-cn.json").read_text())


def item(key, lang):
    if lang == "zh-CN" and key in CN_ITEMS["items"]:
        return CN_ITEMS["items"][key]
    return text("item@name@" + key, lang)


def code(r):
    return r["code_title"].split("@")[-1]


CHAPTERS = T.rows("story_map(trauma)@story_map_chapter.db")
NODES = T.rows("story_map(trauma)@story_map_node.db")
GATES = T.rows("unlock_condition_state@unlock_condition_state.db")
MISSIONS = T.rows("story_map_condition@story_map_condition.db")
OPTIONS = T.rows("encounter(trauma)@encounter_option.db")
EFFECTS = T.rows("encounter(trauma)@encounter_option_eff.db")
PREV = defaultdict(set)
for line in T.rows("story_map(trauma)@story_map_ui_line.db").values():
    PREV[line["to_link_story_map_node_id"]].add(line["from_link_story_map_node_id"])
NOTICES = {u["notice"]["url"].split("/")[-1]: u["notice"] for u in U.UPDATES}
JANUARY = next(u for u in U.UPDATES if u["notice"] == NOTICES["11778007"])
SOURCE = S.src("trauma_code, story_map(trauma), unlock_condition_state, encounter(trauma), story_map_condition, story_map_reward, char_base, text/en,zht,ja,ko")


def campaigns():
    # Only permanent chapter links, never the event simulations or temporary rows.
    for row in sorted(T.rows("trauma_code@trauma_code.db").values(), key=lambda r: int(r["sort"])):
        cid = row["link_char_base_id"]
        if cid not in B.RELEASED:
            continue
        chapter = CHAPTERS[row["link_story_map_chapter_id"]]
        if chapter["type"] != "trauma_code" or chapter["id"] != row["id"] + "_chp":
            raise ValueError(chapter["id"])
        nodes = [r for r in NODES.values() if r["id"].rsplit("_", 1)[0] == chapter["link_story_map_node_key"]
                 and r["no_use"] != "YES"]
        groups = {k: sorted((r for r in nodes if code(r).startswith(k)), key=code) for k in "#EHB"}
        if sum(map(len, groups.values())) != len(nodes) or len(groups["H"]) != 1:
            raise ValueError(chapter["id"])
        if row["synchro_link_item_id"] != "2000010" or row["item_count"] != "2":
            raise ValueError("Review synchronization rewards")
        yield cid, chapter, groups


def choice(gate, lang):
    option, = [r for r in OPTIONS.values()
               if r["success_link_encounter_option_eff_id"] == gate["condition_detail_multiple_link"]]
    label = QUOTE[lang].format(text(option["simple_flavor_text"], lang))
    # Luke's later choices depend on his strategy earlier in the same episode.
    triggers = option["select_link_encounter_trigger_id"]
    if "ironrain_badge" in triggers:
        trigger = triggers.strip("[]")
        strategies = set()
        for r in OPTIONS.values():
            effect = EFFECTS[r["success_link_encounter_option_eff_id"]]
            if trigger in effect["activate_link_encounter_trigger_id"].strip("[]").split(","):
                strategies.add(text(r["simple_flavor_text"], lang))
        strategy, = strategies
        label = QUOTE[lang].format(strategy) + " → " + label
    return cell(label)


def entry(node, lang):
    keys = node["enter_cond_link_unlock_condition_state_id"]
    previous = PREV[node["id"]]
    if keys == "none" and not previous:
        return START[lang]
    gates = [GATES[k] for k in keys.split("&&")]
    if len(gates) == 1 and gates[0]["condition_type"] == "TRAUMA_ENCOUNTER_OPTION_EFF_CHECK":
        origin, = previous
        return cell(code(NODES[origin])) + " → " + choice(gates[0], lang)
    if any(g["condition_type"] != "TRAUMA_STORY_CLEAR" for g in gates):
        raise ValueError(keys)
    required = [g["condition_multiple_link"] for g in gates]
    if set(required) != previous:
        raise ValueError(f"Map and clear condition disagree for {node['id']}")
    names = []
    for key in required:
        r = NODES[key]
        label = code(r) if code(r)[0] in "#B" else QUOTE[lang].format(text(r["name"], lang))
        names.append(cell(label))
    if len(names) > 1:
        names = [U.L["list_sep"][lang].join(names[:-1]), names[-1]]
    return CLEAR[lang].format(x=AND[lang].join(names))


def goals(cid, battles, lang):
    # Each chapter uses the same three objectives in every permanent battle.
    values = set()
    for node in battles:
        turns = []
        counts = set()
        for i in range(1, 4):
            key = f"mission_{i}_"
            obj = MISSIONS[node[key + "link_story_map_condition_id"]]
            if node[key + "link_item_id"] != "2000004":
                raise ValueError(node["id"])
            counts.add(node[key + "item_count"])
            if obj["condition_type"] == "CLEAR_TRAUMA_WITH_CHAR__NODE_CHAR":
                if cid not in obj["opt_2_multiple_link"].strip("[]").split(",") or obj["opt_1_multiple_link"] != f"[{node['id']}]":
                    raise ValueError(obj["id"])
            elif obj["condition_type"] == "CLEAR_STORY_SAVEDATA_BATTLE__TURN_ID" and obj["opt_2_multiple_link"] == f"[{node['id']}]":
                turns.append(int(obj["opt_1"].strip("[]")))
            else:
                raise ValueError(obj["id"])
        count, = counts
        a, b = sorted(turns)
        values.add((count, a, b))
    (n, a, b), = values
    return GOALS[lang].format(n=n, a=a, b=b, name=U.cname(cid, lang))


def stage_rewards(nodes):
    rewards = T.rows("story_map_reward@story_map_reward.db")
    amounts = set()
    for node in nodes:
        row = rewards[node["link_story_map_reward_id"]]
        amounts.add(tuple((item, row[key.replace("link_item_id", "count")])
                          for key, item in row.items() if key.endswith("link_item_id") and item != "-1"))
    # Only combine stages with identical rewards, including hidden endings.
    common, = amounts
    return dict(common)


def table(labels, rows):
    def line(values):
        return "| " + " | ".join(values) + " |"
    return [line(labels), line(["---"] * len(labels)), *map(line, rows), ""]


def sources(ids):
    out = [SOURCE, NOTICES["13168282"]]
    for cid in ids:
        if bw := B.BW["combatants"].get(cid):
            out.append({"title": "BWIKI · " + bw["name"] + " (CC BY-NC-SA 3.0)", "url": B.bw_url(bw["page"])})
        elif cid in B.ZHCN:
            out.append({"title": "卡厄思梦境 BWIKI：主战员图鉴", "url": B.ZHCN[cid]["source"]})
    return out + [CN_ITEMS["source"]]


def title(cid, lang):
    return MODE[lang] + " · " + U.cname(cid, lang)


def detail(cid, chapter, groups, lang):
    name = U.cname(cid, lang)
    chapter_name = text(chapter["name"], lang)
    desc = DESC[lang].format(name=name, chapter=chapter_name, n=len(groups["E"]) + 1, topic=B.ko_topic(chapter_name))
    prefix = U.prefix(lang)
    body = [f"## {EPISODES[lang]}", ""]
    body += table([EP[lang], B.L["name"][lang], ENTRY[lang]],
                  [(cell(code(r)), cell(text(r["name"], lang)), entry(r, lang)) for r in groups["#"]])
    body += ["## " + END[lang], ""]
    body += table([B.L["name"][lang], ENTRY[lang]],
                  [(cell(text(r["name"], lang)), entry(r, lang)) for r in groups["E"]])
    hidden, = groups["H"]
    body += ["## " + HIDDEN[lang], ""]
    body += table([B.L["name"][lang], ENTRY[lang]], [(cell(text(hidden["name"], lang)), entry(hidden, lang))])
    body += ["## " + BATTLE[lang], "", goals(cid, groups["B"], lang), ""]
    body += table([MISSION[lang], ENTRY[lang]], [(code(r), entry(r, lang)) for r in groups["B"]])
    story = stage_rewards(groups["#"] + groups["E"] + groups["H"])
    battle = stage_rewards(groups["B"])
    body += ["## " + REWARDS[lang], ""]
    body += table([B.L["item"][lang], PER_STORY[lang], PER_BATTLE[lang]],
                  [(cell(item(key, lang)), story.get(key, "—"), battle.get(key, "—"))
                   for key in story | battle])
    body += [f"- [{name}]({prefix}/combatants/{B.RELEASED[cid]['slug']}/)",
             f"- [{MODE[lang]}]({prefix}/trauma-code/)"]
    aliases = [title(cid, l) for l in B.LANGS] + [text(chapter["name"], l) for l in B.LANGS]
    note = {"1004": LUKE, "1052": NARJA}.get(cid, NOTE)
    if len(desc) > {"en": 110, "ko": 90}.get(lang, 70):
        raise ValueError(desc)
    return S.page(title(cid, lang), desc, note[lang], sources([cid]), aliases, body, lang)


def index(data, lang):
    rows = []
    for cid, chapter, groups in data:
        path = f"{U.prefix(lang)}/trauma-code/{B.RELEASED[cid]['slug']}/"
        rows.append([U.cname(cid, lang), f"[{cell(text(chapter['name'], lang))}]({path})",
                     str(len(groups["E"]) + 1), str(len(groups["B"]))])
    body = table([CAST[lang], STORY[lang], END[lang], BATTLE[lang]], rows)
    unlock = T.rows("unlock@unlock.db")["unlock_town_trauma_code"]
    gate, = unlock["link_unlock_condition_state_id"].strip("[]").split(",")
    clear = T.rows("story_map@unlock_condition_state.db")[gate]
    node = T.rows("story_map(story)@story_map_node.db")[clear["condition_multiple_link"]]
    if clear["condition_type"] != "STORY_CLEAR" or "100%" not in text("ui_trauma_code_synchro", lang):
        raise ValueError("Check the mode unlock and synchronization conditions")
    ch = labels("Chapter {n}", "第 {n} 章", "第 {n} 章", "第{n}章", "{n}장")[lang].format(n=node["ui_chapter"])
    body += [f"## {ACCESS[lang]}", ""]
    body += table([B.L["item"][lang], B.L["value"][lang]], [
        [OPEN[lang], CLEAR[lang].format(x=ch + " · " + text(node["name"], lang))],
        [COST[lang], item("2000022", lang)],
        [BUY[lang], f"[{SHOP[lang]}]({NOTICES['14593128']['url']})"],
        [NEED[lang], CLAIM[lang]],
        [SYNC[lang], item("2000010", lang) + " × 2"]])
    body += [EXTRA[lang].format(luke=U.cname("1004", lang), narja=U.cname("1052", lang),
                                date=JANUARY["date"], item=item("2000022", lang)), ""]
    srcs = sources([cid for cid, _, _ in data]) + [JANUARY["notice"]]
    srcs += [S.src("unlock, story_map, story_map(story), text/en,zht,ja,ko"), NOTICES["14593128"]]
    return S.page(MODE[lang], INDEX_DESC[lang].format(n=len(data)), NOTE[lang], srcs, ALIASES, body[:-1], lang)


def main():
    data = list(campaigns())
    if not data:
        raise ValueError("No released Trauma Code chapters")
    for lang, (folder, _) in B.LANGS.items():
        directory = B.DOCS / folder / "trauma-code"
        directory.mkdir(exist_ok=True)
        (directory / "index.md").write_text(index(data, lang))
        for cid, chapter, groups in data:
            slug = B.RELEASED[cid]["slug"]
            if B.page_title(directory.parent / "combatants" / (slug + ".md")) != U.cname(cid, lang):
                raise ValueError(f"Check the BWIKI cache and combatant name for {slug}")
            (directory / (slug + ".md")).write_text(detail(cid, chapter, groups, lang))
    order = [B.RELEASED[cid]["slug"] for cid, _, _ in data]
    (B.ROOT / "src/trauma-code.json").write_text(json.dumps(order, indent=1) + "\n")
    print(len(order), "Trauma Code chapters in", len(B.LANGS), "languages")


if __name__ == "__main__":
    main()
