"""Write the community section (社群攻略, /community/) from records/community/: one guide page per
combatant that a guide is about, and the section index, in en, zh-tw, zh-cn, ja and ko.

  python3 -I pipeline/build_community.py                   # every page of the section
  python3 -I pipeline/build_community.py --records DIR     # the same from DIR/sources.json and DIR/claims.json
  python3 -I pipeline/build_community.py --check FILE      # one guide's claims file; writes nothing

Run pipeline/community_terms.py first: every placeholder of a claim ({com:id}, {par:id},
{card:id}, {ep:id}, {relic:id}, {set:id}) resolves against cache/community/terms.json in the
page's language, or the build stops. An Epiphany shows as "<card> <Epiphany label> <n>", the label
as the global client writes it (tooltip@title@talent_spark). In Korean, a particle right after a
placeholder (은/는, 이/가, 을/를, 과/와, 으로/로) is set to fit the name it becomes.

The claims carry no zh-cn text: a zh-cn sentence is the zh-tw sentence converted by OpenCC tw2s
with its placeholders kept, which then resolve to the mainland names (a term with no mainland name
shows its English name). Without the opencc module the script runs itself again under
`uv run --with opencc-python-reimplemented`.

Each combatant shows only the guides of the newest season (S1..S5) that covers it, on whichever
server; older claims stay in the records (../COMMUNITY.md). h2 sections follow the topic order of
claims.json `_about`; in a section, each source's claims sit in tables headed by its creator's
name, linked to the video the first time the section names it. Pages and rows follow
records/released.json and the second of the video, never a rank. With no guide, the section has no
page. Also writes src/community-guides.json, the guide pages for the sidebar (astro.config.mjs).
"""

import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_claims  # noqa: E402
import tables as T  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
DOCS = ROOT / "src" / "content" / "docs"
REC = ROOT / "records" / "community"
TERMS = ROOT / "cache" / "community" / "terms.json"
SNAP = ROOT / "records" / "community-terms.json"
RELEASED = json.loads((ROOT / "records" / "released.json").read_text())["combatants"]
PARTNERS = json.loads((ROOT / "records" / "partners.json").read_text())["partners"]

# Page language -> folder, the claims' language key, the terms' language key.
LANGS = ("en", "zh-tw", "zh-cn", "ja", "ko")
PREFIX = {"en": "", "zh-tw": "zh-tw/", "zh-cn": "zh-cn/", "ja": "ja/", "ko": "ko/"}
TERM_LANG = {"en": "en", "zh-tw": "zh-TW", "zh-cn": "zh-CN", "ja": "ja", "ko": "ko"}
CLIENT = {"en": "en", "zh-tw": "zht", "ja": "ja", "ko": "ko"}
TOPICS = check_claims.TOPICS  # h2 order
PH = check_claims.PH
# The longest answer line per language (src/lib/site.mjs LOCALES).
DESC_MAX = {"en": 110, "zh-tw": 70, "zh-cn": 70, "ja": 70, "ko": 90}
# Taiwan wording -> mainland wording, before the character conversion.
VOC = [("機率", "概率"), ("伺服器", "服务器"), ("影片", "视频")]

T_ = {
    "en": dict(
        section="Community guides", combatants="Combatants", sources="Guide videos",
        creator="Creator", video="Guide", published="Published", where="Server and season", subject="Combatant",
        item="Item", members="Members", note="Note", tip="Tip", reason="Reason", or_=" or ", sep=", ",
        cn="mainland China service",global_="global service", epiphany="Epiphany",
        title="{name} guide",
        desc="Advice on {name} by {creators} for the {where}.",
        desc_short="{platforms} creators' advice on {name} for the {where}.",
        idx_desc="Chaos Zero Nightmare player guides: advice on {n} combatant{s} from {v} guide video{vs} on {platforms}.",
        applies="Chaos Zero Nightmare, {where}; guides by {creators} ({platforms}, published {dates})",
        src_title="{title} ({platform}, {creator}, {date})",
        caveat="Every figure and rating is the creator's own, for the season and server the creator played.",
        idx_caveat="Every recommendation is a named creator's, for the season and server that creator played, not game data.",
        dates=("{a}", "{a} to {b}"),
        role="Role and rating", deck="Deck and Epiphanies", gear="Equipment", fragments="Memory fragments",
        potential="Potential", partners="Partners", teams="Teams", pulls="Pulls", play="Card play"),
    "zh-tw": dict(
        section="社群攻略", combatants="戰鬥員", sources="攻略影片",
        creator="創作者", video="攻略", published="發布日期", where="伺服器與賽季", subject="戰鬥員",
        item="項目", members="成員", note="備註", tip="技巧", reason="理由", or_="或", sep="、",
        cn="國服",global_="國際服", epiphany=None,
        title="{name}攻略",
        desc="{creators}對{name}的建議（{where}）。",
        desc_short="{platforms} 創作者對{name}的建議（{where}）。",
        idx_desc="《卡厄思夢境》玩家攻略：{platforms} 上 {v} 部攻略影片對 {n} 名戰鬥員的建議。",
        applies="《卡厄思夢境》{where}；{creators}的攻略（{platforms}，{dates} 發布）",
        src_title="{title}（{platform}，{creator}，{date}）",
        caveat="每項數字與評價都是創作者對其所玩賽季與伺服器的看法。",
        idx_caveat="每項建議都是具名創作者對其所玩賽季與伺服器的推薦，不是遊戲資料。",
        dates=("{a}", "{a} 至 {b}"),
        role="定位與評價", deck="牌組與靈光一閃", gear="裝備", fragments="記憶碎片",
        potential="潛力", partners="夥伴", teams="配隊", pulls="招募", play="出牌"),
    "zh-cn": dict(
        section="社群攻略", combatants="战斗员", sources="攻略视频",
        creator="创作者", video="攻略", published="发布日期", where="服务器与赛季", subject="战斗员",
        item="项目", members="成员", note="备注", tip="技巧", reason="理由", or_="或", sep="、",
        cn="国服",global_="国际服", epiphany="灵光一闪",
        title="{name}攻略",
        desc="{creators}对{name}的建议（{where}）。",
        desc_short="{platforms} 创作者对{name}的建议（{where}）。",
        idx_desc="《卡厄思梦境》玩家攻略：{platforms} 上 {v} 部攻略视频对 {n} 名战斗员的建议。",
        applies="《卡厄思梦境》{where}；{creators}的攻略（{platforms}，{dates} 发布）",
        src_title="{title}（{platform}，{creator}，{date}）",
        caveat="每项数字与评价都是创作者对其所玩赛季与服务器的看法。",
        idx_caveat="每项建议都是具名创作者对其所玩赛季与服务器的推荐，不是游戏数据。",
        dates=("{a}", "{a} 至 {b}"),
        role="定位与评价", deck="牌组与灵光一闪", gear="装备", fragments="记忆碎片",
        potential="潜力", partners="伙伴", teams="配队", pulls="招募", play="出牌"),
    "ja": dict(
        section="コミュニティ攻略", combatants="戦闘員", sources="攻略動画",
        creator="投稿者", video="攻略", published="投稿日", where="サーバーとシーズン", subject="戦闘員",
        item="項目", members="メンバー", note="注記", tip="コツ", reason="理由", or_="または", sep="、",
        cn="中国本土サービス",global_="グローバル版", epiphany=None,
        title="{name}攻略",
        desc="{creators}による{name}への助言（{where}）。",
        desc_short="{platforms}の投稿者による{name}への助言（{where}）。",
        idx_desc="『カオスゼロナイトメア』のプレイヤー攻略：{platforms}の攻略動画 {v} 本による戦闘員 {n} 人への助言。",
        applies="『カオスゼロナイトメア』{where}；{creators}の攻略（{platforms}、{dates} 投稿）",
        src_title="{title}（{platform}、{creator}、{date}）",
        caveat="どの数値と評価も、投稿者がプレイしたシーズンとサーバーについて示したものである。",
        idx_caveat="どの推奨も、名前のある投稿者がプレイしたシーズンとサーバーでの推奨であり、ゲームデータではない。",
        dates=("{a}", "{a}〜{b}"),
        role="役割と評価", deck="デッキとヒラメキ", gear="装備", fragments="記憶の欠片",
        potential="潜在力", partners="パートナー", teams="編成", pulls="救出", play="カードの使い方"),
    "ko": dict(
        section="커뮤니티 공략", combatants="전투원", sources="공략 영상",
        creator="제작자", video="공략", published="게시일", where="서버와 시즌", subject="전투원",
        item="항목", members="멤버", note="비고", tip="팁", reason="이유", or_=" 또는 ", sep=", ",
        cn="중국 본토 서비스",global_="글로벌 서비스", epiphany=None,
        title="{name} 공략",
        desc="{creators}의 {name} 조언({where}).",
        desc_short="{platforms} 제작자의 {name} 조언({where}).",
        idx_desc="《카오스 제로 나이트메어》 플레이어 공략: {platforms} 공략 영상 {v}편이 전투원 {n}명에게 준 조언.",
        applies="《카오스 제로 나이트메어》 {where}; {creators}의 공략({platforms}, {dates} 게시)",
        src_title="{title} ({platform}, {creator}, {date})",
        caveat="모든 수치와 평가는 제작자가 자신이 플레이한 시즌과 서버를 기준으로 낸 것이다.",
        idx_caveat="모든 추천은 이름이 밝혀진 제작자가 자신이 플레이한 시즌과 서버에서 한 추천이며 게임 데이터가 아니다.",
        dates=("{a}", "{a}~{b}"),
        role="역할과 평가", deck="덱과 번뜩임", gear="장비", fragments="기억의 조각",
        potential="잠재력", partners="파트너", teams="파티", pulls="구출", play="카드 운용"),
}
# Words of a guide page's description, for the sections (h2) the page has.
TOPIC_WORD = {
    "en": {"role": "role", "deck": "deck", "gear": "equipment", "fragments": "memory fragments", "potential": "potential",
           "partners": "partners", "teams": "teams", "pulls": "pulls", "play": "card play"},
    "zh-tw": {"role": "定位", "deck": "牌組", "gear": "裝備", "fragments": "記憶碎片", "potential": "潛力",
              "partners": "夥伴", "teams": "配隊", "pulls": "招募", "play": "出牌"},
    "zh-cn": {"role": "定位", "deck": "牌组", "gear": "装备", "fragments": "记忆碎片", "potential": "潜力",
              "partners": "伙伴", "teams": "配队", "pulls": "招募", "play": "出牌"},
    "ja": {"role": "役割", "deck": "デッキ", "gear": "装備", "fragments": "記憶の欠片", "potential": "潜在力",
           "partners": "パートナー", "teams": "編成", "pulls": "救出", "play": "カードの使い方"},
    "ko": {"role": "역할", "deck": "덱", "gear": "장비", "fragments": "기억의 조각", "potential": "잠재력",
           "partners": "파트너", "teams": "파티", "pulls": "구출", "play": "카드 운용"},
}
INDEX_ALIASES = ["CZN guides", "卡厄思夢境攻略", "卡厄思梦境攻略", "カオスゼロナイトメア攻略", "카오스 제로 나이트메어 공략"]
KO_JOSA = {p: pair for pair in (("은", "는"), ("이", "가"), ("을", "를"), ("과", "와")) for p in pair}


def die(msg):
    raise SystemExit(f"build_community: {msg}")


def yaml_str(s):
    return json.dumps(s, ensure_ascii=False)


def table(head, rows):
    out = ["| " + " | ".join(head) + " |", "| " + " | ".join("---" for _ in head) + " |"]
    out += ["| " + " | ".join(str(x).replace("|", "／").replace("\n", " ") for x in r) + " |" for r in rows]
    return "\n".join(out) + "\n"


def season_no(v):
    m = re.fullmatch(r"S(\d+)", str(v))
    if not m:
        die(f"version {v!r} is not a season such as S5")
    return int(m.group(1))


# Global seasons by the date each opened (update notices). A mainland video whose season nothing names
# is ordered as the global season open on its publication date, which its content cannot be newer than.
GLOBAL_OPENED = ["2025-11-12", "2026-02-04", "2026-04-29", "2026-07-29", "2026-09-30"]


def rank(src):
    """The season number a source is ordered by; version "unknown" is allowed for the mainland service only."""
    if src["version"] == "unknown" and src["server"] == "cn":
        return sum(1 for d in GLOBAL_OPENED if d <= src["published"])
    return season_no(src["version"])


def where_one(t, s):
    sv = t['cn'] if s['server'] == 'cn' else t['global_']
    return sv if s['version'] == 'unknown' else f"{sv} {s['version']}"


class Names:
    """Every term's name in each page language: from cache/community/terms.json and the client text where
    they are fetched, else from records/community-terms.json, the names the claims use, which a build
    from the caches writes, so that a clone without the caches builds the same pages."""

    def __init__(self):
        self.used = set()
        self.from_cache = TERMS.exists() and T.CACHE.exists()
        if self.from_cache:
            self.terms = json.loads(TERMS.read_text())
            self.ep_label = {lang: T.text(tl).get("tooltip@title@talent_spark") for lang, tl in CLIENT.items()}
        elif SNAP.exists():
            snap = json.loads(SNAP.read_text())
            self.terms, self.ep_label = snap["terms"], snap["ep_label"]
        else:
            die("cache/community/terms.json and records/community-terms.json are missing: run python3 -I pipeline/community_terms.py")
        self.ep_label["zh-cn"] = T_["zh-cn"]["epiphany"]
        for lang, v in self.ep_label.items():
            if not v:
                die(f"no Epiphany label in the {lang} client text")

    def name(self, kind, i, lang):
        t = self.terms.get(f"{kind}:{i}")
        if not t:
            die(f"unknown placeholder {{{kind}:{i}}}")
        self.used.add(f"{kind}:{i}")
        if kind == "ep":
            self.used.add(t.get("owner", ""))
            card = self.terms.get(t.get("owner", ""))
            m = re.search(r"#(\d+)$", t["names"]["en"])
            if not card or not m:
                die(f"Epiphany {i} has no card or number in terms.json")
            n = card["names"].get(TERM_LANG[lang]) or card["names"]["en"]
            return f"{n} {self.ep_label[lang]} {m.group(1)}"
        return t["names"].get(TERM_LANG[lang]) or t["names"]["en"]

    def save(self):
        """records/community-terms.json: the names the claims use, for a build without the caches."""
        if not self.from_cache:
            return
        label = {k: v for k, v in self.ep_label.items() if k != "zh-cn"}
        snap = {"_about": "Client names of the terms the community claims use, written by pipeline/build_community.py from cache/community/terms.json (pipeline/community_terms.py) and the client text, for a build without the caches.",
                "ep_label": label, "terms": {k: self.terms[k] for k in sorted(self.used) if k in self.terms}}
        SNAP.write_text(json.dumps(snap, ensure_ascii=False, indent=1) + "\n")

    def href(self, kind, i, lang):
        """The fact page of a combatant or partner, where it has one."""
        if kind == "com" and i in RELEASED:
            return f"/{PREFIX[lang]}combatants/{RELEASED[i]['slug']}/"
        if kind == "par" and i in PARTNERS:
            return f"/{PREFIX[lang]}partners/{PARTNERS[i]['slug']}/"
        return None


def make_fill(names):
    def fill(text, lang, link=False):
        """Placeholders in a claim's sentence -> names in the page's language."""
        def plain(m):
            return names.name(m.group(1), m.group(2), lang)

        def one(m):
            n = plain(m)
            h = names.href(m.group(1), m.group(2), lang) if link else None
            return f"[{n}]({h})" if h else n

        if lang == "ko":  # a particle right after a name follows the Korean name's last syllable
            def josa(m):
                name, shown, p = plain(m), one(m), m.group(3)
                last = name.replace("\u200b", "").rstrip(")）]」』'\" ")[-1:]
                if not ("가" <= last <= "힣"):
                    return shown + p
                jong = (ord(last) - 0xAC00) % 28
                if p in ("로", "으로"):
                    return shown + ("로" if jong in (0, 8) else "으로")  # 8: ㄹ
                pair = KO_JOSA[p]
                return shown + (pair[0] if jong else pair[1])
            text = re.sub(PH.pattern + r"(은|는|이|가|을|를|과|와|으로|로)(?![가-힣])", josa, text)
        out = PH.sub(one, text)
        if re.search(r"[{}]", out):
            die(f"a brace left in {text!r}")
        return out
    return fill


def load_cc():
    """OpenCC tw2s; without the module, run this script again under uv with it."""
    try:
        from opencc import OpenCC
    except ImportError:
        if os.environ.get("BUILD_COMMUNITY_UV"):
            die("no opencc module even under uv")
        uv = shutil.which("uv")
        if not uv:
            die("needs the opencc module: uv run --with opencc-python-reimplemented python3 pipeline/build_community.py")
        env = {**os.environ, "BUILD_COMMUNITY_UV": "1"}
        r = subprocess.run([uv, "run", "--quiet", "--no-project", "--with", "opencc-python-reimplemented",
                            "python3", "-I", str(Path(__file__).resolve()), *sys.argv[1:]], env=env)
        sys.exit(r.returncode)
    return OpenCC("tw2s")


def add_zh_cn(claims, cc):
    """zh-cn = zh-tw converted to Simplified characters, placeholders kept."""
    def conv(s):
        out = []
        for p in re.split(r"(\{[^{}]*\})", s):
            if PH.fullmatch(p):
                out.append(p)
            else:
                for a, b in VOC:
                    p = p.replace(a, b)
                out.append(cc.convert(p))
        return "".join(out)
    for c in claims:
        for key in ("text", "label", "note"):
            if isinstance(c.get(key), dict) and c[key].get("zh-tw"):
                c[key]["zh-cn"] = conv(c[key]["zh-tw"])


def validate(claims, sources, fill):
    """The checks of pipeline/check_claims.py for every source, then every sentence in every language."""
    terms_ok = set(json.loads(TERMS.read_text())) if TERMS.exists() else set(json.loads(SNAP.read_text())["terms"])
    for s in sources.values():
        for f in check_claims.SOURCE_FIELDS:
            if not s.get(f):
                die(f"source {s.get('id')}: missing {f}")
        if s["server"] not in ("cn", "global"):
            die(f"source {s['id']}: server must be cn or global")
        if str(s["subject"]) not in RELEASED:
            die(f"source {s['id']}: subject {s['subject']} is not a released combatant id")
        rank(s)
    for c in claims:
        if c.get("source") not in sources:
            die(f"unknown source {c.get('source')!r}")
        if c.get("kind") not in check_claims.KINDS:
            die(f"unknown kind {c.get('kind')!r}")
        if c["kind"] != "team" and c.get("topic") not in TOPICS:
            die(f"unknown topic {c.get('topic')!r}")
        if "at" not in c and "reply" not in c:
            die(f"a claim needs at or reply: {json.dumps(c, ensure_ascii=False)[:120]}")
        for kind, i in PH.findall(json.dumps(c, ensure_ascii=False)):
            if f"{kind}:{i}" not in terms_ok:
                die(f"unknown placeholder {{{kind}:{i}}}")
        for key in ("text", "label", "note"):
            if c.get(key):
                for lang in LANGS:
                    if lang == "zh-cn" and "zh-cn" not in c[key]:
                        continue
                    if not c[key].get(lang):
                        die(f"{key}.{lang} missing: {json.dumps(c, ensure_ascii=False)[:120]}")
                    fill(c[key][lang], lang)
        for m in ([c["item"]] if c["kind"] == "pick" else []) + [x for slot in c.get("members") or [] for x in slot]:
            if not PH.fullmatch(m):
                die(f"{m!r} is not one placeholder")
            for lang in LANGS:
                fill(m, lang)


def at(c):
    return (1 if "reply" in c else 0, c.get("at", 0))


def check_one(path):
    """--check FILE: pipeline/check_claims.py, then every sentence resolved in every language."""
    if check_claims.main(path):
        return 1
    d = json.loads(Path(path).read_text())
    fill = make_fill(Names())
    s = d["source"]
    validate(d.get("claims") or [], {s["id"]: s}, fill)
    print(f"{path}: every sentence resolves in {', '.join(l for l in LANGS if l != 'zh-cn')} (zh-cn is written at build)")
    return 0


def creator_links():
    """Bilibili channel addresses of the creators that records/community/watch.json names."""
    w = REC / "watch.json"
    if not w.exists():
        return {}
    data = json.loads(w.read_text())
    return {c["name"]: f"https://space.bilibili.com/{c['mid']}" for c in data.get("bilibili", {}).get("creators", []) if c.get("name") and c.get("mid")}


def main():
    args = sys.argv[1:]
    if args[:1] == ["--check"]:
        if len(args) != 2:
            die("usage: build_community.py --check <file.json>")
        sys.exit(check_one(args[1]))
    rec = REC
    if args[:1] == ["--records"]:
        if len(args) != 2:
            die("usage: build_community.py --records <dir>")
        rec = Path(args[1]).resolve()
    elif args:
        die(f"unknown arguments {args}")

    sources = {s["id"]: s for s in json.loads((rec / "sources.json").read_text())["sources"]}
    path = rec / "claims.json"
    claims = json.loads(path.read_text()).get("claims", []) if path.exists() else []
    claims = [dict(c, **{k: dict(c[k]) for k in ("text", "label", "note") if isinstance(c.get(k), dict)}) for c in claims]

    # Clear what an earlier run wrote, so a page whose guides left the records goes with them.
    for lang in LANGS:
        d = DOCS / PREFIX[lang] / "community"
        if d.exists():
            for f in d.glob("*.md"):
                f.unlink()
            if not any(d.iterdir()):
                d.rmdir()

    names = Names()
    fill = make_fill(names)
    if claims:
        add_zh_cn(claims, load_cc())
    validate(claims, sources, fill)

    order = list(RELEASED)
    subjects = [cid for cid in order if any(sources[c["source"]]["subject"] == cid for c in claims)]
    if not subjects:
        (ROOT / "src" / "community-guides.json").write_text("[]\n")
        print("community: no guide in the records; no page written")
        return

    def newest(cs):
        top = max(rank(sources[c["source"]]) for c in cs)
        return [c for c in cs if rank(sources[c["source"]]) == top]

    shown = {cid: newest([c for c in claims if sources[c["source"]]["subject"] == cid]) for cid in subjects}
    links = creator_links()

    for lang in LANGS:
        t, p = T_[lang], PREFIX[lang]

        def platforms(srcs):
            ps = sorted({s["platform"] for s in srcs})
            return " and ".join(ps) if lang == "en" and len(ps) == 2 else t["sep"].join(ps)

        def where(srcs):
            """Server and season of the sources: `mainland China service S5`."""
            seen = {}
            for s in sorted(srcs, key=lambda s: (s["server"], rank(s))):
                seen.setdefault(where_one(t, s), None)
            return t["sep"].join(seen)

        def applies(srcs):
            dates = sorted(s["published"] for s in srcs)
            one, two = t["dates"]
            return t["applies"].format(
                where=where(srcs), platforms=platforms(srcs),
                creators=t["sep"].join(dict.fromkeys(s["creator"] for s in srcs)),
                dates=one.format(a=dates[0]) if dates[0] == dates[-1] else two.format(a=dates[0], b=dates[-1]))

        def front(title, desc, appl, caveat, srcs, aliases):
            fm = ["---", f"title: {yaml_str(title)}", f"description: {yaml_str(desc)}", "aliases:"]
            fm += [f"  - {yaml_str(a)}" for a in aliases if a != title]
            fm += [f"appliesTo: {yaml_str(appl)}", f"lastVerified: {max(s['read'] for s in srcs)}", f"caveat: {yaml_str(caveat)}", "sources:"]
            for s in srcs:
                fm += [f"  - title: {yaml_str(t['src_title'].format(title=s['title'], platform=s['platform'], creator=s['creator'], date=s['published']))}",
                       f"    url: {s['url']}"]
            return fm + ["---", ""]

        def write(rel, fm, body):
            out = DOCS / p / "community" / rel
            out.parent.mkdir(parents=True, exist_ok=True)
            out.write_text("\n".join(fm + [body.rstrip("\n"), ""]), encoding="utf-8")

        def title_of(cid, lg):
            return T_[lg]["title"].format(name=names.name("com", cid, lg))

        for cid in subjects:
            cs = shown[cid]
            srcs = sorted({c["source"]: sources[c["source"]] for c in cs}.values(), key=lambda s: (s["published"], s["id"]))

            def label(c):
                return t["reason"] if c["kind"] == "reason" else t["tip"]

            def part(key, mine, head):
                out = []
                picks = sorted([c for c in mine if c["kind"] == "pick" and c["topic"] == key], key=at)
                if picks:
                    out.append(table([t["item"], head()], [[fill(c["item"], lang, link=True), fill(c["text"][lang], lang)] for c in picks]))
                tips = sorted([c for c in mine if c["kind"] in ("tip", "reason") and c["topic"] == key], key=at)
                if tips:
                    out.append(table(["", head()], [[label(c), fill(c["text"][lang], lang)] for c in tips]))
                if key == "teams":
                    for tm in sorted([c for c in mine if c["kind"] == "team"], key=at):
                        rows = [[t["members"], " + ".join(t["or_"].join(fill(x, lang, link=True) for x in slot) for slot in tm["members"])]]
                        if tm.get("note"):
                            rows.append([t["note"], fill(tm["note"][lang], lang)])
                        out += [f"### {fill(tm['label'][lang], lang)}", "", table(["", head()], rows)]
                return out

            body, topics = [], []
            for key in TOPICS:
                got = []
                for s in srcs:
                    linked = []

                    def head(s=s, linked=linked):
                        """The creator's name for a table header: a link to the video the first time in a section."""
                        if linked:
                            return s["creator"]
                        linked.append(True)
                        return f"[{s['creator']}]({s['url']})"
                    got += part(key, [c for c in cs if c["source"] == s["id"]], head)
                if got:
                    body += [f"## {t[key]}", ""] + got
                    topics.append(key)
            name = names.name("com", cid, lang)
            desc = t["desc"].format(name=name, platforms=platforms(srcs), where=where(srcs), creators=t["sep"].join(dict.fromkeys(s["creator"] for s in srcs)))
            if len(desc) > DESC_MAX[lang]:
                desc = t["desc_short"].format(name=name, platforms=platforms(srcs), where=where(srcs))
            if len(desc) > DESC_MAX[lang]:
                die(f"{lang} description of {cid} is longer than {DESC_MAX[lang]}: {desc}")
            aliases = list(dict.fromkeys(title_of(cid, lg) for lg in LANGS))
            write(f"{RELEASED[cid]['slug']}.md", front(title_of(cid, lang), desc, applies(srcs), t["caveat"], srcs, aliases), "\n".join(body))

        # ---- index: the guide pages in the order of records/released.json, then the guide videos
        srcs = sorted({c["source"]: sources[c["source"]] for cid in subjects for c in shown[cid]}.values(),
                      key=lambda s: (order.index(str(s["subject"])), s["published"], s["id"]))
        body = [f"## {t['combatants']}", ""] + [f"- [{title_of(cid, lang)}](/{p}community/{RELEASED[cid]['slug']}/)" for cid in subjects] + [""]
        rows = []
        for s in srcs:
            who = f"[{s['creator']}]({links[s['creator']]})" if s["creator"] in links else s["creator"]
            rows.append([who, f"[{s['title']}]({s['url']})", s["published"], where_one(t, s),
                         f"[{names.name('com', str(s['subject']), lang)}](/{p}community/{RELEASED[str(s['subject'])]['slug']}/)"])
        body += [f"## {t['sources']}", "", table([t["creator"], t["video"], t["published"], t["where"], t["subject"]], rows)]
        n, v = len(subjects), len(srcs)
        desc = t["idx_desc"].format(n=n, s="" if n == 1 else "s", v=v, vs="" if v == 1 else "s", platforms=platforms(srcs))
        if len(desc) > DESC_MAX[lang]:
            die(f"{lang} index description is longer than {DESC_MAX[lang]}: {desc}")
        aliases = list(dict.fromkeys([T_[lg]["section"] for lg in LANGS] + INDEX_ALIASES))
        write("index.md", front(t["section"], desc, applies(srcs), t["idx_caveat"], srcs, aliases), "\n".join(body))

    names.save()
    guides = [RELEASED[cid]["slug"] for cid in subjects]
    (ROOT / "src" / "community-guides.json").write_text(json.dumps(guides) + "\n")
    print(f"community: {len(subjects)} guide page(s) and the index in {len(LANGS)} languages, from {len(claims)} claims")


if __name__ == "__main__":
    main()
