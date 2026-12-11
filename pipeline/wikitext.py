"""Plain text from a BWIKI card text (pipeline/bwiki.py).

BWIKI writes the game's colour and underline marks as `{{文本|颜色=…|下划线=1|text}}`, a keyword's
tooltip as `{{Tooltip|keyword}}` and line breaks as `<br>`. The text keeps its words and drops the marks. Any other template or markup
raises Unknown, and the page then shows no text for that card rather than a guess.
"""

import html
import re


class Unknown(Exception):
    pass


TEMPLATE = re.compile(r"\{\{([^{}]*)\}\}")


def _template(m):
    parts = m.group(1).split("|")
    name = parts[0].strip()
    if name not in ("文本", "Tooltip"):
        raise Unknown(f"template {name}")
    positional = [p for p in parts[1:] if "=" not in p]
    if len(positional) != 1:
        raise Unknown(f"文本 with {len(positional)} texts")
    return positional[0]


def lines(text):
    """The text's lines; raises Unknown for markup it does not know."""
    if not text or not text.strip():
        raise Unknown("empty")
    s = text
    for _ in range(10):
        t = TEMPLATE.sub(_template, s)
        if t == s:
            break
        s = t
    s = re.sub(r"<br\s*/?>", "\n", s, flags=re.I)
    s = html.unescape(s)
    if re.search(r"[{}<>\[\]]|''", s):
        raise Unknown(f"markup left: {s[:60]}")
    return [ln.strip() for ln in s.split("\n") if ln.strip()]
