"""Write the permanent story chapters, their index and the sidebar order."""
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_pages as B
import build_systems as S
import build_updates as U
import enemy_names as EN
import tables as T
from pagetext import cell, slug


def labels(en, tw, cn, ja, ko):
    return {"en": en, "zh-TW": tw, "zh-CN": cn, "ja": ja, "ko": ko}


INDEX = U.L["story"]
MAIN = labels("Main Story", "主線劇情", "主线剧情", "メインストーリー", "메인 스토리")
CHAPTER = labels("Chapter {n}", "第 {n} 章", "第 {n} 章", "第{n}章", "{n}장")
INDEX_DESC = labels(
    "Chaos Zero Nightmare has 5 chapters in Act 1 and {n} Galactic Disaster chapters across {seasons} seasons.",
    "《卡厄思夢境》第一幕有 5 章，銀河系災害前 {seasons} 季共 {n} 章。",
    "《卡厄思梦境》第一幕有 5 章，银河系灾害前 {seasons} 季共 {n} 章。",
    "『カオスゼロナイトメア』の第1幕は全5章で、銀河系災害のシーズン1～{seasons}は計{n}章ある。",
    "《카오스 제로 나이트메어》 1막은 5개 장으로, 은하계 재해 시즌 1~{seasons}는 총 {n}개 장으로 구성된다.")
MAIN_DESC = labels(
    "{name} is Chapter {n} of Act 1, revised on {date}.",
    "「{name}」是主線劇情第一幕第 {n} 章，第一幕於 {date} 改版。",
    "“{name}”是主线剧情第一幕第 {n} 章，第一幕于 {date} 改版。",
    "「{name}」は{date}に改編されたメインストーリー第1幕の第{n}章。",
    "「{name}」{topic} {date}에 개편된 메인 스토리 1막의 {n}장이다.")
SEASON_DESC = labels(
    "{name} opened on {date} as Chapter {n} of Galactic Disaster Season {season}.",
    "「{name}」是銀河系災害第 {season} 季第 {n} 章，於 {date} 開放。",
    "“{name}”是银河系灾害第 {season} 季第 {n} 章，于 {date} 开放。",
    "「{name}」は銀河系災害シーズン{season}の第{n}章で、{date}に開放された。",
    "「{name}」{topic} 은하계 재해 시즌 {season}의 {n}장으로 {date}에 열렸다.")
SPEAKER_NOTE = labels(
    "A dash means no exact Korean name match in story dialogue, including replays. Encounter and Chaos dialogue is excluded.",
    "發言者按劇情與重播中的韓文署名比對，破折號表示沒有完全相符的戰鬥員姓名。不含遭遇戰和卡厄思中的對白。",
    "发言者按剧情与回放中的韩文署名比对，破折号表示没有完全相符的战斗员姓名。不含遭遇战和卡厄思中的对白。",
    "再生時も含めて韓国語の話者名と戦闘員名を照合し、一致しない場合はダッシュで示す。遭遇戦とカオスの会話は対象外。",
    "다시 보기를 포함해 한국어 화자 이름과 전투원 이름이 정확히 일치하지 않으면 대시로 표시한다. 조우와 카오스 대사는 제외한다.")
MISSIONS = labels("Chaos missions", "卡厄思任務", "卡厄思任务", "カオス任務", "카오스 임무")
CLEAR = labels("Required episode", "須通關的劇情", "须通关的剧情", "クリアが必要な話", "클리어가 필요한 에피소드")
PROMOTION = labels("Required promotion mission", "須完成的升階任務", "须完成的升阶任务", "必要な昇級任務", "필요한 승급 임무")
EPISODES = labels("Main episodes", "主線劇情", "主线剧情", "メインエピソード", "메인 에피소드")
SIDE = labels("Side episodes", "支線劇情", "支线剧情", "サブエピソード", "서브 에피소드")
EP = labels("Episode", "集數", "集数", "話数", "회차")
SPEAKERS = labels("Speaking combatants", "發言的戰鬥員", "发言的战斗员", "セリフのある戦闘員", "대사가 있는 전투원")
CHAOS = labels("Chaos", "卡厄思", "卡厄思", "カオス", "카오스")
LEVEL = labels("Recommended level", "建議等級", "推荐等级", "推奨レベル", "권장 레벨")
# Only the revised Act 1 and the chapters dated by a season's update notice.
REVISION = next(u for u in U.UPDATES if u["notice"]["url"].endswith("/13895976"))


def name(row, lang):
    return T.text(B.LANGS[lang][1] or "en")[row["name"]]


def code(row, lang="en"):
    key = row["code_title"]
    if key.startswith("#"):
        return key
    if key == "story_map_node@code_title@EP":
        key = key.lower()
    return T.text(B.LANGS[lang][1] or "en")[key]


def episode_order(row):
    # The map's sort_order puts S5 Ch1 #10 before #01. Use printed numbers within each group.
    label = code(row)
    if label.startswith("#"):
        return tuple(map(int, label[1:].split("-")))
    return (0,) if label == "Prologue" else (int(row["num"]), 0, int(row["sort_order"]))


def chapters():
    revised = T.rows("story_map(story)@story_map_chapter.db")
    old = T.rows("story_map@story_map_chapter.db")
    dated = {cid: u for u in U.UPDATES for cid in u.get("chapters", [])}
    out = [(revised[f"nw_story_chapter_01_{i:02}"], REVISION) for i in range(1, 6)]
    for cid, update in dated.items():
        season = next(s for s in U.SEASONS if s["id"] == update["season"])
        c, = [r for r in old.values() if r["name"] == "story_map_chapter@name@" + cid]
        if c["id"] != f"{season['season']}_{int(c['number']):02}":
            raise ValueError(f"Chapter/season mismatch: {cid}")
        out.append((c, update))
    return out


def episodes(c):
    variant = "(story)" if c["type"] == "main_story" else ""
    rows = T.rows(f"story_map{variant}@story_map_node.db")
    group = [r for r in rows.values() if r["id"].rsplit("_", 1)[0] == c["link_story_map_node_key"]
             and r["no_use"] != "YES" and "SIMULATION" not in r["node_type"]]
    if not group or any(r["main_episode"] not in ("YES", "NO") for r in group):
        raise ValueError(c["id"])
    # Build 166 has placeholders but no episode names or scenes for S5 Ch3.
    if c["id"] == "disaster_s05_03" and not any(T.text("en").get(r["name"]) for r in group):
        return []
    return sorted(group, key=episode_order)


def speakers(chs):
    # Some sub-stories in the revised Act 1 still use the original sub_part1 keys.
    scenes = {**T.rows("story_main_part*@story.db"), **T.rows("story_sub_part*@story.db"),
              **T.rows("story_etc_*@story.db")}
    ids = {B.names_of(cid)["ko"]: cid for cid in B.RELEASED}
    for cid, rel in B.RELEASED.items():
        page = B.DOCS / "zh-cn" / "combatants" / (rel["slug"] + ".md")
        if U.cname(cid, "zh-CN") != B.page_title(page):
            raise ValueError(f"Check the BWIKI cache and combatant name for {cid}")
    if len(ids) != len(B.RELEASED) or not all(ids):
        raise ValueError("Ambiguous Korean combatant names")
    out = {}
    for variant in ("(story)", ""):
        groups = {}
        for r in T.rows(f"story_map_contents{variant}@story_map_contents.db").values():
            groups.setdefault(r["group"], [])
            if r["contents_type"] == "EPISODE_CONTENT_STORY":
                groups[r["group"]].append(r["contents_multiple_link"])
        for c, _ in chs:
            if (c["type"] == "main_story") != bool(variant):
                continue
            for r in episodes(c):
                keys = []
                for prefix in ("", "repeat_"):
                    if r[prefix + "node_type"] == "STORY_NODE_TYPE_STORY":
                        keys.extend(groups[r[prefix + "node_multiple_link"]])
                out[r["id"]] = list(dict.fromkeys(ids[line["talker"]] for key in keys
                    for line in json.loads(scenes[key]["info"])
                    if line["text_type"] in ("", "MONO") and line["text"].strip() and line["talker"] in ids))
    return out


def title(c, lang):
    prefix = CHAPTER[lang].format(n=c["number"])
    if c["type"] == "disaster":
        prefix = f"S{int(c['part']) - 1} " + prefix
    return f"{prefix} · {name(c, lang)}"


def path(c):
    return slug(name(c, "en"))


def table(headers, rows):
    def line(values):
        return "| " + " | ".join(values) + " |"
    return [line(headers), line(["---"] * len(headers)), *map(line, rows), ""]


def requirements(c, lookup, lang):
    variant = "(story)" if c["type"] == "main_story" else ""
    conditions = T.rows(f"story_map{variant}@unlock_condition_state.db")
    fields = []
    for key in c["open_link_unlock_condition_state_id"].strip("[]").split(","):
        if not key:
            continue
        if re.fullmatch("account_title_0[1-4]", key):
            tx = T.text(B.LANGS[lang][1] or "en")
            rank = tx[f"account_title_level_{key[-1]}0_txt"]
            if rank not in tx[f"unlock_condition_state@{key}"]:
                raise ValueError(key)
            fields.append((PROMOTION[lang], rank))
        else:
            cond = conditions[key]
            if cond["condition_type"] != "STORY_CLEAR":
                raise ValueError(key)
            chapter, ep = lookup[cond["condition_multiple_link"]]
            link = f"[{cell(title(chapter, lang))}]({U.prefix(lang)}/story/{path(chapter)}/)"
            fields.append((CLEAR[lang], f"{link} {cell(code(ep, lang))} {cell(name(ep, lang))}"))
    return fields


def sources(c, update, cast, rows):
    variant = "(story)" if c["type"] == "main_story" else ""
    tables = f"story_map{variant} (chapter, node, unlock_condition_state), text/en,zht,ja,ko"
    if rows:
        tables += f", story_map_contents{variant}, story_main_part, story_sub_part, story_etc, char_base, story_map_chaos_mission"
    notices = [update["notice"]]
    if "unlock_story_node_01_05_6" in c["open_link_unlock_condition_state_id"]:
        notices.append(REVISION["notice"])
        tables += ", story_map(story)"
    srcs = [S.src(tables), *notices]
    for cid in sorted(cast):
        if bw := B.BW["combatants"].get(cid):
            srcs.append({"title": "BWIKI · " + bw["name"], "url": B.bw_url(bw["page"])})
        elif cid in B.ZHCN and B.ZHCN[cid]["source"] not in {s["url"] for s in srcs}:
            srcs.append({"title": "卡厄思梦境 BWIKI：主战员图鉴", "url": B.ZHCN[cid]["source"]})
    return srcs + EN.sources([key for _, key, _ in missions_of(rows)])


def missions_of(rows):
    """[(episode, area name key, recommended level)] of the chapter's Chaos missions."""
    table = T.rows("story_map_chaos_mission@story_map_chaos_mission.db")
    found = [(r, table[r["node_multiple_link"]]) for r in rows
             if r["node_type"] in ("STORY_NODE_TYPE_CHAOS", "STORY_NODE_TYPE_CHAOS_STORY")]
    return [(r, EN.area_key(m["chaos_name"]), m["recommend_level"]) for r, m in found]


def chapter_page(c, update, lang, lookup, roles):
    prefix = U.prefix(lang)
    rows = episodes(c)
    desc = MAIN_DESC if c["type"] == "main_story" else SEASON_DESC
    answer = desc[lang].format(name=name(c, lang), n=c["number"], date=update["date"],
                               season=int(c["part"]) - 1, topic=B.ko_topic(name(c, lang)))
    body = []
    fields = requirements(c, lookup, lang)
    if c["type"] == "disaster":
        season = next(s for s in U.SEASONS if s["id"] == update["season"])
        fields.insert(0, (U.L["season"][lang], f"[{cell(U.season_name(season, lang))}]({prefix}/updates/{season['id']}/)"))
    if fields:
        body += table([B.L["item"][lang], B.L["value"][lang]], fields)
    cast = set()
    for flag, heading in (("YES", EPISODES), ("NO", SIDE)):
        entries = []
        for r in rows:
            if r["main_episode"] != flag:
                continue
            ids = roles.get(r["id"], [])
            cast.update(ids)
            links = [f"[{cell(U.cname(i, lang))}]({prefix}/combatants/{B.RELEASED[i]['slug']}/)" for i in ids]
            entries.append([cell(code(r, lang)), cell(name(r, lang)), U.L["list_sep"][lang].join(links) or "—"])
        if entries:
            body += ["## " + heading[lang], ""]
            body += table([EP[lang], B.L["name"][lang], SPEAKERS[lang]], entries)
    missions = [[cell(code(r, lang)), f"[{cell(EN.word(key, lang))}]({EN.path(key, lang)})", level]
                for r, key, level in missions_of(rows)]
    if missions:
        body += ["## " + MISSIONS[lang], ""]
        body += table([EP[lang], CHAOS[lang], LEVEL[lang]], missions)
    body += ["## " + B.L["names"][lang], ""]
    body += table([B.L["language"][lang], B.L["name"][lang]],
                  [(B.LANG_NAMES[key], cell(name(c, key))) for key in B.LANGS if key != "zh-CN"])
    aliases = [title(c, key) for key in B.LANGS] + [name(c, key) for key in B.LANGS]
    note = SPEAKER_NOTE if rows else U.L["caveat"]
    return S.page(title(c, lang), answer, note[lang], sources(c, update, cast, rows), aliases, body[:-1], lang)


def index_page(chs, lang):
    body = []
    for season in [None, *U.SEASONS]:
        heading = MAIN[lang] if not season else U.L["title"][lang].format(
            n=int(season["id"].split("-")[1]), name=U.season_name(season, lang))
        body += ["## " + heading, ""]
        entries = []
        for c, update in chs:
            group = update["season"] if c["type"] == "disaster" else None
            if group != (season["id"] if season else None):
                continue
            entry = [c["number"], f"[{cell(name(c, lang))}]({U.prefix(lang)}/story/{path(c)}/)"]
            if season:
                entry.append(update["date"])
            entries.append(entry)
        headers = [U.L["chapter"][lang], B.L["name"][lang]]
        body += table(headers + ([U.L["opened"][lang]] if season else []), entries)
    srcs = [S.src("story_map(story), story_map_chapter, text/en,zht,ja,ko"), REVISION["notice"]]
    srcs += [u["notice"] for c, u in chs if c["type"] == "disaster"]
    return S.page(INDEX[lang], INDEX_DESC[lang].format(n=len(chs) - 5, seasons=len(U.SEASONS)), U.L["idx_caveat"][lang],
                  srcs, INDEX.values(), body[:-1], lang)


def main():
    chs = chapters()
    paths = [path(c) for c, _ in chs]
    if not all(paths) or len(set(paths)) != len(chs):
        raise ValueError("Missing or duplicate story slug")
    lookup = {r["id"]: (c, r) for c, _ in chs for r in episodes(c)}
    # These two titles contain words that also signal a hedge in editorial prose.
    # Keep the exact names for the cache-free prose check, keyed by the client text id.
    names = {r["name"]: {lang: name(r, lang) for lang in B.LANGS if lang != "zh-CN"}
             for _, r in lookup.values() if r["name"] in {"story_map_node@name@nw_story_01_01_12", "story_map_node@name@story_01_06_1"}}
    (B.ROOT / "records/story-names.json").write_text(json.dumps(names, ensure_ascii=False, indent=1) + "\n")
    roles = speakers(chs)
    for lang, (folder, _) in B.LANGS.items():
        target = B.DOCS / folder / "story"
        target.mkdir(exist_ok=True)
        (target / "index.md").write_text(index_page(chs, lang))
        for c, update in chs:
            (target / (path(c) + ".md")).write_text(chapter_page(c, update, lang, lookup, roles))
    (B.ROOT / "src/story.json").write_text(json.dumps(paths, indent=1) + "\n")
    print(f"{len(chs)} chapters, {len(lookup)} named episodes, {sum(map(bool, roles.values()))} with combatant names")


if __name__ == "__main__":
    main()
