"""Write the combatant pages in every language from the decoded tables of the pinned build.

  python3 -I pipeline/build_pages.py

Reads records/pins.json (build), records/released.json (which combatants, with the notice
that dates each; fail closed), records/names-zh-cn.json (mainland names). Card text comes from
pipeline/gametext.py; a card whose text it cannot fill shows its name and facts only.
Simplified Chinese pages carry no game text: the global client has no Simplified text and the
mainland client's tables are not read.
"""

import json
import re
from urllib.parse import quote as _quote
import sys
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gametext as G
import tables as T
import wikitext as W

ROOT = T.ROOT  # the site folder (pipeline/..), wherever this file is run from
DOCS = ROOT / "src" / "content" / "docs"
PINS = T.PINS
RELEASED = json.loads((ROOT / "records" / "released.json").read_text())["combatants"]
ZHCN = json.loads((ROOT / "records" / "names-zh-cn.json").read_text())
ART = json.loads((ROOT / "records" / "art.json").read_text())
# The mainland service's Simplified Chinese names and card text, as BWIKI gives them (pipeline/bwiki.py).
_bw = ROOT / "cache" / "bwiki" / "pages.json"
BW = json.loads(_bw.read_text()) if _bw.exists() else {"combatants": {}, "partners": {}, "cards": {}}


def same_values(mainland, glob):
    """True when a mainland text gives the same percentages as the global text."""
    pct = lambda ls: sorted(float(x) for x in re.findall(r"(\d+(?:\.\d+)?)%", " ".join(ls)))
    return bool(glob) and pct(mainland) == pct(glob)


def bw_url(u):
    """A BWIKI address with its page name percent-encoded."""
    head, _, page = u.partition("/czn/")
    return head + "/czn/" + _quote(page, safe=":_")
TODAY = date.today().isoformat()

# Page language -> (folder, client text language or None)
LANGS = {"en": ("", "en"), "zh-TW": ("zh-tw", "zht"), "zh-CN": ("zh-cn", None), "ja": ("ja", "ja"), "ko": ("ko", "ko")}


def labels(en, tw, cn, ja, ko):
    return {"en": en, "zh-TW": tw, "zh-CN": cn, "ja": ja, "ko": ko}


# Labels the site writes itself. Labels the game has are read from its text (GAME_LABEL).
L = {
    "profile": {"en": "Profile", "zh-TW": "基本資料", "zh-CN": "基本资料", "ja": "基本情報", "ko": "기본 정보"},
    "item": {"en": "Item", "zh-TW": "項目", "zh-CN": "项目", "ja": "項目", "ko": "항목"},
    "value": {"en": "Value", "zh-TW": "內容", "zh-CN": "内容", "ja": "内容", "ko": "내용"},
    "rarity": {"en": "Rarity", "zh-TW": "稀有度", "zh-CN": "稀有度", "ja": "レアリティ", "ko": "등급"},
    "class": {"en": "Class", "zh-TW": "職業", "zh-CN": "职业", "ja": "クラス", "ko": "클래스"},
    "attribute": {"en": "Attribute", "zh-TW": "屬性", "zh-CN": "属性", "ja": "属性", "ko": "속성"},
    "faction": {"en": "Faction", "zh-TW": "所屬", "zh-CN": "所属", "ja": "所属", "ko": "소속"},
    "released": {"en": "Global release", "zh-TW": "國際服推出", "zh-CN": "国际服推出", "ja": "グローバル版実装", "ko": "글로벌 출시"},
    "seasonal": {"en": "seasonal combatant, outside the standard pool", "zh-TW": "賽季戰鬥員，不進入常駐卡池", "zh-CN": "赛季战斗员，不进入常驻卡池", "ja": "シーズン戦闘員、恒常プール外", "ko": "시즌 전투원, 상시 풀 제외"},
    "launch": {"en": "at launch", "zh-TW": "上線時登場", "zh-CN": "上线时登场", "ja": "リリース時から", "ko": "출시 시점부터"},
    "rateup": {"en": "rate-up, then the standard pool", "zh-TW": "機率提升招募後進入常駐卡池", "zh-CN": "概率提升招募后进入常驻卡池", "ja": "ピックアップ後に恒常プール", "ko": "픽업 후 상시 풀"},
    "cost": {"en": "Cost", "zh-TW": "費用", "zh-CN": "费用", "ja": "コスト", "ko": "비용"},
    "names": {"en": "Names", "zh-TW": "各語言名稱", "zh-CN": "各语言名称", "ja": "各言語の名前", "ko": "언어별 이름"},
    "language": {"en": "Language", "zh-TW": "語言", "zh-CN": "语言", "ja": "言語", "ko": "언어"},
    "name": {"en": "Name", "zh-TW": "名稱", "zh-CN": "名称", "ja": "名前", "ko": "이름"},
    "generated": {"en": "Cards it creates", "zh-TW": "生成的卡牌", "zh-CN": "生成的卡牌", "ja": "生成するカード", "ko": "생성하는 카드"},
    "star": {"en": "{n}-star", "zh-TW": "{n} 星", "zh-CN": "{n} 星", "ja": "★{n}", "ko": "{n}성"},
}
LANG_NAMES = {"en": "English", "zh-TW": "繁體中文", "zh-CN": "简体中文", "ja": "日本語", "ko": "한국어"}
# Text keys of the game's own labels.
ZHCN_LABEL = {"basic": "基本卡牌", "unique": "独特卡牌", "ego": "自我意识技能", "epiphany": "灵光一闪"}
GAME_LABEL = {"basic": "tooltip@title@card_basic_card", "unique": "unique_card", "ego": "tooltip@title@card_tactic_skill", "epiphany": "tooltip@title@talent_spark"}
CATEGORY = {"CARD_ATK": "card_atk", "CARD_SKILL": "card_skill", "CARD_POWER": "card_power", "CARD_CURSE": "card_curse"}
RARITY_STARS = {"RARITY_SSR": 5, "RARITY_SR": 4, "RARITY_R": 3}

cards = T.rows("card(*)@card.db")
se = {**T.rows("card(*)@skill_eff.db"), **T.rows("cs(*)@skill_eff.db")}
cs = T.rows("cs(*)@cs.db")
tips = T.rows("cs(*)@tooltip.db")
spark = T.rows("card(*)@card_r_spark.db")
parent_of = {r["change_link_card_id"]: cards.get(r["link_card_id"]) for r in spark.values()}
combatants = T.rows("char_base@char_combatant.db")
base = T.rows("char_base@char_base.db")


def ctx(tl):
    tx = T.text(tl)

    def tip(i):
        r = tips.get(i)
        return (tx.get(r["title"]) if r else None) or tx.get(f"tooltip@box_tooltip_title@{i.lower()}") or tx.get(f"tooltip@title@{i.lower()}")

    def tal(t):
        return tx.get("tooltip@title@" + t.lower()) or tx.get(t.lower())

    return tx, tip, tal


def assigned_words(tl):
    """The words for the assigned combatant in one client language, as the client's own outside-battle
    texts (`desc_outgame`) put them where the battle text (`desc`) has #match_comb_char# or #own_char#.
    None unless at least three texts agree and none gives other words."""
    tx = T.text(tl)
    norm = lambda s: re.sub(r"\[/?(?:fc|nfc|cfc)\]|\[/\]", "", re.sub(r"</?(?:cc|u|i|rc|color[^>]*)>|</>", "", s))
    seen = {}
    for c in cards.values():
        d, o = c.get("desc"), c.get("desc_outgame")
        if not (d in tx and o in tx) or not re.search(r"#(?:match_comb_char|own_char)#", tx[d]):
            continue
        parts = re.split(r"#(?:match_comb_char|own_char)#", norm(tx[d]))
        m = re.fullmatch("(.+?)".join(re.escape(x) for x in parts), norm(tx[o]))
        if m and len(set(m.groups())) == 1:
            w = m.group(1).strip()
            seen[w] = seen.get(w, 0) + 1
    if not seen:
        return None
    best = max(seen, key=seen.get)
    # A longer phrase that contains the words (負責戰鬥員中) is the same words followed by the sentence.
    if seen[best] < 3 or any(w != best and best not in w for w in seen):
        return None
    return best


ASSIGNED = {tl: assigned_words(tl) for tl in ("en", "zht", "ja", "ko")}


def card_text(cid, tl):
    if tl is None:
        bw = BW["cards"].get(cid)
        try:
            lines = W.lines(bw["description"]) if bw and bw.get("description") else None
        except W.Unknown:
            return None
        return lines if lines and same_values(lines, card_text(cid, "en")) and bw.get("cost") in (None, str(cards[cid]["cost"])) else None
    tx, tip, tal = ctx(tl)
    try:
        return G.render(cards[cid], tx, se, cs, tip, tal, parent_of.get(cid),
                        assigned=ASSIGNED.get(tl))
    except G.Unresolved:
        return None


def card_name(cid, tl):
    """The card's name in the client language; English where the page's language has no edition."""
    c = cards[cid]
    key = c.get("name") if c.get("name") not in (None, "none") else (parent_of.get(cid) or {}).get("name")
    if tl is None and (BW["cards"].get(cid) or {}).get("name"):
        return BW["cards"][cid]["name"]
    return T.text(tl or "en").get(key)


def variants(cid):
    out = [r for r in spark.values() if r["link_card_id"] == cid]
    return sorted(out, key=lambda r: r["id"])


def children(cid):
    return [i for i in cards[cid].get("child_link_card_id", "[]").strip("[]").split(",") if i and i in cards]


def ko_topic(name):
    """은 after a final consonant, 는 after a vowel; 은(는) for a name that does not end in Hangul."""
    c = name[-1] if name else ""
    if "\uac00" <= c <= "\ud7a3":
        return "은" if (ord(c) - 0xAC00) % 28 else "는"
    return "은(는)"


def yaml_str(s):
    return json.dumps(s, ensure_ascii=False)


def names_of(cid):
    b = base[cid]
    out = {}
    for lang, (_, tl) in LANGS.items():
        out[lang] = T.text(tl).get(b["name"]) if tl else ((BW["combatants"].get(cid) or ZHCN.get(cid) or {}).get("name"))
    return out


def facts(cid, lang, tl):
    """Profile rows in the page's language; the game's own words where it has them."""
    c, b = combatants[cid], base[cid]
    gtl = tl or "zht"  # Simplified pages take labels from the global client only where noted below
    tx = T.text(gtl)
    stars = RARITY_STARS.get(b["rarity"])
    klass = tx.get(T.rows("base_class_define@base_class_define.db")[c["link_base_class_define_id"]]["class_name"])
    eg = T.rows("ego_type@ego_type.db").get(c["link_ego_type_id"], {})
    attr = tx.get(eg.get("title", ""))
    fac = tx.get(b["link_faction_id"])
    sub = tx.get(b.get("link_sub_faction_id", ""))
    if tl is None:  # Simplified: BWIKI's words, else the word BWIKI gives the same client id elsewhere, or none
        bw = BW["combatants"].get(cid) or {}
        klass, attr, fac, sub = bw.get("char_class"), bw.get("ego"), bw.get("faction"), bw.get("sub_faction")
        if not bw:
            klass = CN_WORDS["class"].get(c["link_base_class_define_id"])
            attr = CN_WORDS["ego"].get(c["link_ego_type_id"])
            fac = CN_WORDS["faction"].get(b["link_faction_id"])
            sub = CN_WORDS["sub_faction"].get(b.get("link_sub_faction_id"))
    return {"stars": stars, "class": klass, "attr": attr, "faction": fac, "sub": sub}


def cn_words():
    """Mainland words for client ids, from BWIKI's combatant and partner pages: an id gets a word only
    when every page with that id gives the same word (a page BWIKI lacks takes it from there)."""
    seen = {k: {} for k in ("class", "ego", "faction", "sub_faction")}

    def add(kind, key, word):
        if key and word:
            seen[kind].setdefault(key, set()).add(word)
    for cid, bw in BW["combatants"].items():
        if cid in combatants and cid in base:
            add("class", combatants[cid]["link_base_class_define_id"], bw.get("char_class"))
            add("ego", combatants[cid]["link_ego_type_id"], bw.get("ego"))
            add("faction", base[cid]["link_faction_id"], bw.get("faction"))
            add("sub_faction", base[cid].get("link_sub_faction_id"), bw.get("sub_faction"))
    pb, pc = T.rows("partner_base@char_base.db"), T.rows("partner_base@char_partner.db")
    for pid, bw in BW["partners"].items():
        if pid in pb and pid in pc:
            add("faction", pb[pid]["link_faction_id"], bw.get("faction"))
            add("sub_faction", pb[pid].get("link_sub_faction_id"), bw.get("sub_faction"))
    return {k: {i: next(iter(w)) for i, w in v.items() if len(w) == 1} for k, v in seen.items()}


CN_WORDS = cn_words()


def section_cards(cid, ids, lang, tl, label):
    out = [f"## {label}", ""]
    for i in ids:
        out += card_block(i, lang, tl, level=3)
    return out


def card_block(i, lang, tl, level=3):
    c = cards[i]
    nm = card_name(i, tl) or i
    tx = T.text(tl) if tl else None
    cat = tx.get(CATEGORY.get(c["card_category"], "")) if tx else (BW["cards"].get(i) or {}).get("card_category")
    rar = tx.get(c["rarity"].lower()) if tx else (BW["cards"].get(i) or {}).get("rarity")
    out = [f"{'#' * level} {nm}", ""]
    meta = [x for x in (cat, rar, f"{L['cost'][lang]} {c['cost']}") if x]
    out += [" · ".join(meta), ""]
    lines = card_text(i, tl)
    if lines:
        out += quote(lines)
    vs = variants(i)
    if vs:
        ep = T.text(tl).get(GAME_LABEL["epiphany"]) if tl else ZHCN_LABEL["epiphany"]
        for n, v in enumerate(vs, 1):
            vid = v["change_link_card_id"]
            if vid not in cards:
                continue
            vl = card_text(vid, tl)
            if not vl:
                continue
            out += [f"**{ep} {n}** · {L['cost'][lang]} {cards[vid]['cost']}", ""]
            out += quote(vl)
            if vid == "c_30093_srt4_rsp3" and tl:
                # The card-use effect caps targets at five. The mainland wording already says so.
                out += [{"en": "At most 5 Effulgent Blades can activate.",
                         "zh-TW": "最多啟動 5 張極光劍。",
                         "ja": "起動する極光剣は最大5枚。",
                         "ko": "극광검은 최대 5장까지 기동한다."}[lang], ""]
    return out


def quote(lines):
    out = []
    for n, ln in enumerate(lines):
        if n:
            out.append(">")
        out.append("> " + md_escape(ln))
    return out + [""]


def md_escape(s):
    return re.sub(r"([\[\]*_`])", r"\\\1", s)


def page(cid, lang):
    folder, tl = LANGS[lang]
    rel = RELEASED[cid]
    c = combatants[cid]
    names = names_of(cid)
    name = names[lang] or names["en"]
    f = facts(cid, lang, tl)
    star = L["star"][lang].format(n=f["stars"])
    desc = {
        "en": f"{name} is a {star} {f['attr']} {f['class']} combatant of {re.sub(r'^(?!The )', 'the ', f['faction'] or '')} faction.",
        "zh-TW": f"{name}是{f['attr']}屬性的{f['stars']}星{f['class']}戰鬥員，所屬{f['faction']}。",
        "zh-CN": f"{name}是{f['attr']}属性的{f['stars']}星{f['class']}战斗员，所属{f['faction']}。" if f["class"] and f["faction"] else f"{name}是{f['stars']}星战斗员。",
        "ja": f"{name}は{f['attr']}属性の★{f['stars']}{f['class']}戦闘員で、所属は{f['faction']}。",
        "ko": f"{name}{ko_topic(name)} {f['attr']} 속성의 {f['stars']}성 {f['class']} 전투원이며 소속은 {f['faction']}이다.",
    }[lang]
    build = f"global client data build {PINS['build_number']}"
    applies = {
        "en": f"Chaos Zero Nightmare, global service; {build}",
        "zh-TW": f"《卡厄思夢境》國際服；客戶端資料 build {PINS['build_number']}",
        "zh-CN": f"《卡厄思梦境》国际服；客户端数据 build {PINS['build_number']}",
        "ja": f"『カオスゼロナイトメア』グローバル版、クライアントデータ build {PINS['build_number']}",
        "ko": f"《카오스 제로 나이트메어》 글로벌 서비스, 클라이언트 데이터 build {PINS['build_number']}",
    }[lang]
    caveat = {
        "en": "Card values are those of the base card; Epiphanies and potentials change them during a Chaos run.",
        "zh-TW": "卡牌數值是基本卡牌的數值；靈光一閃與潛能會在卡厄思中改變它們。",
        "zh-CN": "卡牌文字是国服文本；国服与国际服的个别卡牌数值不同。",
        "ja": "カードの数値は基本カードのもので、ヒラメキと潜在能力がカオスの中で変える。",
        "ko": "카드 수치는 기본 카드의 값이며, 번뜩임과 잠재력이 카오스 안에서 바꾼다.",
    }[lang]
    if cid == "1069":
        caveat = {
            "en": "For each 20 Attack above 600, Tenebria’s unique stat potential says +1% in English and +2% in Traditional Chinese, Japanese and Korean.",
            "zh-TW": "泰妮布里雅的強化獨特能力值在攻擊力超過 600 後，每 20 點的加成在繁中、日、韓文為 +2%，英文為 +1%。",
            "zh-CN": "攻击力超过 600 后，这个独特属性潜力每 20 点的加成在繁中、日、韩文为 +2%，英文为 +1%。",
            "ja": "テネブレアの固有能力値強化は攻撃力 600 超過分の 20 ごとに日本語・繁体字・韓国語で +2%、英語で +1%。",
            "ko": "테네브리아의 고유 능력치 강화는 공격력 600 초과분 20당 한국어·일본어·번체에서 +2%, 영어에서 +1%다.",
        }[lang]
    aliases = [n for l2, n in names.items() if n and n != name]
    aliases = list(dict.fromkeys(aliases))
    srcs = [
        {"title": f"Client data build {PINS['build_number']}: char_base, char_combatant, card, card_r_spark, skill_eff, cs tables", "url": PINS["host"] + PINS["build"] + "/main/manifest.ssra.zst"},
        {"title": f"Client data build {PINS['build_number']}: {GROWTH_TABLES} tables", "url": PINS["host"] + PINS["build"] + "/main/manifest.ssra.zst"},
    ]
    if True:
        srcs.append({"title": f"Client data build {PINS['build_number']}: text/{tl or 'en'}/text.db", "url": PINS["host"] + PINS["build"] + "/main/manifest.ssra.zst"})
    if rel.get("notice"):
        srcs.insert(0, rel["notice"])
    # The names table shows the mainland name in every language; zh-CN shows BWIKI's card text.
    if cid == "1069":
        srcs.append({"title": f"Client data build {PINS['build_number']}: potential_node@desc@unique@1069_7 (en, zht, ja, ko)", "url": PINS["host"] + PINS["build"] + "/main/manifest.ssra.zst"})
    if cid in BW["combatants"]:
        srcs.append({"title": f"卡厄思梦境 BWIKI：{BW['combatants'][cid]['name']}及其卡牌页（CC BY-NC-SA 3.0）", "url": bw_url(BW["combatants"][cid]["page"])})
    elif cid in ZHCN:
        srcs.append({"title": "卡厄思梦境 BWIKI：主战员图鉴", "url": ZHCN[cid]["source"]})

    fm = ["---", f"title: {yaml_str(name)}", f"description: {yaml_str(desc)}", f"appliesTo: {yaml_str(applies)}",
          f"caveat: {yaml_str(caveat)}", f"lastVerified: {TODAY}"]
    if aliases:
        fm += ["aliases:"] + [f"  - {yaml_str(a)}" for a in aliases]
    art = ART["combatants"].get(cid)
    if art:
        fm += ["art:", f"  - title: {yaml_str(ART['page']['title'])}", f"    url: {ART['page']['url']}",
               "  - title: \"Image file\"", f"    url: {art}"]
    fm += ["sources:"]
    for s in srcs:
        fm += [f"  - title: {yaml_str(s['title'])}", f"    url: {s['url']}"]
    fm += ["---", ""]

    body = ([f"![{name}](/art/combatants/{rel['slug']}.webp)", ""] if art else []) + [f"## {L['profile'][lang]}", "", f"| {L['item'][lang]} | {L['value'][lang]} |", "| --- | --- |",
            f"| {L['rarity'][lang]} | {star} |"]
    if f["class"]:
        body += [f"| {L['class'][lang]} | {f['class']} |", f"| {L['attribute'][lang]} | {f['attr']} |",
                 f"| {L['faction'][lang]} | {f['faction']}" + (f" ({f['sub']})" if f['sub'] else "") + " |"]
    if rel.get("date"):
        kind = L[{"seasonal": "seasonal", "launch": "launch"}.get(rel.get("kind"), "rateup")][lang]
        body += [f"| {L['released'][lang]} | {rel['date']} ({kind}) |"]
    body += profile_rows(CINFO.get(c.get("link_combatant_info_id")), lang, tl) + dice_row(cid, lang, tl)
    body += [""]

    trauma = DOCS / folder / "trauma-code" / (rel["slug"] + ".md")
    if trauma.exists():
        prefix = f"/{folder}" if folder else ""
        body += [f"- [{page_title(trauma)}]({prefix}/trauma-code/{rel['slug']}/)", ""]

    if True:
        tx = T.text(tl) if tl else None
        label = (lambda k: tx.get(GAME_LABEL[k])) if tl else (lambda k: ZHCN_LABEL[k])
        start = [c[f"start_{n}_link_card_id"] for n in range(1, 5) if c.get(f"start_{n}_link_card_id") not in (None, "none")]
        uniq = [c[f"spark_card_{n}_link_card_id"] for n in range(1, 5) if c.get(f"spark_card_{n}_link_card_id") not in (None, "none")]
        # Starting cards 1 and 2 are the same card; list each card once.
        seen, start1 = set(), []
        for i in start:
            key = (card_name(i, "en"), tuple(card_text(i, "en") or ()))
            if key not in seen:
                seen.add(key)
                start1.append(i)
        body += section_cards(cid, start1, lang, tl, label("basic"))
        body += section_cards(cid, uniq, lang, tl, label("unique"))
        ego = c.get("collapse_skill_link_card_id")
        if ego and ego in cards:
            body += [f"## {label('ego')}", ""] + card_block(ego, lang, tl, level=3)
        made = []
        for i in start1 + uniq + ([ego] if ego else []):
            for ch in children(i):
                if ch not in made:
                    made.append(ch)
        if made:
            body += section_cards(cid, made, lang, tl, L["generated"][lang])

    prefix = f"/{folder}" if folder else ""
    body += base_stats(cid, lang, tl, prefix) + potential_section(cid, lang, tl) + limit_section(cid, lang, tl) + collapse_section(cid, lang, tl)

    body += [f"## {L['names'][lang]}", "", f"| {L['language'][lang]} | {L['name'][lang]} |", "| --- | --- |"]
    for l2 in LANGS:
        if names[l2]:
            body.append(f"| {LANG_NAMES[l2]} | {names[l2]} |")
    body.append("")
    return "\n".join(fm + body)


def main():
    for cid, rel in RELEASED.items():
        for lang, (folder, _) in LANGS.items():
            d = DOCS / folder / "combatants" if folder else DOCS / "combatants"
            d.mkdir(parents=True, exist_ok=True)
            (d / f"{rel['slug']}.md").write_text(page(cid, lang))
    print("wrote", len(RELEASED), "combatants x", len(LANGS))
    # Every named combatant of the client, for the unreleased-name check of scripts/check-dist.mjs.
    cand = []
    for cid, b in base.items():
        if b.get("char_type") != "CHAR_COMBATANT" or cid not in combatants:
            continue
        names = {tl: T.text(tl).get(b["name"]) for tl in ("en", "zht", "ja", "ko")}
        if names["en"] and not names["en"].lower().startswith(("test", "battle test")):
            cand.append({"id": cid, "names": names})
    (ROOT / "cache" / "candidates.json").write_text(json.dumps({"combatants": cand}, ensure_ascii=False))


# ---- Growth and profile facts: potentials, Ego Manifestation, Mental Breakdown, base stats, profile ----
# Tables of the pinned build (pipeline/cdn.py get): combatant_info, supporter_info, stat_list, potential_node,
# potential_node_effect, potential_node_type_define, char_growth_material, combatant_limit_break,
# collapse_passive, dice_technique, partner_ego_passive, partner_ego_passive_eff.
CINFO = T.rows("combatant_info@combatant_info.db")
SINFO = T.rows("supporter_info@supporter_info.db")
STAT = T.rows("stat_list@stat_list.db")
PNODE = T.rows("potential_node@potential_node.db")
PEFF = T.rows("potential_node@potential_node_effect.db")
PTYPE = T.rows("potential_node_type_define@potential_node_type_define.db")
GMAT = T.rows("char_growth@char_growth_material.db")
LBREAK = T.rows("combatant_limit_break@combatant_limit_break.db")
COLL = T.rows("collapse_passive@collapse_passive.db")
DICE = T.rows("dice_technique@dice_technique.db")
EGOP = T.rows("partner_ego_passive@partner_ego_passive.db")
EGOE = T.rows("partner_ego_passive@partner_ego_passive_eff.db")
GROWTH_TABLES = "combatant_info, stat_list, potential_node, potential_node_effect, potential_node_type_define, char_growth_material, combatant_limit_break, collapse_passive, dice_technique"
PARTNER_GROWTH_TABLES = "supporter_info, stat_list, partner_ego_passive, partner_ego_passive_eff"

# Labels the site writes itself; the game's own labels are read from its text (GROWTH_GAME).
GL = {
    "base": {"en": "Base stats", "zh-TW": "基礎數值", "zh-CN": "基础数值", "ja": "基礎ステータス", "ko": "기본 능력치"},
    "stat": {"en": "Stat", "zh-TW": "能力值", "zh-CN": "能力值", "ja": "ステータス", "ko": "능력치"},
    "growth": {"en": "Level and Promotion gains", "zh-TW": "等級與升階成長", "zh-CN": "等级与升阶成长", "ja": "レベルと昇格の成長", "ko": "레벨과 진급 성장"},
    "node": {"en": "Node", "zh-TW": "節點", "zh-CN": "节点", "ja": "ノード", "ko": "노드"},
    "values": {"en": "Value by level", "zh-TW": "各等級數值", "zh-CN": "各等级数值", "ja": "レベルごとの値", "ko": "레벨별 수치"},
    "promo": {"en": "Promotion", "zh-TW": "升階", "zh-CN": "升阶", "ja": "昇格", "ko": "진급"},
    "effect": {"en": "Effect", "zh-TW": "效果", "zh-CN": "效果", "ja": "効果", "ko": "효과"},
    "effect_max": {"en": "Effect at the highest purchased level", "zh-TW": "升級效果（不含顯現自我意識加成）", "zh-CN": "升级效果（不含显现自我意识加成）", "ja": "強化上限での効果（エゴ発現を除く）", "ko": "강화 최대 레벨 효과(에고 발현 제외)"},
    "materials": {"en": "Materials", "zh-TW": "材料", "zh-CN": "材料", "ja": "素材", "ko": "재료"},
    "slot": {"en": "Material {n}", "zh-TW": "材料 {n}", "zh-CN": "材料 {n}", "ja": "素材 {n}", "ko": "재료 {n}"},
    "item": {"en": "Item", "zh-TW": "道具", "zh-CN": "道具", "ja": "アイテム", "ko": "아이템"},
    "stage": {"en": "Stage", "zh-TW": "階段", "zh-CN": "阶段", "ja": "段階", "ko": "단계"},
    "name": {"en": "Name", "zh-TW": "名稱", "zh-CN": "名称", "ja": "名前", "ko": "이름"},
    "kind": {"en": "Kind", "zh-TW": "類型", "zh-CN": "类型", "ja": "種類", "ko": "종류"},
    "lv": {"en": "Lv. {a}–{b}", "zh-TW": "Lv. {a}–{b}", "zh-CN": "Lv. {a}–{b}", "ja": "Lv. {a}–{b}", "ko": "Lv. {a}–{b}"},
    "lv1": {"en": "Lv. {a}", "zh-TW": "Lv. {a}", "zh-CN": "Lv. {a}", "ja": "Lv. {a}", "ko": "Lv. {a}"},
    "raised": {"en": "{label} stage {n}: {v}", "zh-TW": "{label}第 {n} 階段：{v}", "zh-CN": "{label}第 {n} 阶段：{v}", "ja": "{label}第{n}段階：{v}", "ko": "{label} {n}단계: {v}"},
    "level": {"en": "Level", "zh-TW": "等級", "zh-CN": "等级", "ja": "レベル", "ko": "레벨"},
    "from_stage": {"en": "From stage", "zh-TW": "起始階段", "zh-CN": "起始阶段", "ja": "開始段階", "ko": "시작 단계"},
    "cv": {"en": "Voice actor ({0})", "zh-TW": "配音員（{0}）", "zh-CN": "配音演员（{0}）", "ja": "声優（{0}）", "ko": "성우 ({0})"},
    "vo_ko": {"en": "Korean", "zh-TW": "韓語", "zh-CN": "韩语", "ja": "韓国語", "ko": "한국어"},
    "vo_ja": {"en": "Japanese", "zh-TW": "日語", "zh-CN": "日语", "ja": "日本語", "ko": "일본어"},
    "vo_en": {"en": "English", "zh-TW": "英語", "zh-CN": "英语", "ja": "英語", "ko": "영어"},
    "vo_zhs": {"en": "Chinese", "zh-TW": "中文", "zh-CN": "中文", "ja": "中国語", "ko": "중국어"},
    "birthday": {"zh-CN": "生日"},
    "talent": {"zh-CN": "队伍特性"},
    "potential": {"zh-CN": "潜力"},
    "limit": {"zh-CN": "显现自我意识"},
    "collapse": {"zh-CN": "崩溃"},
    "exploration": {"zh-CN": "探索被动"},
    "promotions": {"zh-CN": "升阶"},
    "date": {"en": "{m} {d}", "zh-TW": "{n} 月 {d} 日", "zh-CN": "{n} 月 {d} 日", "ja": "{n}月{d}日", "ko": "{n}월 {d}일"},
    "stat_link": {"en": "Stat gains by level and Promotion", "zh-TW": "等級與升階的能力值成長", "zh-CN": "等级与升阶的能力值成长", "ja": "レベルと昇格によるステータス成長", "ko": "레벨과 진급에 따른 능력치 성장"},
}
GROWTH_GAME = {"race": "ui_character_profile_race_type", "birthday": "ui_character_profile_birth", "gift": "ui_character_profile_specialty",
               "talent": "char_info_text_technique", "potential": "ui_potential_node", "limit": "ui_char_limit_break",
               "collapse": "tooltip@title@cs_collapse_000", "exploration": "ui_partner_ego_passive", "promotions": "ui_character_ascend_title"}
MONTHS = ["january", "february", "march", "april", "may", "june", "july", "august", "september", "october", "november", "december"]
# Base stats of char_combatant, in the order shown; zero values of the rest are left out.
BASE_STATS = ["s_atk", "s_def", "s_hp", "s_cri", "s_cri_dmg_rate", "s_weak_ego_dmg_rate"]
MORE_STATS = ["s_charging_power", "s_red_dmg_rate", "s_blue_dmg_rate", "s_green_dmg_rate", "s_orange_dmg_rate", "s_purple_dmg_rate",
              "s_addi_atk_dmg_rate", "s_dot_atk_dmg_rate"]


def gl(key, lang, tl):
    """A label: the game's word in the client language where it has one, else the site's."""
    if key in GROWTH_GAME and tl:
        w = T.text(tl).get(GROWTH_GAME[key])
        if w:
            return w
    return GL[key].get(lang) or T.text("en").get(GROWTH_GAME.get(key, ""), GL[key].get("en"))


def game_word(key, tl):
    """A game word in the page's client language; English where the page's language has no edition."""
    return T.text(tl or "en").get(key)


def stat_value(stat_id, v):
    """A stat value as the client formats it (stat_list.value_expose_form: "{0}%", "+{0}")."""
    form = STAT[stat_id]["value_expose_form"] if stat_id in STAT else "{0}"
    return form.replace("{0}", _num(v))


def _num(v):
    f = float(v)
    return str(int(f)) if f == int(f) else f"{f:g}"


def text_lines(key, tl, fill=None):
    """An effect text the client gives with its values written in, cleaned for a page; `fill` replaces
    a "{0}" the client fills from the row's value. None where the client has no such text."""
    if tl is None:
        return None
    t = T.text(tl).get(key)
    if t is None:
        return None
    if fill is not None:
        t = t.replace("{0}", fill)
    return None if "TRIGGER_" in t else clean(t)


def table(heads, rows, tl):
    """A table whose last column is game text; Simplified Chinese pages have no such text and drop it."""
    if tl is None:
        heads, rows = heads[:-1], [r[:-1] for r in rows]
    return ["| " + " | ".join(heads) + " |", "|" + " --- |" * len(heads)] + ["| " + " | ".join(r) + " |" for r in rows]


def cell_text(lines):
    return md_escape(" / ".join(lines)).replace("|", "／") if lines else ""


def birthday(info, lang):
    m = info.get("birth_month", "").removeprefix("ui_label_month_")
    d = re.match(r"ui_label_day_(\d+)", info.get("birth_day", ""))
    if m not in MONTHS or not d:
        return None
    return GL["date"][lang].format(m=T.text("en").get(info["birth_month"]) or m.title(), n=MONTHS.index(m) + 1, d=int(d.group(1)))


def profile_rows(info, lang, tl):
    """Profile rows from combatant_info or supporter_info: race, birthday, gift, voice actors. Simplified
    Chinese pages show only the birthday (written by the site) and the voice actors' names in English."""
    if not info:
        return []
    out = []
    if tl:
        race = T.text(tl).get(info.get("race_type", "").lower())
        if race and race not in {"Unknown", "不明", "불명"}:
            out.append(f"| {gl('race', lang, tl)} | {race} |")
    b = birthday(info, lang)
    if b:
        out.append(f"| {gl('birthday', lang, tl)} | {b} |")
    if tl:
        gift = T.text(tl).get(info.get("specialty", ""))
        if gift:
            out.append(f"| {gl('gift', lang, tl)} | {md_escape(gift)} |")
    for vo in ("ko", "ja", "en", "zhs"):
        cv = info.get(f"cv_{vo}", "CV_NONE")
        if cv == "CV_NONE":
            continue
        name = T.text(tl or "en").get(cv.lower()) or T.text("en").get(cv.lower())
        if name and name != "尚未选角":
            out.append(f"| {GL['cv'][lang].format(GL['vo_' + vo][lang])} | {name} |")
    return out


def dice_row(cid, lang, tl):
    c = combatants[cid]
    d = DICE.get(c.get("link_dice_technique_id"))
    if not d or c.get("dice_technique_value") in (None, "-1"):
        return []
    return [f"| {gl('talent', lang, tl)} | {game_word(d['name'], tl)} +{c['dice_technique_value']} |"]


def base_stats(cid, lang, tl, prefix):
    c = combatants[cid]
    rows = [f"## {GL['base'][lang]}", "", f"| {GL['stat'][lang]} | {L['value'][lang]} |", "| --- | --- |"]
    for k in BASE_STATS + MORE_STATS:
        v = c.get(k)
        if v is None or (k in MORE_STATS and float(v) == 0):
            continue
        rows.append(f"| {game_word(k, tl)} | {stat_value(k.upper(), v)} |")
    rows += ["", f"- [{GL['stat_link'][lang]}]({prefix}/systems/roster-levels/)", ""]
    return rows


def potential_nodes(cid):
    """The combatant's current potential tree: node ids of eight digits (combatant id + node + level).
    The client also keeps an older tree of six-digit ids for 23 combatants; it is not used."""
    rows = [r for r in PNODE.values() if r["link_char_combatant_id"] == cid and re.fullmatch(re.escape(cid) + r"\d{4}", r["id"])]
    nodes = {}
    for r in sorted(rows, key=lambda r: (r["node_num"], int(r["node_level"]))):
        nodes.setdefault(r["node_num"], []).append(r)
    return nodes


def node_value(r):
    """The node level's value: the one value its effects share; None if they differ or have none."""
    vals = {PEFF[e]["value"] for e in r["link_potential_node_effect_id"].strip("[]").split(",") if e in PEFF}
    vals.discard("-1")
    return _num(next(iter(vals))) if len(vals) == 1 else None


def limit_breaks(cid):
    """Ego Manifestation stages 1 to 6 of combatant_limit_break (stage 0 is the starting state)."""
    g = combatants[cid]["link_combatant_limit_break_group"]
    return sorted((r for r in LBREAK.values() if r["group"] == g and r["break_level"] != "0"), key=lambda r: int(r["break_level"]))


def raised_levels(cid, node_num):
    """[(stage, levels)]: each Ego Manifestation stage that raises a potential node's highest level, in order."""
    return [(int(r["break_level"]), int(r["break_value"].strip("[]"))) for r in limit_breaks(cid)
            if r["break_type"] == "BREAK_TYPE_POTENTIAL_LEVEL_UP" and node_num in r["potential_node_num"].strip("[]").split(",")]


def ranges(pairs):
    """[(level, x)] -> "x (Lv. a–b), y (Lv. c–d)" over runs of the same x."""
    runs = []
    for lv, x in pairs:
        if runs and runs[-1][2] == x and runs[-1][1] == lv - 1:
            runs[-1][1] = lv
        else:
            runs.append([lv, lv, x])
    return runs


def potential_section(cid, lang, tl):
    nodes = potential_nodes(cid)
    if not nodes:
        return []
    label = gl("potential", lang, tl)
    trs = []
    for num, rows in nodes.items():
        mx = int(rows[0]["max_level"])
        paid = [r for r in rows if int(r["node_level"]) <= mx]
        t = PTYPE.get(rows[0]["link_potential_node_type_define_id"], {})
        name = game_word(t.get("sub_title", ""), tl) or ""
        has_value = "{0}" in (T.text("en").get(paid[-1]["desc"]) or "")
        values = ""
        if has_value:
            vs = [node_value(r) for r in paid]
            if None in vs:
                continue
            values = " / ".join(vs)
            top = mx
            for stage, n in raised_levels(cid, num):
                extra = [node_value(r) for r in rows if top < int(r["node_level"]) <= top + n]
                if len(extra) != n or None in extra:
                    break
                values += "<br>" + GL["raised"][lang].format(label=gl("limit", lang, tl), n=stage, v=" / ".join(extra))
                top += n
        promo = ranges([(int(r["node_level"]), r["unlock_combatant_ascend"]) for r in paid])
        promo_s = ", ".join(f"{x}" + ("" if len(promo) == 1 else f" ({GL['lv' if a != b else 'lv1'][lang].format(a=a, b=b)})") for a, b, x in promo)
        text = text_lines(paid[-1]["desc"], tl, node_value(paid[-1]) if has_value else None)
        trs.append([md_escape(name), values, promo_s, cell_text(text)])
    out = [f"## {label}", ""] + table([GL["node"][lang], GL["values"][lang], GL["promo"][lang], GL["effect_max"][lang]], trs, tl)
    gm = GMAT.get(base[cid].get("link_char_growth_material_id"), {})
    items = [(n, gm.get(f"potential_material_{n}_link_item_id")) for n in range(1, 7)]
    items = [(n, game_word(f"item@name@{i}", tl)) for n, i in items if i and i != "-1"]
    if items:
        out += ["", f"| {GL['materials'][lang]} | {GL['item'][lang]} |", "| --- | --- |"]
        out += [f"| {GL['slot'][lang].format(n=n)} | {nm} |" for n, nm in items if nm]
    return out + ["", f"- [{label}]({'/' + LANGS[lang][0] if LANGS[lang][0] else ''}/systems/roster-potential/)", ""]


def limit_section(cid, lang, tl):
    rows = limit_breaks(cid)
    if not rows:
        return []
    label = gl("limit", lang, tl)
    trs = [[r["break_level"], game_word(r["title"], tl) or "", game_word(r["sub_title"], tl) or ""] for r in rows]
    return [f"## {label}", ""] + table([GL["stage"][lang], GL["name"][lang], GL["kind"][lang]], trs, True) + [""]


def collapse_section(cid, lang, tl):
    r = COLL.get(combatants[cid].get("link_collapse_passive_id"))
    if not r:
        return []
    name = game_word(r["name"], tl)
    if not name:
        return []
    out = [f"## {gl('collapse', lang, tl)}", "", f"### {name}", ""]
    return out


def ego_passives(pid):
    key = pchar[pid].get("link_partner_ego_passive_key")
    if not key or key == "none":
        return []
    return sorted((r for r in EGOP.values() if r["id"].startswith(key + "_")), key=lambda r: r["id"])


def exploration_section(pid, lang, tl):
    rows = ego_passives(pid)
    if not rows:
        return []
    trs = []
    for r in rows:
        e = EGOE.get(f"{r['link_partner_ego_passive_eff_key']}_{int(r['level']):02d}")
        if e:
            trs.append([game_word(e["name"], tl) or "", r["level"], r["limit_break"], cell_text(text_lines(e["description"], tl))])
    heads = [GL["name"][lang], GL["level"][lang], gl("limit", lang, tl), GL["effect"][lang]]
    return [f"## {gl('exploration', lang, tl)}", ""] + table(heads, trs, tl) + [""]


def partner_stats(pid, lang, tl):
    c = pchar[pid]
    rows = []
    for k, sid in (("default_atk_add", "S_ATK_INC_ADD_OUT"), ("default_def_add", "S_DEF_INC_ADD_OUT"), ("default_hp_add", "S_HP_INC_ADD_OUT")):
        if float(c.get(k, 0)) != 0:
            rows.append(f"| {game_word(sid.lower().replace('_inc_add_out', ''), tl)} | {stat_value(sid, c[k])} |")
    if not rows:
        return []
    return [f"## {GL['base'][lang]}", "", f"| {GL['stat'][lang]} | {L['value'][lang]} |", "| --- | --- |"] + rows + [""]


# Home page and the combatant index, generated with the pages so that they list every page.
HOME = {
    "en": {"title": "Chaos Zero Nightmare", "desc": "Chaos Zero Nightmare is a roguelike deck-building RPG by Super Creative, launched globally on 2025-10-22.",
           "caveat": "The mainland China service, run by Tencent from 2026-05-28, gives many combatants other names than the global service.",
           "applies": "Chaos Zero Nightmare, global service", "svc": "Services", "service": "Service", "operator": "Operator", "launch": "Launch", "lang": "Client text",
           "global": "Global", "mainland": "Mainland China", "combatants": "Combatants", "kv": "Chaos Zero Nightmare key visual",
           "idx_title": "Combatants", "idx_desc": "Chaos Zero Nightmare's global service has {n} combatants, released from {a} to {b}.",
           "idx_caveat": "Seasonal combatants do not join the standard rescue pool after their rate-up.", "langs_g": "Korean, English, Japanese, Traditional Chinese", "langs_m": "Simplified Chinese"},
    "zh-TW": {"title": "卡厄思夢境", "desc": "《卡厄思夢境》是 Super Creative 開發的 Roguelike 牌組構築 RPG，2025-10-22 全球上線。",
              "caveat": "騰訊自 2026-05-28 營運的中國大陸國服，許多戰鬥員的名稱與國際服不同。",
              "applies": "《卡厄思夢境》國際服", "svc": "營運服務", "service": "服務", "operator": "營運", "launch": "上線", "lang": "客戶端文字",
              "global": "國際服", "mainland": "中國大陸國服", "combatants": "戰鬥員", "kv": "《卡厄思夢境》主視覺",
              "idx_title": "戰鬥員", "idx_desc": "《卡厄思夢境》國際服有 {n} 名戰鬥員，{a} 至 {b} 推出。",
              "idx_caveat": "賽季戰鬥員在機率提升招募結束後不進入常駐招募卡池。", "langs_g": "韓文、英文、日文、繁體中文", "langs_m": "簡體中文"},
    "zh-CN": {"title": "卡厄思梦境", "desc": "《卡厄思梦境》是 Super Creative 开发的 Roguelike 牌组构筑 RPG，2025-10-22 全球上线。",
              "caveat": "腾讯自 2026-05-28 运营的国服，许多战斗员的名称与国际服不同。",
              "applies": "《卡厄思梦境》国际服", "svc": "运营服务", "service": "服务", "operator": "运营", "launch": "上线", "lang": "客户端文字",
              "global": "国际服", "mainland": "国服", "combatants": "战斗员", "kv": "《卡厄思梦境》主视觉",
              "idx_title": "战斗员", "idx_desc": "《卡厄思梦境》国际服有 {n} 名战斗员，{a} 至 {b} 推出。",
              "idx_caveat": "赛季战斗员在概率提升招募结束后不进入常驻招募卡池。", "langs_g": "韩文、英文、日文、繁体中文", "langs_m": "简体中文"},
    "ja": {"title": "カオスゼロナイトメア", "desc": "『カオスゼロナイトメア』は Super Creative 開発のローグライク・デッキ構築 RPG。2025-10-22 世界同時リリース。",
           "caveat": "2026-05-28 から Tencent が運営する中国本土のサービスでは、多くの戦闘員の名前がグローバル版と異なる。",
           "applies": "『カオスゼロナイトメア』グローバル版", "svc": "サービス", "service": "サービス", "operator": "運営", "launch": "リリース", "lang": "クライアントの言語",
           "global": "グローバル", "mainland": "中国本土", "combatants": "戦闘員", "kv": "『カオスゼロナイトメア』キービジュアル",
           "idx_title": "戦闘員", "idx_desc": "『カオスゼロナイトメア』グローバル版の戦闘員は {n} 人、{a}〜{b} に実装。",
           "idx_caveat": "シーズン戦闘員はピックアップ後に恒常の救出プールに入らない。", "langs_g": "韓国語、英語、日本語、繁体字中国語", "langs_m": "簡体字中国語"},
    "ko": {"title": "카오스 제로 나이트메어", "desc": "《카오스 제로 나이트메어》는 Super Creative가 개발하고 Smilegate가 서비스하는 로그라이크 덱빌딩 RPG로, 2025-10-22 글로벌 출시됐다.",
           "caveat": "2026-05-28부터 Tencent가 운영하는 중국 본토 서비스에서는 많은 전투원의 이름이 글로벌 서비스와 다르다.",
           "applies": "《카오스 제로 나이트메어》 글로벌 서비스", "svc": "서비스", "service": "서비스", "operator": "운영", "launch": "출시", "lang": "클라이언트 언어",
           "global": "글로벌", "mainland": "중국 본토", "combatants": "전투원", "kv": "《카오스 제로 나이트메어》 키 비주얼",
           "idx_title": "전투원", "idx_desc": "《카오스 제로 나이트메어》 글로벌 서비스의 전투원은 {n}명이며 {a}~{b}에 출시됐다.",
           "idx_caveat": "시즌 전투원은 픽업이 끝난 뒤 상시 구출 풀에 들어가지 않는다.", "langs_g": "한국어, 영어, 일본어, 중국어 번체", "langs_m": "중국어 간체"},
}
LAUNCH = {"title": "Chaos Zero Nightmare officially launches today!", "url": "https://page.onstove.com/chaoszeronightmare/en/view/11126001"}
CN_LAUNCH = {"title": "17173: 腾讯代理《卡厄思梦境》官宣定档5月28日", "url": "https://news.17173.com/content/05052026/000021623.shtml"}


def combatant_rows(lang, tl, prefix):
    rows = []
    for cid, rel in RELEASED.items():
        names = names_of(cid)
        f = facts(cid, lang, tl)
        nm = names[lang] or names["en"]
        cells = [f"[{nm}]({prefix}/combatants/{rel['slug']}/)", L["star"][lang].format(n=f["stars"])]
        if tl:
            cells += [f["class"], f["attr"]]
        cells.append(rel.get("date") or "")
        rows.append("| " + " | ".join(cells) + " |")
    head = [L["name"][lang], L["rarity"][lang]] + ([L["class"][lang], L["attribute"][lang]] if tl else []) + [L["released"][lang]]
    return ["| " + " | ".join(head) + " |", "|" + " --- |" * len(head)] + rows


def page_title(path):
    """The title in a written page's frontmatter."""
    m = re.search(r'^title: (".*")$', path.read_text(), re.M)
    return json.loads(m.group(1))


def home(lang):
    folder, tl = LANGS[lang]
    h = HOME[lang]
    prefix = f"/{folder}" if folder else ""
    others = [HOME[x]["title"] for x in HOME] + ["CZN", "卡厄斯夢境"]
    others = list(dict.fromkeys(o for o in others if o != h["title"]))
    fm = ["---", f"title: {yaml_str(h['title'])}", f"description: {yaml_str(h['desc'])}", f"appliesTo: {yaml_str(h['applies'])}",
          f"caveat: {yaml_str(h['caveat'])}", f"lastVerified: {TODAY}", "aliases:"] + [f"  - {yaml_str(o)}" for o in others]
    fm += ["art:", f"  - title: {yaml_str(ART['page']['title'])}", f"    url: {ART['page']['url']}",
           "  - title: \"Image file\"", f"    url: {ART['key_visual']}"]
    fm += ["sources:", f"  - title: {yaml_str(LAUNCH['title'])}", f"    url: {LAUNCH['url']}",
           f"  - title: {yaml_str(CN_LAUNCH['title'])}", f"    url: {CN_LAUNCH['url']}",
           "  - title: \"Official site\"", "    url: https://chaoszeronightmare.onstove.com/", "---", ""]
    trauma = DOCS / folder / "trauma-code" / "index.md"
    trauma_rows = []
    if trauma.exists():
        order = json.loads((ROOT / "src/trauma-code.json").read_text())
        links = []
        for slug in order:
            name = page_title(DOCS / folder / "combatants" / (slug + ".md"))
            links.append(f"[{name}]({prefix}/trauma-code/{slug}/)")
        trauma_rows.append(f"| [{page_title(trauma)}]({prefix}/trauma-code/) | {' · '.join(links)} |")
    body = [f"![{h['kv']}](/art/key-visual.webp)", "", f"## {h['svc']}", "", f"| {h['service']} | {h['operator']} | {h['launch']} |", "| --- | --- | --- |",
            f"| {h['global']} | Smilegate | 2025-10-22 |", f"| {h['mainland']} | Tencent | 2026-05-28 |", "",
            f"## {SEC['title'][lang]}", "", f"| {SEC['section'][lang]} | {SEC['count'][lang]} |", "| --- | --- |",
            f"| [{h['combatants']}]({prefix}/combatants/) | {SEC['n_comb'][lang].format(n=len(RELEASED), a=min(r['date'] for r in RELEASED.values()), b=max(r['date'] for r in RELEASED.values()))} |",
            *trauma_rows,
            f"| [{PL['idx_title'][lang]}]({prefix}/partners/) | {SEC['n_part'][lang].format(n=len(PARTNERS))} |", ""]
    # Each Chaos area links its enemies, so every enemy is two links from home.
    base = DOCS / folder if folder else DOCS
    for sec, order in (("enemies", "enemies.json"), ("systems", "systems.json"), ("updates", "updates.json")):
        idx = base / sec / "index.md"
        if not idx.exists():
            continue
        body += [f"## {page_title(idx)}", "", f"- [{page_title(idx)}]({prefix}/{sec}/)"]
        subs = json.loads((ROOT / "src" / order).read_text())
        if sec == "enemies":
            subs = subs["areas"]
        # System topic indexes link their detail pages. Keep the full list in the sidebar.
        if sec == "systems":
            topics = {p.stem.removeprefix("system_") for p in Path(__file__).parent.glob("system_*.py")}
            subs = [s for s in subs if not any(s.startswith(topic + "-") for topic in topics)]
        if sec == "updates":
            subs = subs[::-1]
        body += [f"- [{page_title(base / sec / (s_ + '.md'))}]({prefix}/{sec}/{s_}/)" for s_ in subs if (base / sec / (s_ + ".md")).exists()]
        body += [""]
    story = base / "story" / "index.md"
    if story.exists():
        body += [f"## {page_title(story)}", "", f"- [{page_title(story)}]({prefix}/story/)", ""]
    # The community section, once pipeline/build_community.py has written its index.
    if (DOCS / "community" / "index.md").exists():
        body += [f"## {SEC['community'][lang]}", "", f"- [{SEC['community'][lang]}]({prefix}/community/)", ""]
    return "\n".join(fm + body)


SEC = {
    "title": {"en": "Combatants and partners", "zh-TW": "戰鬥員與夥伴", "zh-CN": "战斗员与伙伴", "ja": "戦闘員とパートナー", "ko": "전투원과 파트너"},
    "section": {"en": "Kind", "zh-TW": "類別", "zh-CN": "类别", "ja": "種類", "ko": "종류"},
    "count": {"en": "Global service", "zh-TW": "國際服", "zh-CN": "国际服", "ja": "グローバル版", "ko": "글로벌 서비스"},
    "n_comb": {"en": "{n} combatants, released {a} to {b}", "zh-TW": "{n} 名戰鬥員，{a} 至 {b} 推出", "zh-CN": "{n} 名战斗员，{a} 至 {b} 推出",
               "ja": "戦闘員 {n} 人（{a}〜{b} 実装）", "ko": "전투원 {n}명, {a}~{b} 출시"},
    "community": {"en": "Community guides", "zh-TW": "社群攻略", "zh-CN": "社群攻略", "ja": "コミュニティ攻略", "ko": "커뮤니티 공략"},
    "n_part": {"en": "{n} partners", "zh-TW": "{n} 名夥伴", "zh-CN": "{n} 名伙伴", "ja": "パートナー {n} 人", "ko": "파트너 {n}명"},
}


def index(lang):
    folder, tl = LANGS[lang]
    h = HOME[lang]
    prefix = f"/{folder}" if folder else ""
    dates = [r["date"] for r in RELEASED.values()]
    fm = ["---", f"title: {yaml_str(h['idx_title'])}", f"description: {yaml_str(h['idx_desc'].format(n=len(RELEASED), a=min(dates), b=max(dates)))}", f"appliesTo: {yaml_str(h['applies'])}",
          f"caveat: {yaml_str(h['idx_caveat'])}", f"lastVerified: {TODAY}", "sources:"]
    srcs = [r["notice"] for r in RELEASED.values() if r.get("notice")] + [{"title": f"Client data build {PINS['build_number']}: char_base, char_combatant", "url": PINS["host"] + PINS["build"] + "/main/manifest.ssra.zst"}]
    for s in srcs:
        fm += [f"  - title: {yaml_str(s['title'])}", f"    url: {s['url']}"]
    fm += ["---", ""]
    return "\n".join(fm + combatant_rows(lang, tl, prefix) + [""])


def main_home():
    for lang, (folder, _) in LANGS.items():
        d = DOCS / folder if folder else DOCS
        (d / "index.md").write_text(home(lang))
        (d / "combatants" / "index.md").write_text(index(lang))


# Partners: one page per partner of records/partners.json, and their index.
PARTNERS = json.loads((ROOT / "records" / "partners.json").read_text())["partners"]
pbase = T.rows("partner_base@char_base.db")
pchar = T.rows("partner_base@char_partner.db")
ppassive = T.rows("partner_passive*@partner_passive.db")
classes = T.rows("base_class_define@base_class_define.db")
PL = {
    "support": {"en": "Support class", "zh-TW": "支援職業", "zh-CN": "支援职业", "ja": "サポートクラス", "ko": "지원 클래스"},
    "ego": {"zh-CN": "自我意识技能"},
    "passive": {"zh-CN": "被动技能"},
    "extra": {"zh-CN": "{0}追加效果"},
    "level": {"zh-CN": "等级"},
    "effect": {"en": "Effect", "zh-TW": "效果", "zh-CN": "效果", "ja": "効果", "ko": "효과"},
    "idx_title": {"en": "Partners", "zh-TW": "夥伴", "zh-CN": "伙伴", "ja": "パートナー", "ko": "파트너"},
    "idx_desc": {"en": "Chaos Zero Nightmare's global service has {n} partners, {k} of them 5-star.",
                 "zh-TW": "《卡厄思夢境》國際服有 {n} 名夥伴，其中 {k} 名是 5 星。",
                 "zh-CN": "《卡厄思梦境》国际服有 {n} 名伙伴，其中 {k} 名是 5 星。",
                 "ja": "『カオスゼロナイトメア』グローバル版のパートナーは {n} 人で、うち ★5 は {k} 人。",
                 "ko": "《카오스 제로 나이트메어》 글로벌 서비스의 파트너는 {n}명이며 그중 5성은 {k}명이다."},
    "idx_caveat": {"en": "Seasonal partners do not join the standard partner rescue pool after their rate-up.",
                   "zh-TW": "賽季夥伴在機率提升招募結束後不進入常駐夥伴招募卡池。",
                   "zh-CN": "赛季伙伴在概率提升招募结束后不进入常驻伙伴招募卡池。",
                   "ja": "シーズンパートナーはピックアップ後に恒常のパートナー救出プールに入らない。",
                   "ko": "시즌 파트너는 픽업이 끝난 뒤 상시 파트너 구출 풀에 들어가지 않는다."},
    "date": {"en": "Rate-up", "zh-TW": "機率提升", "zh-CN": "概率提升", "ja": "ピックアップ", "ko": "픽업"},
}
PKIND = {
    "launch": {"en": "launch rate-up", "zh-TW": "上線時的機率提升", "zh-CN": "上线时的概率提升", "ja": "リリース時のピックアップ", "ko": "출시 시점 픽업"},
    "rate-up": {"en": "rate-up, then the standard pool", "zh-TW": "機率提升招募後進入常駐卡池", "zh-CN": "概率提升招募后进入常驻卡池", "ja": "ピックアップ後に恒常プール", "ko": "픽업 후 상시 풀"},
    "seasonal": {"en": "seasonal partner, outside the standard pool", "zh-TW": "賽季夥伴，不進入常駐卡池", "zh-CN": "赛季伙伴，不进入常驻卡池", "ja": "シーズンパートナー、恒常プール外", "ko": "시즌 파트너, 상시 풀 제외"},
}


def clean(s):
    """A text the client gives with its values written in: marks dropped, keywords kept as words."""
    if s is None:
        return None
    s = re.sub(r"\$([^$#]+)#\d+\$", r"$\1$", s)  # $Premonition#1$: a keyword's variant (gametext.render)
    if "#" in s or "{" in s:
        return None
    s = re.sub(r"<br\s*/?>", "\n", s)
    s = re.sub(r"</?[a-z_]*(=[^>]*)?>|<#[0-9a-f]+>|</>|\[/?n?c?fc\]", "", s)
    s = re.sub(r"\$([^$]+)\$", r"\1", s)
    s = re.sub(r"\^([^^]+)\^", r"\1", s)
    return [ln.strip() for ln in s.split("\n") if ln.strip()]


def pnames(pid):
    b = pbase[pid]
    return {lang: (T.text(tl).get(b["name"]) if tl else (BW["partners"].get(pid) or {}).get("name")) for lang, (_, tl) in LANGS.items()}


def pfacts(pid, tl):
    tx = T.text(tl or "en")
    b, c = pbase[pid], pchar[pid]
    cls = tx.get(classes[c["passive_condition_link_base_class_define_id"]]["class_name"])
    if tl is None:
        cls = (BW["partners"].get(pid) or {}).get("char_class") or CN_WORDS["class"].get(c["passive_condition_link_base_class_define_id"]) or cls
    fac, sub = tx.get(b["link_faction_id"]), tx.get(b.get("link_sub_faction_id", ""))
    if tl is None:
        bw = BW["partners"].get(pid) or {}
        fac, sub = bw.get("faction"), bw.get("sub_faction")
        if not bw:
            fac = CN_WORDS["faction"].get(b["link_faction_id"])
            sub = CN_WORDS["sub_faction"].get(b.get("link_sub_faction_id"))
    return {"stars": RARITY_STARS.get(b["rarity"]), "class": cls, "faction": fac, "sub": sub}


def passive_rows(pid, n, tl):
    rows = sorted((r for r in ppassive.values() if r["group"] == pchar[pid]["link_partner_passive_group"] and r["class"] == str(n)), key=lambda r: int(r["level"]))
    out = []
    for r in rows:
        if tl:
            t = clean(T.text(tl).get(r["outgame_description"]))
        else:  # the mainland text, where its percentages match the global text
            raw = (BW["partners"].get(pid) or {}).get(f"c{n}_lv{r['level']}")
            try:
                t = W.lines(raw) if raw else None
            except W.Unknown:
                t = None
            glob = clean(T.text("en").get(r["outgame_description"]))
            t = t if t and same_values(t, glob) else None
        out.append((r["level"], t))
    return out


def partner_page(pid, lang):
    folder, tl = LANGS[lang]
    rel = PARTNERS[pid]
    names = pnames(pid)
    name = names[lang] or names["en"]
    f = pfacts(pid, tl)
    star = L["star"][lang].format(n=f["stars"])
    cls = f["class"]
    desc = {
        "en": f"{name} is a {star} partner whose support class is {cls}.",
        "zh-TW": f"{name}是支援職業為{cls}的{f['stars']}星夥伴。",
        "zh-CN": f"{name}是支援职业为{cls}的{f['stars']}星伙伴。",
        "ja": f"{name}はサポートクラスが{cls}の★{f['stars']}パートナー。",
        "ko": f"{name}{ko_topic(name)} 지원 클래스가 {cls}인 {f['stars']}성 파트너다.",
    }[lang]
    applies = {
        "en": f"Chaos Zero Nightmare, global service; global client data build {PINS['build_number']}",
        "zh-TW": f"《卡厄思夢境》國際服；客戶端資料 build {PINS['build_number']}",
        "zh-CN": f"《卡厄思梦境》国际服；客户端数据 build {PINS['build_number']}",
        "ja": f"『カオスゼロナイトメア』グローバル版、クライアントデータ build {PINS['build_number']}",
        "ko": f"《카오스 제로 나이트메어》 글로벌 서비스, 클라이언트 데이터 build {PINS['build_number']}",
    }[lang]
    extra_label = (T.text(tl).get("outgame_supporter_passive_condition_job") or "").replace("{0}", cls) if tl else ""
    caveat = {
        "en": f"{extra_label} applies only while the assigned combatant is a {cls}.",
        "zh-TW": f"{extra_label}只在負責戰鬥員是{cls}時生效。",
        "zh-CN": f"{PL['extra']['zh-CN'].replace('{0}', cls)}只在负责战斗员是{cls}时生效。",
        "ja": f"{extra_label}は、担当戦闘員が{cls}のときだけ有効。",
        "ko": f"{extra_label}는 담당 전투원이 {cls}일 때만 적용된다.",
    }[lang]
    aliases = list(dict.fromkeys(n for n in names.values() if n and n != name))
    srcs = []
    if rel.get("notice"):
        srcs.append(rel["notice"])
    if pid in BW["partners"]:
        srcs.append({"title": f"卡厄思梦境 BWIKI：{BW['partners'][pid]['name']}（CC BY-NC-SA 3.0）", "url": bw_url(BW["partners"][pid]["page"])})
    srcs += [{"title": f"Client data build {PINS['build_number']}: char_base, char_partner, card, partner_passive tables", "url": PINS["host"] + PINS["build"] + "/main/manifest.ssra.zst"},
             {"title": f"Client data build {PINS['build_number']}: {PARTNER_GROWTH_TABLES} tables", "url": PINS["host"] + PINS["build"] + "/main/manifest.ssra.zst"},
             {"title": f"Client data build {PINS['build_number']}: text/{tl or 'en'}/text.db", "url": PINS["host"] + PINS["build"] + "/main/manifest.ssra.zst"}]
    fm = ["---", f"title: {yaml_str(name)}", f"description: {yaml_str(desc)}", f"appliesTo: {yaml_str(applies)}",
          f"caveat: {yaml_str(caveat)}", f"lastVerified: {TODAY}"]
    if aliases:
        fm += ["aliases:"] + [f"  - {yaml_str(a)}" for a in aliases]
    fm += ["sources:"]
    for s_ in srcs:
        fm += [f"  - title: {yaml_str(s_['title'])}", f"    url: {s_['url']}"]
    fm += ["---", ""]
    tx = T.text(tl) if tl else None
    g = (lambda k: tx.get(k)) if tl else None
    body = [f"## {L['profile'][lang]}", "", f"| {L['item'][lang]} | {L['value'][lang]} |", "| --- | --- |", f"| {L['rarity'][lang]} | {star} |",
            f"| {PL['support'][lang]} | {cls} |"]
    if f["faction"]:
        body += [f"| {L['faction'][lang]} | {f['faction']}" + (f" ({f['sub']})" if f['sub'] else "") + " |"]
    if rel.get("date"):
        body += [f"| {PL['date'][lang]} | {rel['date']} ({PKIND[rel['kind']][lang]}) |"]
    body += profile_rows(SINFO.get(pchar[pid].get("link_supporter_info_id")), lang, tl)
    body += [""] + partner_stats(pid, lang, tl)
    body += [f"## {g('ui_supporter_info_active_skill') if tl else PL['ego']['zh-CN']}", ""] + card_block(pchar[pid]["link_card_id"], lang, tl, level=3)
    body += [f"## {g('ui_supporter_info_passive_skill') if tl else PL['passive']['zh-CN']}", ""]
    pname = T.text(tl or "en").get(f"partner_passive@name@{pid}") or name
    lv = g("level") if tl else PL["level"]["zh-CN"]
    extra = (g("outgame_supporter_passive_condition_job") if tl else PL["extra"]["zh-CN"]).replace("{0}", cls)
    for n, head in ((1, pname), (2, extra)):
        rows = passive_rows(pid, n, tl)
        body += [f"### {head}", ""]
        if rows and all(t for _, t in rows):
            body += [f"| {lv} | {PL['effect'][lang]} |", "| --- | --- |"]
            body += [f"| {l} | {md_escape(' / '.join(t)).replace('|', '／')} |" for l, t in rows]
            body += [""]
    body += exploration_section(pid, lang, tl)
    body += [f"## {L['names'][lang]}", "", f"| {L['language'][lang]} | {L['name'][lang]} |", "| --- | --- |"]
    for l2 in LANGS:
        if names[l2]:
            body.append(f"| {LANG_NAMES[l2]} | {names[l2]} |")
    body.append("")
    return "\n".join(fm + body)


def partner_rows(lang, tl, prefix):
    head = [L["name"][lang], L["rarity"][lang], PL["support"][lang], PL["date"][lang]]
    rows = ["| " + " | ".join(head) + " |", "|" + " --- |" * len(head)]
    for pid, rel in sorted(PARTNERS.items(), key=lambda x: (-(RARITY_STARS.get(pbase[x[0]]["rarity"]) or 0), (pnames(x[0])["en"] or ""))):
        n = pnames(pid)
        f = pfacts(pid, tl)
        rows.append(f"| [{n[lang] or n['en']}]({prefix}/partners/{rel['slug']}/) | {L['star'][lang].format(n=f['stars'])} | {f['class']} | {rel.get('date') or ''} |")
    return rows


def partner_index(lang):
    folder, tl = LANGS[lang]
    prefix = f"/{folder}" if folder else ""
    k = sum(1 for pid in PARTNERS if RARITY_STARS.get(pbase[pid]["rarity"]) == 5)
    fm = ["---", f"title: {yaml_str(PL['idx_title'][lang])}", f"description: {yaml_str(PL['idx_desc'][lang].format(n=len(PARTNERS), k=k))}", f"appliesTo: {yaml_str(HOME[lang]['applies'])}",
          f"caveat: {yaml_str(PL['idx_caveat'][lang])}", f"lastVerified: {TODAY}", "sources:"]
    seen = []
    for r in PARTNERS.values():
        if r.get("notice") and r["notice"]["url"] not in [x["url"] for x in seen]:
            seen.append(r["notice"])
    seen.append({"title": f"Client data build {PINS['build_number']}: char_base, char_partner", "url": PINS["host"] + PINS["build"] + "/main/manifest.ssra.zst"})
    for s_ in seen:
        fm += [f"  - title: {yaml_str(s_['title'])}", f"    url: {s_['url']}"]
    fm += ["---", ""]
    return "\n".join(fm + partner_rows(lang, tl, prefix) + [""])


def main_partners():
    for pid, rel in PARTNERS.items():
        for lang, (folder, _) in LANGS.items():
            d = (DOCS / folder if folder else DOCS) / "partners"
            d.mkdir(parents=True, exist_ok=True)
            (d / f"{rel['slug']}.md").write_text(partner_page(pid, lang))
            (d / "index.md").write_text(partner_index(lang))
    print("wrote", len(PARTNERS), "partners x", len(LANGS))


def main_sidebar():
    """src/sidebar.json: the pages of each sidebar group in order, newest first (astro.config.mjs)."""
    comb = sorted(RELEASED.values(), key=lambda r: (r["date"], r["slug"]), reverse=True)
    comb = sorted(comb, key=lambda r: r["date"], reverse=True)
    part = sorted(PARTNERS.items(), key=lambda x: (x[1].get("date") or "", RARITY_STARS.get(pbase[x[0]]["rarity"]) or 0), reverse=True)
    out = {"combatants": [r["slug"] for r in comb], "partners": [r["slug"] for _, r in part]}
    (ROOT / "src" / "sidebar.json").write_text(json.dumps(out, indent=1) + "\n")


if __name__ == "__main__":
    main()
    main_partners()
    main_home()
    main_sidebar()
