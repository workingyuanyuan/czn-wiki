"""Check one guide's claims file before it joins records/community/ (no build needed).

  python3 -I pipeline/check_claims.py <file.json>

The file holds {"source": {...one record as in sources.json...}, "claims": [...records as in
claims.json...], "names": {...optional entries for names.json...}}. It checks the fields, kinds and
topics of records/community/claims.json `_about`, that every placeholder names a term of
cache/community/terms.json (pipeline/community_terms.py), that every language has the same
placeholders, and that no sentence carries a time-limited word. Exit 0 when clean, 1 with one line
per problem.
"""

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LANGS = ("en", "zh-tw", "ja", "ko")
KINDS = {"tip", "reason", "pick", "team"}
TOPICS = ("role", "deck", "gear", "fragments", "potential", "partners", "teams", "pulls", "play")
PH = re.compile(r"\{(com|par|card|ep|relic|set|map):([^{}\s]+)\}")
SOURCE_FIELDS = ("id", "creator", "platform", "title", "url", "published", "read", "server", "version", "subject")
sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_prose  # noqa: E402  the page check's disclaimer words, so a claim fails here before it reaches a page

HEDGE = {lang: re.compile("|".join(check_prose.PATTERNS["HEDGE"] + (check_prose.PATTERNS_JAKO["HEDGE"] if lang in ("ja", "ko") else [])), re.I)
         for lang in ("en", "zh-tw", "ja", "ko")}
TIMED = re.compile("|".join([r"限時|限时|期間限定|기간 한정|limited[- ]time|until the banner|卡池結束|before .* ends"]
                             + check_prose.PATTERNS["TIMED"] + check_prose.PATTERNS_JAKO["TIMED"]), re.I)


def main(path):
    terms = json.loads((ROOT / "cache" / "community" / "terms.json").read_text())
    released = json.loads((ROOT / "records" / "released.json").read_text())["combatants"]
    d = json.loads(Path(path).read_text())
    bad = []
    s = d.get("source") or {}
    for f in SOURCE_FIELDS:
        if not s.get(f):
            bad.append(f"source: missing {f}")
    if s.get("server") not in ("cn", "global"):
        bad.append("source: server must be cn or global")
    if s.get("subject") and str(s["subject"]) not in released:
        bad.append(f"source: subject {s.get('subject')} is not a released combatant id")
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", str(s.get("published", ""))):
        bad.append("source: published must be YYYY-MM-DD")
    for n, c in enumerate(d.get("claims") or []):
        where = f"claim {n}"
        if c.get("source") != s.get("id"):
            bad.append(f"{where}: source is not {s.get('id')}")
        if not isinstance(c.get("at"), int) and not c.get("reply"):
            bad.append(f"{where}: needs at (seconds, int) or reply")
        k = c.get("kind")
        if k not in KINDS:
            bad.append(f"{where}: kind {k}")
            continue
        if k != "team" and c.get("topic") not in TOPICS:
            bad.append(f"{where}: topic {c.get('topic')}")
        texts = []
        if k in ("tip", "reason", "pick"):
            texts.append(("text", c.get("text") or {}))
        if k == "pick":
            if not PH.fullmatch(c.get("item") or ""):
                bad.append(f"{where}: item must be one placeholder")
        if k == "team":
            texts.append(("label", c.get("label") or {}))
            if c.get("note"):
                texts.append(("note", c["note"]))
            if not c.get("key") or not c.get("members"):
                bad.append(f"{where}: team needs key and members")
            for slot in c.get("members") or []:
                for m in slot:
                    if not PH.fullmatch(m):
                        bad.append(f"{where}: member {m} is not a placeholder")
        for field, t in texts:
            phs = None
            for lang in LANGS:
                v = t.get(lang)
                if not v or not v.strip():
                    bad.append(f"{where}: {field}.{lang} missing")
                    continue
                if TIMED.search(v):
                    bad.append(f"{where}: {field}.{lang} has a time-limited word")
                h = HEDGE[lang].search(v)
                if h:
                    bad.append(f"{where}: {field}.{lang} has the disclaimer or time word {h.group(0)!r} (say what the creator says, without it)")
                got = sorted(PH.findall(v))
                if phs is None:
                    phs = got
                elif got != phs:
                    bad.append(f"{where}: {field}.{lang} names other placeholders than en")
        for kind, i in PH.findall(json.dumps(c, ensure_ascii=False)):
            if f"{kind}:{i}" not in terms:
                bad.append(f"{where}: unknown placeholder {{{kind}:{i}}}")
    for k, v in (d.get("names") or {}).items():
        if k not in terms or not v.get("zh-CN") or not v.get("source"):
            bad.append(f"names: {k} needs a known term, zh-CN and source")
    for b in bad:
        print(b)
    print(f"{path}: {len(d.get('claims') or [])} claims, {len(bad)} problems")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
