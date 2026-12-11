"""Merge one checked guide file (pipeline/check_claims.py) into records/community/.

  python3 -I pipeline/merge_claims.py <file.json> [...]

Replaces the source of the same id and all its claims, and adds the file's names to names.json.
"""

import json
import sys
from pathlib import Path

REC = Path(__file__).resolve().parent.parent / "records" / "community"


def main(paths):
    src = json.loads((REC / "sources.json").read_text())
    cl = json.loads((REC / "claims.json").read_text())
    nm = json.loads((REC / "names.json").read_text())
    for p in paths:
        d = json.loads(Path(p).read_text())
        sid = d["source"]["id"]
        src["sources"] = [s for s in src["sources"] if s["id"] != sid] + [d["source"]]
        cl["claims"] = [c for c in cl["claims"] if c["source"] != sid] + d["claims"]
        for k, v in (d.get("names") or {}).items():
            nm["names"].setdefault(k, v)
        print(f"{sid}: {len(d['claims'])} claims")
    src["sources"].sort(key=lambda s: (s["published"], s["id"]))
    for f, d in (("sources.json", src), ("claims.json", cl), ("names.json", nm)):
        (REC / f).write_text(json.dumps(d, ensure_ascii=False, indent=1) + "\n")


if __name__ == "__main__":
    main(sys.argv[1:])
