"""The terms a community claim may name, with every language's name: cache/community/terms.json.

  python3 -I pipeline/community_terms.py

A claim in records/community/claims.json names a game thing only through a placeholder, which
pipeline/build_community.py resolves to the name in each page's language:

  {com:<id>}      a released combatant (records/released.json)
  {par:<id>}      a released partner (records/partners.json)
  {card:<id>}     a card of a released combatant or partner (card table)
  {ep:<id>}       an Epiphany: the variant card id (card_r_spark), shown as "<card> Epiphany <n>"
  {relic:<id>}    an equipment piece (relic@name@<id> in the client text)
  {set:<id>}      a memory fragment set (piece_set_option)
  {map:<n>}       a Chaos map (story_map_chaos@name_<n>)

en, zh-TW, ja and ko come from the global client's text. zh-CN comes from BWIKI (cache/bwiki) for
combatants, partners and cards, and from records/community/names.json for anything else (the name
the guide's own frames show on the mainland client, with that source). The writers of claims read
cache/community/terms.tsv, one line per term, to find the id of what a guide names.
"""

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_pages as B
import tables as T

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "cache" / "community"
LANG_TL = {"en": "en", "zh-TW": "zht", "ja": "ja", "ko": "ko"}


def names_from(key):
    return {lang: T.text(tl).get(key) for lang, tl in LANG_TL.items()}


def main():
    names_cn = json.loads((ROOT / "records" / "community" / "names.json").read_text())["names"] if (ROOT / "records" / "community" / "names.json").exists() else {}
    terms = {}

    def add(kind, i, names, owner=None, desc=None, cn=None):
        names = {k: v for k, v in names.items() if v}
        if not names.get("en"):
            return
        cn = cn or (names_cn.get(f"{kind}:{i}") or {}).get("zh-CN")
        terms[f"{kind}:{i}"] = {"names": {**names, **({"zh-CN": cn} if cn else {})}, **({"owner": owner} if owner else {}), **({"desc": desc} if desc else {})}

    for cid in B.RELEASED:
        n = B.names_of(cid)
        add("com", cid, {"en": n["en"], "zh-TW": n["zh-TW"], "ja": n["ja"], "ko": n["ko"]}, cn=n["zh-CN"])
    for pid in [*B.PARTNERS, *(p for p in B.pchar if p in B.pbase and p not in B.PARTNERS)]:  # a guide may name a partner no notice names
        n = B.pnames(pid)
        add("par", pid, {"en": n["en"], "zh-TW": n["zh-TW"], "ja": n["ja"], "ko": n["ko"]}, cn=n["zh-CN"])

    owners = {**{cid: "com" for cid in B.RELEASED}}
    for cid_card, c in B.cards.items():
        parts = cid_card.split("_")
        if len(parts) < 3:
            continue
        own = parts[1]
        if cid_card.startswith("p_"):
            continue
        if own not in owners:
            continue
        if "_rsp" in cid_card or "_mut" in cid_card:
            continue
        nm = {lang: B.card_name(cid_card, tl) for lang, tl in LANG_TL.items()}
        if not nm["en"]:
            continue
        cn = (B.BW["cards"].get(cid_card) or {}).get("name")
        add("card", cid_card, nm, owner=f"com:{own}", desc=" / ".join(B.card_text(cid_card, "en") or [])[:160], cn=cn)
        for n, v in enumerate(B.variants(cid_card) or [], 1):
            vid = v["change_link_card_id"]
            if vid in B.cards:
                add("ep", vid, {lang: f"{nm[lang]} #{n}" for lang in LANG_TL}, owner=f"card:{cid_card}",
                    desc=" / ".join(B.card_text(vid, "en") or [])[:160], cn=(f"{cn} #{n}" if cn else None))
    for pid in B.PARTNERS:
        cid_card = f"p_{pid}"
        if cid_card in B.cards:
            nm = {lang: B.card_name(cid_card, tl) for lang, tl in LANG_TL.items()}
            add("card", cid_card, nm, owner=f"par:{pid}", desc=" / ".join(B.card_text(cid_card, "en") or [])[:160],
                cn=(B.BW["cards"].get(cid_card) or {}).get("name"))

    for cid_card in B.cards:  # neutral cards: card_<set>_..., monsters left out
        if cid_card.startswith("card_") and not cid_card.startswith("card_mon"):
            nm = {lang: B.card_name(cid_card, tl) for lang, tl in LANG_TL.items()}
            if nm["en"]:
                add("card", cid_card, nm, owner="neutral", desc=" / ".join(B.card_text(cid_card, "en") or [])[:160])

    en = T.text("en")
    for key in en:
        if key.startswith("story_map_chaos@name_"):
            add("map", key.rsplit("_", 1)[1], names_from(key))
    for key in en:
        if key.startswith("relic@name@eq_"):
            i = key.split("@")[2]
            add("relic", i, names_from(key), desc=(en.get(f"relic@s1_description@{i}") or "")[:160])
    for i, r in T.rows("piece_set_option@piece_set_option.db").items():
        d = " / ".join(f"{n}: {r.get(f'set{n}_option_multiple_link')} {r.get(f'set{n}_value')}" for n in (2, 4, 6) if r.get(f"set{n}_option_multiple_link") not in (None, "-1"))
        add("set", i, names_from(r["name"]), desc=d)

    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "terms.json").write_text(json.dumps(terms, ensure_ascii=False, indent=1))
    with open(OUT / "terms.tsv", "w") as f:
        f.write("placeholder\towner\ten\tzh-TW\tja\tko\tzh-CN (mainland)\tdescription (en)\n")
        for k, t in terms.items():
            n = t["names"]
            f.write("\t".join(["{" + k + "}", t.get("owner", ""), n.get("en", ""), n.get("zh-TW", ""), n.get("ja", ""), n.get("ko", ""), n.get("zh-CN", ""), (t.get("desc") or "").replace("\t", " ").replace("\n", " ")]) + "\n")
    kinds = {}
    for k in terms:
        kinds[k.split(":")[0]] = kinds.get(k.split(":")[0], 0) + 1
    print(f"wrote cache/community/terms.json and terms.tsv: {kinds}")


if __name__ == "__main__":
    main()
