"""Load the decoded tables of the pinned build from cache/cdn/ (pipeline/cdn.py fetches them).

`T.rows(pattern)` merges every cached table whose file name matches a glob, keyed by `id`;
`T.text(lang)` maps text keys to strings of one client language (en, zht, ja, ko).
"""

import glob
import json
from functools import cache
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PINS = json.loads((ROOT / "records" / "pins.json").read_text())
CACHE = ROOT / "cache" / "cdn" / PINS["build"].replace("/", "_")


@cache
def rows(pattern):
    out = {}
    for f in sorted(glob.glob(str(CACHE / ("db__" + pattern + ".json")))):
        for r in json.loads(Path(f).read_text()):
            out[r["id"]] = r
    return out


@cache
def text(lang):
    return {r["id"]: r["text"] for r in json.loads((CACHE / f"text__{lang}__text.db.json").read_text())}
