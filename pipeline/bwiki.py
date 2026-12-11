"""Read the mainland service's Simplified Chinese names and card text from BWIKI into cache/bwiki/.

  python3 -I pipeline/bwiki.py            fetch what the cache lacks
  python3 -I pipeline/bwiki.py --refresh  fetch everything again

BWIKI (wiki.biligame.com/czn) keys its pages by the client's own ids: a combatant page carries
`combatant_id`, a partner page `partner_id` or `supporter_id`, and each card has a page
`Card:<card id>` whose `name` and `description` are the card's Simplified Chinese name and
text with its values written in. The pages are read through the MediaWiki API, 50 named pages
per request, at least 10 s apart; HTTP 567 is the site's firewall and is retried after 20 s
(SOURCES.md). Nothing here is committed: build_pages.py writes the text into the pages.

Writes cache/bwiki/pages.json: {"read": date, "combatants": {id: {"name", "page", "char_class",
"ego", "faction", "sub_faction"}},
"partners": {id: {"name", "page", "char_class", "faction", "sub_faction",
"c1_lv1".."c2_lv5" (passive text by class and level)}}, "cards": {card id: {"name", "description", "card_category",
"rarity", "sort", "cost", "page"}}, "pieces": {set number: {"name", "set", "desc"}}}: the Memory Fragment
sets of `模块:Piece/data`, keyed by the number of the client's `set_public_<number>`.
"""

import json
import re
import subprocess
import sys
import time
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import tables as T

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "cache" / "bwiki" / "pages.json"
API = "https://wiki.biligame.com/czn/api.php"
WIKI = "https://wiki.biligame.com/czn/"
GAP = 12
_last = [0.0]


def get(params):
    """One API request with plain curl (the firewall refuses urllib and gzip)."""
    for attempt in range(6):
        wait = _last[0] + GAP - time.time()
        if wait > 0:
            time.sleep(wait)
        args = ["curl", "-s", "-G", API, "-w", "\n%{http_code}"]
        for k, v in params.items():
            args += ["--data-urlencode", f"{k}={v}"]
        out = subprocess.run(args, capture_output=True, text=True).stdout
        _last[0] = time.time()
        body, _, code = out.rpartition("\n")
        if code == "200":
            return json.loads(body)
        time.sleep(30 * (attempt + 1))
    raise SystemExit(f"bwiki: {params.get('titles', params.get('eititle'))[:60]}: still refused after 6 tries")


def embedded(template):
    out, cont = [], {}
    while True:
        d = get({"action": "query", "list": "embeddedin", "eititle": template, "eilimit": "500", "format": "json", "formatversion": "2", **cont})
        out += [x["title"] for x in d.get("query", {}).get("embeddedin", [])]
        if "continue" not in d:
            return out
        cont = {"eicontinue": d["continue"]["eicontinue"]}


def contents(titles, save=None):
    """{title: wikitext} for existing pages, 50 per request; `save(out)` after each request."""
    out = {}
    for i in range(0, len(titles), 50):
        d = get({"action": "query", "prop": "revisions", "rvprop": "content", "rvslots": "main", "format": "json", "formatversion": "2", "titles": "|".join(titles[i:i + 50])})
        norm = {n["to"]: n["from"] for n in d.get("query", {}).get("normalized", [])}
        for p in d.get("query", {}).get("pages", []):
            if p.get("missing") or not p.get("revisions"):
                out[norm.get(p["title"], p["title"])] = None
                continue
            out[norm.get(p["title"], p["title"])] = p["revisions"][0]["slots"]["main"]["content"]
        print(f"  {min(i + 50, len(titles))}/{len(titles)}", file=sys.stderr)
        if save:
            save(out)
    return out


def fields(text):
    """The named parameters of the page's first template call, as written."""
    out, depth = {}, 0
    body = text[text.index("{{") + 2:text.rindex("}}")] if "{{" in text else ""
    parts, cur = [], []
    for ch in re.split(r"(\{\{|\}\}|\|)", body):
        if ch == "{{":
            depth += 1
        elif ch == "}}":
            depth -= 1
        if ch == "|" and depth == 0:
            parts.append("".join(cur))
            cur = []
        else:
            cur.append(ch)
    parts.append("".join(cur))
    for p in parts[1:]:
        if "=" in p:
            k, v = p.split("=", 1)
            out[k.strip()] = v.strip()
    return out


def pieces(lua):
    """{number: {"name", "set", "desc"}} from the Lua table of 模块:Piece/data."""
    out = {}
    for num, body in re.findall(r'\["(\d+)"\]\s*=\s*\{(.*?)\n\s*\}', lua, re.S):
        f = {k: v for k, v in re.findall(r'(\w+)\s*=\s*"((?:[^"\\]|\\.)*)"', body)}
        st = re.search(r"\bset\s*=\s*(\d+)", body)
        out[num] = {"name": f.get("name"), "set": int(st.group(1)) if st else None, "desc": f.get("desc")}
    return out


def main():
    refresh = "--refresh" in sys.argv
    old = json.loads(OUT.read_text()) if OUT.exists() and not refresh else {"combatants": {}, "partners": {}, "cards": {}}
    released = json.loads((ROOT / "records" / "released.json").read_text())["combatants"]
    partners = json.loads((ROOT / "records" / "partners.json").read_text())["partners"]

    people = {}
    for template, kind, idkeys in (("模板:Combatant", "combatants", ("combatant_id",)), ("模板:Partner", "partners", ("partner_id", "supporter_id", "char_id"))):
        try:
            titles = embedded(template)
        except SystemExit as e:
            print(e, file=sys.stderr)
            titles = []
        for title, text in contents(titles).items():
            if text is None:
                continue
            f = fields(text)
            cid = next((f[k] for k in idkeys if f.get(k)), None)
            if cid and f.get("name"):
                people.setdefault(kind, {})[cid] = {"name": f["name"], "page": WIKI + title,
                                                    **{k: v for k, v in f.items() if k in ("char_class", "ego", "faction", "sub_faction") or re.fullmatch(r"c[12]_lv[1-5]", k)}}
    for kind in ("combatants", "partners"):
        old[kind] = {**old.get(kind, {}), **people.get(kind, {})}

    cards = T.rows("card(*)@card.db")
    want = [c for c in cards if any(c.startswith(f"c_{cid}_") for cid in released)]
    want += [f"p_{pid}" for pid in partners if f"p_{pid}" in cards]
    missing = [c for c in want if c not in old["cards"] and f"Card:{c}" not in old.get("absent", [])]
    print(f"cards: {len(want)} wanted, {len(missing)} to read", file=sys.stderr)

    def save(got):
        for title, text in got.items():
            if text is None:  # no such page: not asked again until --refresh
                old.setdefault("absent", [])
                if title not in old["absent"]:
                    old["absent"].append(title)
                continue
            f = fields(text)
            cid = f.get("card_id") or title.split(":", 1)[1].replace(" ", "_")
            old["cards"][cid] = {**{k: f[k] for k in ("name", "description", "card_category", "rarity", "sort", "cost") if f.get(k)}, "page": WIKI + title.replace(" ", "_")}
        old["read"] = date.today().isoformat()
        OUT.parent.mkdir(parents=True, exist_ok=True)
        OUT.write_text(json.dumps(old, ensure_ascii=False, indent=1))

    save({})
    contents([f"Card:{c}" for c in missing], save)
    data = contents(["模块:Piece/data"]).get("模块:Piece/data")
    if data:
        old["pieces"] = pieces(data)
        save({})
    print(f"wrote {OUT.relative_to(ROOT)}: {len(old['combatants'])} combatants, {len(old['partners'])} partners, {len(old['cards'])} cards")


if __name__ == "__main__":
    main()
