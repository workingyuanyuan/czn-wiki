"""Write the update history (`updates/`) in every language from records/updates.json.

  python3 -I pipeline/build_updates.py

One page per Galactic Disaster season, one for the launch and an index. A season page lists, per
update notice, what the notice adds for good (AGENTS.md): combatants and partners (from
records/released.json and records/partners.json by the notice they cite), Memory Fragment sets,
story chapters and modes opening for the first time. Names come from the client text of each
language; Simplified Chinese takes BWIKI's names where it has them, else the English name.
Writes src/updates.json (the sidebar's order).
"""

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_pages as B
import enemy_names as EN
import tables as T
from pagetext import cell, slug

ROOT = B.ROOT
DOCS = B.DOCS
REC = json.loads((ROOT / "records" / "updates.json").read_text())
SEASONS = REC["seasons"]
UPDATES = REC["updates"]
LANGS = B.LANGS
PINS = B.PINS
_bwp = ROOT / "cache" / "bwiki" / "pages.json"
BW_PIECES = (json.loads(_bwp.read_text()).get("pieces") or {}) if _bwp.exists() else {}

L = {
    "idx_title": {"en": "Update history", "zh-TW": "更新紀錄", "zh-CN": "更新记录", "ja": "アップデート履歴", "ko": "업데이트 기록"},
    "idx_desc": {"en": "Chaos Zero Nightmare's global updates, {a} to {b}, across {n} Galactic Disaster seasons.",
                 "zh-TW": "《卡厄思夢境》國際服自 {a} 上線至 {b} 的更新，分 {n} 個銀河系災害賽季。",
                 "zh-CN": "《卡厄思梦境》国际服自 {a} 上线至 {b} 的更新，分 {n} 个银河系灾害赛季。",
                 "ja": "『カオスゼロナイトメア』グローバル版の {a}〜{b} のアップデート。銀河系災害シーズンは {n} 回。",
                 "ko": "《카오스 제로 나이트메어》 글로벌 서비스의 {a} 출시부터 {b}까지의 업데이트로, 은하계 재해 시즌은 {n}번이다."},
    "idx_caveat": {"en": "Season 5 opened on 2026-09-30 with its Chapter 0, three weeks before its Chapter 1 and its Chaos on 2026-10-21.",
                   "zh-TW": "第 5 季在 2026-09-30 以第 0 章開始，比第 1 章與賽季卡厄思（2026-10-21）早三週。",
                   "zh-CN": "第 5 季在 2026-09-30 以第 0 章开始，比第 1 章与赛季卡厄思（2026-10-21）早三周。",
                   "ja": "シーズン 5 は 2026-09-30 に第 0 章で始まり、第 1 章とシーズンのカオス（2026-10-21）より 3 週間早い。",
                   "ko": "시즌 5는 2026-09-30에 0장으로 시작했으며, 1장과 시즌 카오스(2026-10-21)보다 3주 이르다."},
    "season_n": {"en": "Season {n}", "zh-TW": "第 {n} 季", "zh-CN": "第 {n} 季", "ja": "シーズン {n}", "ko": "시즌 {n}"},
    "title": {"en": "Season {n}: {name}", "zh-TW": "第 {n} 季：{name}", "zh-CN": "第 {n} 季：{name}", "ja": "シーズン {n}：{name}", "ko": "시즌 {n}: {name}"},
    "alias": {"en": "Galactic Disaster Season {n}", "zh-TW": "銀河系災害第 {n} 季", "zh-CN": "银河系灾害第 {n} 季", "ja": "銀河系災害 シーズン {n}", "ko": "은하계 재해 시즌 {n}"},
    "desc": {"en": "Galactic Disaster Season {n}, {name}, opened on {a} and added {k} combatants.",
             "zh-TW": "銀河系災害第 {n} 季「{name}」{a} 開始，新增 {k} 名戰鬥員。",
             "zh-CN": "银河系灾害第 {n} 季「{name}」{a} 开始，新增 {k} 名战斗员。",
             "ja": "銀河系災害シーズン {n}「{name}」は {a} に始まり、戦闘員 {k} 人を追加した。",
             "ko": "은하계 재해 시즌 {n} 「{name}」은 {a}에 시작해 전투원 {k}명을 추가했다."},
    "caveat": {"en": "Dates are the global service's update dates; the mainland China service runs the seasons on its own dates.",
               "zh-TW": "日期是國際服的更新日；中國大陸國服的賽季日期不同。",
               "zh-CN": "日期是国际服的更新日；国服的赛季日期不同。",
               "ja": "日付はグローバル版のアップデート日。中国本土のサービスは別の日程でシーズンを進める。",
               "ko": "날짜는 글로벌 서비스의 업데이트 날짜이며, 중국 본토 서비스는 시즌을 다른 날짜에 진행한다."},
    "applies": {"en": "Chaos Zero Nightmare, global service; update notices {a} to {b}",
                "zh-TW": "《卡厄思夢境》國際服；{a} 至 {b} 的更新公告",
                "zh-CN": "《卡厄思梦境》国际服；{a} 至 {b} 的更新公告",
                "ja": "『カオスゼロナイトメア』グローバル版、{a}〜{b} のアップデートのお知らせ",
                "ko": "《카오스 제로 나이트메어》 글로벌 서비스, {a}~{b} 업데이트 공지"},
    "season": {"en": "Season", "zh-TW": "賽季", "zh-CN": "赛季", "ja": "シーズン", "ko": "시즌"},
    "opened": {"en": "Opened", "zh-TW": "開始", "zh-CN": "开始", "ja": "開始", "ko": "시작"},
    "ended": {"en": "Ended", "zh-TW": "結束", "zh-CN": "结束", "ja": "終了", "ko": "종료"},
    "chaos": {"en": "Seasonal Chaos", "zh-TW": "賽季卡厄思", "zh-CN": "赛季卡厄思", "ja": "シーズンのカオス", "ko": "시즌 카오스"},
    "story": {"en": "Story chapters", "zh-TW": "劇情章節", "zh-CN": "剧情章节", "ja": "ストーリーの章", "ko": "스토리 챕터"},
    "chapter": {"en": "Chapter", "zh-TW": "章節", "zh-CN": "章节", "ja": "章", "ko": "챕터"},
    "updates": {"en": "Updates", "zh-TW": "更新", "zh-CN": "更新", "ja": "アップデート", "ko": "업데이트"},
    "update": {"en": "Update", "zh-TW": "更新", "zh-CN": "更新", "ja": "アップデート", "ko": "업데이트"},
    "combatants": {"en": "New combatants", "zh-TW": "新戰鬥員", "zh-CN": "新战斗员", "ja": "新戦闘員", "ko": "신규 전투원"},
    "partners": {"en": "New partners", "zh-TW": "新夥伴", "zh-CN": "新伙伴", "ja": "新パートナー", "ko": "신규 파트너"},
    "sets": {"en": "New Memory Fragment sets", "zh-TW": "新記憶碎片套裝", "zh-CN": "新记忆碎片套装", "ja": "新しい記憶の欠片セット", "ko": "신규 기억의 조각 세트"},
    "modes": {"en": "Modes opened", "zh-TW": "首次開放的模式", "zh-CN": "首次开放的模式", "ja": "初めて開いたモード", "ko": "처음 열린 모드"},
    "name": B.L["name"],
    "launch": {"en": "Launch", "zh-TW": "上線", "zh-CN": "上线", "ja": "リリース", "ko": "출시"},
    "launch_desc": {"en": "Chaos Zero Nightmare launched globally on {a} with {n} combatants.",
                    "zh-TW": "《卡厄思夢境》於 {a} 全球上線，當時有 {n} 名戰鬥員。",
                    "zh-CN": "《卡厄思梦境》于 {a} 全球上线，当时有 {n} 名战斗员。",
                    "ja": "『カオスゼロナイトメア』は {a} に世界同時リリースされ、戦闘員は {n} 人だった。",
                    "ko": "《카오스 제로 나이트메어》는 {a} 글로벌 출시됐으며 당시 전투원은 {n}명이었다."},
    "launch_caveat": {"en": "The launch combatants are those in the client that no update notice from 2025-11-12 adds.",
                      "zh-TW": "上線時的戰鬥員指客戶端裡、2025-11-12 起沒有任何更新公告新增的戰鬥員。",
                      "zh-CN": "上线时的战斗员指客户端里、2025-11-12 起没有任何更新公告新增的战斗员。",
                      "ja": "リリース時の戦闘員は、クライアントにあり 2025-11-12 以降のどのアップデートのお知らせも追加していない戦闘員。",
                      "ko": "출시 시점 전투원은 클라이언트에 있고 2025-11-12 이후 어떤 업데이트 공지도 추가하지 않은 전투원이다."},
    "launch_partner": {"en": "Launch rate-up partner", "zh-TW": "上線時機率提升的夥伴", "zh-CN": "上线时概率提升的伙伴", "ja": "リリース時のピックアップパートナー", "ko": "출시 시점 픽업 파트너"},
    "list_sep": {"en": ", ", "zh-TW": "、", "zh-CN": "、", "ja": "、", "ko": ", "},
}
# Season names in Simplified Chinese have no mainland source read here: the English name stays.


def tx(tl):
    return T.text(tl or "en")


def season_name(s, lang):
    tl = LANGS[lang][1]
    return tx(tl).get(f"chaos@title@{s['season']}")


def chapter_name(cid, lang):
    return tx(LANGS[lang][1]).get(f"story_map_chapter@name@{cid}")


def key_name(key, lang):
    return tx(LANGS[lang][1]).get(key)


def set_name(sid, lang):
    tl = LANGS[lang][1]
    if tl is None:
        bw = BW_PIECES.get(sid.rsplit("_", 1)[-1]) if sid.startswith("set_public_") else None
        if bw and bw.get("name"):
            return bw["name"]
    return tx(tl).get(f"piece_set_option@name@{sid}")


def combatants_of(u):
    return [(cid, r) for cid, r in B.RELEASED.items() if r.get("notice", {}).get("url") == u["notice"]["url"] and r.get("date") == u["date"]]


def partners_of(u):
    return [(pid, r) for pid, r in B.PARTNERS.items() if r.get("notice", {}).get("url") == u["notice"]["url"] and r.get("date") == u["date"]]


def cname(cid, lang):
    n = B.names_of(cid)
    return n[lang] or n["en"]


def pname(pid, lang):
    n = B.pnames(pid)
    return n[lang] or n["en"]


def prefix(lang):
    folder = LANGS[lang][0]
    return f"/{folder}" if folder else ""


def frontmatter(title, desc, applies, caveat, srcs, aliases=()):
    fm = ["---", f"title: {B.yaml_str(title)}", f"description: {B.yaml_str(desc)}", f"appliesTo: {B.yaml_str(applies)}",
          f"caveat: {B.yaml_str(caveat)}", f"lastVerified: {B.TODAY}"]
    aliases = [a for a in dict.fromkeys(aliases) if a and a != title]
    if aliases:
        fm += ["aliases:"] + [f"  - {B.yaml_str(a)}" for a in aliases]
    else:
        fm.append("aliases: []")
    fm += ["sources:"]
    seen = set()
    for s in srcs:
        if s["url"] + s["title"] in seen:
            continue
        seen.add(s["url"] + s["title"])
        fm += [f"  - title: {B.yaml_str(s['title'])}", f"    url: {s['url']}"]
    return fm + ["---", ""]


def client_src(tables):
    return {"title": f"Client data build {PINS['build_number']}: {tables}", "url": PINS["host"] + PINS["build"] + "/main/manifest.ssra.zst"}




def season_updates(s):
    return [u for u in UPDATES if u["season"] == s["id"]]


def season_page(s, lang):
    n = int(s["id"].split("-")[1])
    name = season_name(s, lang) or season_name(s, "en")
    title = L["title"][lang].format(n=n, name=name)
    ups = season_updates(s)
    p = prefix(lang)
    added = [cid for u in ups for cid, _ in combatants_of(u)] + [x["en"] for u in ups for x in u.get("unlinked", []) if x["kind"] == "combatant"]
    desc = L["desc"][lang].format(n=n, name=name, a=s["opened"], k=len(added))
    applies = L["applies"][lang].format(a=ups[0]["date"], b=ups[-1]["date"])
    aliases = [L["title"][l2].format(n=n, name=season_name(s, l2) or season_name(s, "en")) for l2 in LANGS] + [L["alias"][l2].format(n=n) for l2 in LANGS]
    srcs = [u["notice"] for u in ups] + [client_src("disaster_season, story_map_chapter, piece_set_option; text/" + (LANGS[lang][1] or "en"))]
    chaos = key_name(s["chaos"], lang) or key_name(s["chaos"], "en")
    area = EN.area_key(s["chaos"])
    if lang == "zh-CN":
        chaos = EN.word(area, lang)
    srcs += EN.sources([area])
    fm = frontmatter(title, desc, applies, L["caveat"][lang], srcs, aliases)
    body = [f"## {L['season'][lang]}", "", f"| {B.L['item'][lang]} | {B.L['value'][lang]} |", "| --- | --- |",
            f"| {L['opened'][lang]} | {s['opened']} |"]
    if s.get("ended"):
        body.append(f"| {L['ended'][lang]} | {s['ended']} |")
    body += [f"| {L['chaos'][lang]} | {chaos} |", ""]
    chapters = [(u["date"], c) for u in ups for c in u["chapters"]]
    if chapters:
        body += [f"## {L['story'][lang]}", "", f"| {L['chapter'][lang]} | {L['opened'][lang]} |", "| --- | --- |"]
        for date, cid in chapters:
            english = chapter_name(cid, "en")
            label = cell(chapter_name(cid, lang) or english)
            body.append(f"| [{label}]({p}/story/{slug(english)}/) | {date} |")
        body.append("")
    cols = [("combatants", lambda u: [f"[{cname(cid, lang)}]({p}/combatants/{r['slug']}/)" for cid, r in combatants_of(u)] + [x["en"] for x in u.get("unlinked", []) if x["kind"] == "combatant"]),
            ("partners", lambda u: [f"[{pname(pid, lang)}]({p}/partners/{r['slug']}/)" for pid, r in partners_of(u)] + [x["en"] for x in u.get("unlinked", []) if x["kind"] == "partner"]),
            ("sets", lambda u: [set_name(x, lang) or set_name(x, "en") for x in u["sets"]]),
            ("modes", lambda u: [key_name(k, lang) or key_name(k, "en") for k in u["modes"]])]
    cols = [(k, f) for k, f in cols if any(f(u) for u in ups)]
    body += [f"## {L['updates'][lang]}", "", "| " + " | ".join([L["update"][lang]] + [L[k][lang] for k, _ in cols]) + " |", "|" + " --- |" * (1 + len(cols))]
    for u in ups:
        cells = [f"[{u['date']}]({u['notice']['url']})"] + [L["list_sep"][lang].join(f(u)) for _, f in cols]
        body.append("| " + " | ".join(cells) + " |")
    body += ["", f"## {B.L['names'][lang]}", "", f"| {B.L['language'][lang]} | {L['name'][lang]} |", "| --- | --- |"]
    for l2 in LANGS:
        body.append(f"| {B.LANG_NAMES[l2]} | {season_name(s, l2) or season_name(s, 'en')} |")
    body.append("")
    return "\n".join(fm + body)


def launch_page(lang):
    p = prefix(lang)
    launch = [(cid, r) for cid, r in B.RELEASED.items() if r.get("kind") == "launch"]
    lp = [(pid, r) for pid, r in B.PARTNERS.items() if r.get("kind") == "launch"]
    title = L["launch"][lang]
    desc = L["launch_desc"][lang].format(a=REC["launch"]["date"], n=len(launch))
    applies = B.HOME[lang]["applies"]
    srcs = [REC["launch"]["notice"]] + [r["notice"] for _, r in lp] + [client_src("char_base, char_combatant")]
    fm = frontmatter(title, desc, applies, L["launch_caveat"][lang], srcs, [L["launch"][l2] for l2 in LANGS])
    body = [f"## {B.HOME[lang]['combatants']}", "", f"| {B.L['name'][lang]} | {B.L['rarity'][lang]} |", "| --- | --- |"]
    for cid, r in sorted(launch, key=lambda x: (-(B.facts(x[0], lang, LANGS[lang][1])["stars"] or 0), cname(x[0], "en"))):
        f = B.facts(cid, lang, LANGS[lang][1])
        body.append(f"| [{cname(cid, lang)}]({p}/combatants/{r['slug']}/) | {B.L['star'][lang].format(n=f['stars'])} |")
    body += ["", f"## {L['launch_partner'][lang]}", ""]
    body += [f"- [{pname(pid, lang)}]({p}/partners/{r['slug']}/)" for pid, r in lp] + [""]
    return "\n".join(fm + body)


def index_page(lang):
    p = prefix(lang)
    a, b = REC["launch"]["date"], UPDATES[-1]["date"]
    title = L["idx_title"][lang]
    desc = L["idx_desc"][lang].format(a=a, b=b, n=len(SEASONS))
    srcs = [REC["launch"]["notice"]] + [u["notice"] for u in UPDATES] + [client_src("disaster_season")]
    fm = frontmatter(title, desc, B.HOME[lang]["applies"], L["idx_caveat"][lang], srcs, [L["idx_title"][l2] for l2 in LANGS])
    body = [f"| {L['season'][lang]} | {L['opened'][lang]} | {L['ended'][lang]} | {L['combatants'][lang]} |", "| --- | --- | --- | --- |",
            f"| [{L['launch'][lang]}]({p}/updates/launch/) | {a} | | {sum(1 for r in B.RELEASED.values() if r.get('kind') == 'launch')} |"]
    for s in SEASONS:
        n = int(s["id"].split("-")[1])
        ups = season_updates(s)
        k = sum(len(combatants_of(u)) + sum(1 for x in u.get("unlinked", []) if x["kind"] == "combatant") for u in ups)
        name = L["title"][lang].format(n=n, name=season_name(s, lang) or season_name(s, "en"))
        body.append(f"| [{name}]({p}/updates/{s['id']}/) | {s['opened']} | {s.get('ended') or ''} | {k} |")
    body.append("")
    return "\n".join(fm + body)


def check():
    """Fail on a record the client or the other records cannot resolve."""
    bad = []
    for s in SEASONS:
        if not all(season_name(s, l) for l in ("en", "zh-TW", "ja", "ko")):
            bad.append(f"season name {s['season']}")
        if not key_name(s["chaos"], "en"):
            bad.append(f"chaos {s['chaos']}")
    for u in UPDATES:
        bad += [f"{u['date']} chapter {c}" for c in u["chapters"] if not chapter_name(c, "en")]
        bad += [f"{u['date']} set {x}" for x in u["sets"] if not set_name(x, "en")]
        bad += [f"{u['date']} mode {k}" for k in u["modes"] if not key_name(k, "en")]
        if u["season"] not in {s["id"] for s in SEASONS}:
            bad.append(f"{u['date']} season {u['season']}")
    dated = {r["notice"]["url"] for r in list(B.RELEASED.values()) + list(B.PARTNERS.values()) if r.get("date") and r.get("kind") != "launch"}
    known = {u["notice"]["url"] for u in UPDATES}
    bad += [f"notice {x} dates a combatant or partner but is not in records/updates.json" for x in sorted(dated - known)]
    if bad:
        raise SystemExit("build_updates: " + "; ".join(bad))


def main():
    check()
    for lang, (folder, _) in LANGS.items():
        d = (DOCS / folder if folder else DOCS) / "updates"
        d.mkdir(parents=True, exist_ok=True)
        (d / "index.md").write_text(index_page(lang))
        (d / "launch.md").write_text(launch_page(lang))
        for s in SEASONS:
            (d / f"{s['id']}.md").write_text(season_page(s, lang))
    (ROOT / "src" / "updates.json").write_text(json.dumps([s["id"] for s in SEASONS][::-1] + ["launch"], indent=1) + "\n")
    print("wrote", len(SEASONS) + 2, "update pages x", len(LANGS))


if __name__ == "__main__":
    main()
