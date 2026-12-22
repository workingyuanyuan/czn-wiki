"""The names of the Chaos areas, enemies and Monster Cards as every section shows them.

Simplified Chinese comes from records/enemy-names-zh-cn.json (BWIKI, matched by client text key) and
falls back to English. A page that shows such a name cites its BWIKI revision (`sources`) in every
language, because the language editions of a page list the same sources.
"""

import json
import re

import build_pages as B
import tables as T

CN = json.loads((T.ROOT / "records" / "enemy-names-zh-cn.json").read_text())


def word(key, lang):
    if lang == "zh-CN" and key in CN["names"]:
        return CN["names"][key]["name"]
    return T.text(B.LANGS[lang][1] or "en")[key]


def slug(name):
    return re.sub("[^a-z0-9]+", "-", name.lower().replace("'", "")).strip("-")


def path(key, lang):
    """The address of an area's or enemy's page, from its English name."""
    folder = B.LANGS[lang][0]
    return f"{'/' + folder if folder else ''}/enemies/{slug(T.text('en')[key])}/"


def sources(keys):
    urls = sorted({CN["names"][k]["source"] for k in keys if k in CN["names"]})
    return [{"title": f"BWIKI {CN['sources'][u]['title']} (CC BY-NC-SA 3.0)", "url": u} for u in urls]


def area_key(key):
    """The `chaos@title` key of an area that another table names under a key of its own (season, mission)."""
    def plain(name):
        return name.removeprefix("The ")
    en = T.text("en")
    match, = [r["title"] for r in T.rows("chaos@chaos.db").values() if plain(en[r["title"]]) == plain(en[key])]
    return match
