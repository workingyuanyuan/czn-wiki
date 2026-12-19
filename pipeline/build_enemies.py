"""Write the Chaos Exploration Archive and enemy pages for the pinned client build."""

import json
import re
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_pages as B
import build_systems as S
import tables as T
from pagetext import cell

RECORDS = T.ROOT / "records"
REC = json.loads((RECORDS / "enemies.json").read_text())
AREAS = REC["areas"]
CN = json.loads((RECORDS / "enemy-names-zh-cn.json").read_text())
UPDATES = json.loads((RECORDS / "updates.json").read_text())["updates"]
NOTICES = {u["notice"]["url"].split("/")[-1]: u["notice"] for u in UPDATES}
GRADES = ("GRADE_BOSS", "GRADE_ELITE", "GRADE_NORMAL")
TABLES = "chaos, chaos_collection, chaos_collection_monster, chaos_collection_boss, monster"
PATTERNS = "monster_pattern_set, monster_pattern, monster_pattern_card, monster_card"
LANGS = B.LANGS


def labels(en, tw, cn, ja, ko):
    return dict(zip(LANGS, (en, tw, cn, ja, ko), strict=True))


INDEX = labels("Enemies", "敵人", "敌人", "敵", "적")
SUMMARY = labels(
    "The Chaos Zero Nightmare Exploration Archive has {n} enemy names across {a} Chaos areas.",
    "《卡厄思夢境》{a} 個卡厄思的探索度紀錄共有 {n} 個不同的敵人名稱。",
    "《卡厄思梦境》{a} 个卡厄思的探索度记录共有 {n} 个不同的敌人名称。",
    "『カオスゼロナイトメア』のカオス{a}か所の探査度には、異なる敵の名前が{n}件ある。",
    "《카오스 제로 나이트메어》의 카오스 {a}곳의 탐사도에 기록된 적의 이름은 총 {n}종이다.")
AREA_DESC = labels(
    "{name} has {n} distinct enemy names in its Exploration Archive, including {b} bosses.",
    "「{name}」的探索度紀錄有 {n} 個不同的敵人名稱，其中 {b} 個是 BOSS。",
    "「{name}」的探索度记录有 {n} 个不同的敌人名称，其中 {b} 个是 BOSS。",
    "「{name}」の探査度には、ボス{b}体を含めて{n}種類の敵の名前がある。",
    "‘{name}’ 탐사도에 기록된 적의 이름은 보스 {b}종을 포함해 총 {n}종이다.")
ARCHIVE_NOTE = labels(
    "The same enemy can appear in several Chaos areas and counts once in each area.",
    "同一名敵人可出現在多個卡厄思，每個區域各計一次。",
    "同一名敌人可出现在多个卡厄思，每个区域各计一次。",
    "同じ敵が複数のカオスに登場する場合、それぞれのカオスで1回ずつ数える。",
    "같은 적이 여러 카오스에 등장하면 각 카오스에서 한 번씩 집계한다.")
GRADE = {
    "GRADE_BOSS": labels("a boss", " BOSS", " BOSS", "ボス", "보스"),
    "GRADE_ELITE": labels("an Elite monster", "精英怪物", "精英怪物", "精鋭モンスター", "엘리트 몬스터"),
    "GRADE_NORMAL": labels("a Normal monster", "一般怪物", "普通怪物", "一般モンスター", "일반 몬스터"),
}
HEAD = {
    "GRADE_BOSS": labels("Bosses", "BOSS", "BOSS", "ボス", "보스"),
    "GRADE_ELITE": labels("Elite monsters", "精英怪物", "精英怪物", "精鋭モンスター", "엘리트 몬스터"),
    "GRADE_NORMAL": labels("Normal monsters", "一般怪物", "普通怪物", "一般モンスター", "일반 몬스터"),
}
DETAIL = labels(
    "{name} is {grade} with {n} base Tenacity.",
    "{name}是{grade}，基礎韌性為 {n}。",
    "{name}是{grade}，基础韧性为 {n}。",
    "{name}は基本強靱度が{n}の{grade}。",
    "{name}{particle} 기본 강인도가 {n}인 {grade}다.")
PHASE_NOTE = labels(
    "A phase groups possible actions. Its number is independent of the turn count.",
    "行動依階段分組，階段編號不代表回合數。",
    "行动按阶段分组，阶段编号不代表回合数。",
    "フェーズごとに行動の候補があり、フェーズ番号とターン数は別に数える。",
    "단계마다 가능한 행동이 다르며 단계 번호와 턴 수는 별개다.")
VARIANT = labels("Variant", "型態", "形态", "タイプ", "유형")
AREA = labels("Chaos", "卡厄思", "卡厄思", "カオス", "카오스")
NAME = labels("Enemy", "敵人", "敌人", "敵", "적")
TENACITY = labels("Base Tenacity", "基礎韌性", "基础韧性", "基本強靱度", "기본 강인도")
PHASE = labels("Phase", "階段", "阶段", "フェーズ", "단계")
ACTION = labels("Possible actions", "可能的行動", "可能的行动", "行動候補", "가능한 행동")
START = labels("At phase start", "階段開始時", "阶段开始时", "フェーズ開始時", "단계 시작 시")
PASSIVE = labels("Passives", "被動技能", "被动技能", "パッシブスキル", "패시브 스킬")
DROP = labels("Possible Monster Card", "可能獲得的怪物卡牌", "可能获得的怪物卡牌", "入手できることがあるモンスターカード", "획득 가능한 몬스터 카드")
COST = B.L["cost"]
NAMES = labels("Names", "各語言名稱", "各语言名称", "各言語の名称", "언어별 이름")
LANGUAGE = labels("Language", "語言", "语言", "言語", "언어")
LOCALES = labels("English", "繁體中文", "简体中文", "日本語", "한국어")


def table(headers, rows):
    return ["| " + " | ".join(headers) + " |", "|" + " --- |" * len(headers),
            *("| " + " | ".join(row) + " |" for row in rows)]


def slug(name):
    return re.sub("[^a-z0-9]+", "-", name.lower().replace("'", "")).strip("-")


def group(rows):
    """Multiple keys in these tables omit the last numbered suffix of an entry id."""
    groups = defaultdict(list)
    for entry in rows.values():
        groups[entry["id"].rsplit("_", 1)[0]].append(entry)
    return dict(groups)


def collect():
    if REC["build"] != T.PINS["build_number"]:
        raise ValueError("Review the Exploration Archive for the new build in records/enemies.json")
    chaos = T.rows("chaos@chaos.db")
    categories = group(T.rows("chaos_collection@chaos_collection.db"))
    collections = {kind: group(T.rows(f"chaos_collection_{kind}@chaos_collection_{kind}.db"))
                   for kind in ("monster", "boss")}
    monsters = T.rows("monster(*)@monster.db")
    areas, variants = {}, defaultdict(dict)
    for aid, (title, notice, count) in AREAS.items():
        area = chaos[aid]
        assert T.text("en")[area["title"]] == title and notice in NOTICES, aid
        entries = {}
        for category in categories[area["link_chaos_collection_key"]]:
            kind = category["collection_type"].lower()
            if kind not in collections:
                continue
            for row in collections[kind][category["chaos_multiple_key"]]:
                if row["hide"] != "NO":
                    continue
                mid = row["link_monster_id"]
                m = monsters[mid]
                assert (m["grade"] == "GRADE_BOSS") == (kind == "boss") and mid not in entries, mid
                name = T.text("en")[m["name"]]
                entries[mid] = name
                variants[name][mid] = m
        assert len(entries) == count, (aid, len(entries), count)
        areas[aid] = list(entries)
    return areas, variants


def action_keys(monsters):
    sets = group(T.rows("monster(*)@monster_pattern_set.db"))
    patterns = T.rows("monster(*)@monster_pattern.db")
    slots = group(T.rows("monster(*)@monster_pattern_card.db"))
    cards = T.rows("monster(*)@monster_card.db")
    actions = {}
    for mid, monster in monsters.items():
        groups = [defaultdict(list) for _ in range(3)]
        for step in sets[monster["link_monster_pattern_set_key"]]:
            pattern = patterns[step["phase_link_monster_pattern_id"]]
            opening = [pattern["start_link_monster_card_id"]]
            active = [slot[field] for slot in slots[pattern["link_monster_pattern_card_key"]]
                      for field in ("card_link_monster_card_id", "extra_card_link_monster_card_id")]
            passive = [pattern[f"passive{i}_link_monster_card_id"] for i in (0, 1)]
            for phases, ids in zip(groups, (opening, active, passive)):
                for cid in ids:
                    if cid and cid != "none" and T.text("en").get(cards[cid]["name"]):
                        phases[int(step["phase"])].append(cards[cid]["name"])
        assert groups[1], mid
        actions[mid] = groups
    return actions


def reward(monster):
    ids = monster["reward_link_card_id"]
    if ids == "none":
        return None
    # Some rows link both the Chaos card and a Full-Scale Offensive variant.
    cid, = [i for i in ids.strip("[]").split(",") if re.fullmatch(r"card_mon_\d+", i)]
    card = T.rows("card(monster)@card.db")[cid]
    assert card["sort"] == "SORT_MONSTER_UNIQUE", cid
    return card


def word(key, lang):
    if lang == "zh-CN" and key in CN["names"]:
        return CN["names"][key]["name"]
    return T.text(LANGS[lang][1] or "en")[key]


def sources(aids, keys, detail=False, drop=False):
    tables = TABLES + (", " + PATTERNS if detail else "") + (", card(monster)" if drop else "")
    out = [S.src(tables), S.src("text/{en,zht,ja,ko}/text.db")]
    out.extend(NOTICES[i] for i in dict.fromkeys(AREAS[a][1] for a in aids))
    for url in sorted({CN["names"][k]["source"] for k in keys if k in CN["names"]}):
        title = CN["sources"][url]["title"]
        out.append({"title": f"BWIKI {title} (CC BY-NC-SA 3.0)", "url": url})
    return out


def link(lang, name, title):
    folder = LANGS[lang][0]
    prefix = "/" + folder if folder else ""
    return f"[{cell(title)}]({prefix}/enemies/{slug(name)}/)"


def main():
    for key, names in REC["actionNames"].items():
        assert names == {l: word(key, l) for l in LANGS}, key
    areas, variants = collect()
    monsters = {mid: m for group in variants.values() for mid, m in group.items()}
    actions = action_keys(monsters)
    area_keys = {aid: T.rows("chaos@chaos.db")[aid]["title"] for aid in areas}
    slugs = {"areas": [slug(title) for title, _, _ in AREAS.values()],
             "enemies": sorted(slug(name) for name in variants)}
    expected = {"index", *slugs["areas"], *slugs["enemies"]}
    assert len(expected) == 1 + len(areas) + len(variants), "Duplicate enemy or area slug"
    by_grade = {}
    for aid, mids in areas.items():
        by_grade[aid] = {g: sorted({word(monsters[i]["name"], "en") for i in mids if monsters[i]["grade"] == g})
                         for g in GRADES}
        assert all(by_grade[aid].values()) and all(monsters[i]["grade"] in GRADES for i in mids)

    pages = {}
    for lang, (folder, _) in LANGS.items():
        dest = B.DOCS / folder / "enemies"
        stale = {path.stem for path in dest.glob("*.md")} - expected
        if stale:
            raise ValueError(f"Review obsolete enemy pages in {dest}: {sorted(stale)}")
        area_names = {a: word(k, lang) for a, k in area_keys.items()}
        names = {name: word(next(iter(group.values()))["name"], lang) for name, group in variants.items()}
        assert len(set(names.values())) == len(names), f"Ambiguous enemy names in {lang}"
        rows = []
        for aid, grades in by_grade.items():
            title = area_names[aid]
            area_en = AREAS[aid][0]
            rows.append([link(lang, area_en, title), *(str(len(grades[g])) for g in GRADES)])
            body = []
            for grade, members in grades.items():
                if body:
                    body.append("")
                body += ["## " + HEAD[grade][lang], ""]
                body += table([NAME[lang], TENACITY[lang]],
                              [[link(lang, name, names[name]), next(iter(variants[name].values()))["ego_field_value"]]
                               for name in members])
            desc = AREA_DESC[lang].format(name=title, n=sum(map(len, grades.values())), b=len(grades["GRADE_BOSS"]))
            keys = [area_keys[aid], *(monsters[mid]["name"] for mid in areas[aid])]
            pages[dest / (slug(area_en) + ".md")] = S.page(
                title, desc, ARCHIVE_NOTE[lang], sources([aid], keys),
                [word(area_keys[aid], l) for l in LANGS], body, lang)

        pages[dest / "index.md"] = S.page(
            INDEX[lang], SUMMARY[lang].format(n=len(names), a=len(areas)), ARCHIVE_NOTE[lang],
            sources(areas, area_keys.values()), INDEX.values(),
            table([AREA[lang], *(HEAD[g][lang] for g in GRADES)], rows), lang)

        for name, group_rows in variants.items():
            title = names[name]
            # Same-name variants share a page only if their profile matches in every language.
            (grade, value, aliases), = {(m["grade"], m["ego_field_value"], tuple(word(m["name"], l) for l in LANGS))
                                        for m in group_rows.values()}
            desc = DETAIL[lang].format(name=title, grade=GRADE[grade][lang], n=value, particle=B.ko_topic(title))
            body, keys, aids = [], set(), set()
            has_drop = False
            for number, (mid, m) in enumerate(sorted(group_rows.items()), 1):
                keys.add(m["name"])
                places = [a for a in areas if mid in areas[a]]
                aids.update(places)
                keys.update(area_keys[a] for a in places)
                heading = AREA[lang] if len(group_rows) == 1 else f"{VARIANT[lang]} {number}"
                body += [f"## {heading}", ""]
                body += ["- " + link(lang, AREAS[a][0], area_names[a]) for a in places]
                for label, phases in zip((START, ACTION, PASSIVE), actions[mid]):
                    if not phases:
                        continue
                    rows = []
                    for phase, ids in sorted(phases.items()):
                        keys.update(ids)
                        sep = "、" if lang in ("zh-TW", "zh-CN", "ja") else ", "
                        rows.append([str(phase), sep.join(dict.fromkeys(cell(word(i, lang)) for i in ids))])
                    body += [""] + table([PHASE[lang], label[lang]], rows)
                card = reward(m)
                if card:
                    has_drop = True
                    keys.add(card["name"])
                    body += [""] + table([DROP[lang], COST[lang]], [[cell(word(card["name"], lang)), card["cost"]]])
                body.append("")
            body += ["## " + NAMES[lang], ""] + table(
                [LANGUAGE[lang], NAME[lang]], [[LOCALES[l], cell(v)] for l, v in zip(LANGS, aliases)])
            srcs = sources([a for a in areas if a in aids], keys, detail=True, drop=has_drop)
            pages[dest / (slug(name) + ".md")] = S.page(title, desc, PHASE_NOTE[lang], srcs, aliases, body, lang)

    for path, content in pages.items():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content)
    (T.ROOT / "src/enemies.json").write_text(json.dumps(slugs, indent=1) + "\n")
    print(f"{len(areas)} areas, {len(monsters)} enemy IDs, {len(variants)} names, {len(pages)} pages")


if __name__ == "__main__":
    main()
