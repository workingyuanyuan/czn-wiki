"""Markdown for the pages that the pipeline writes, and the headings that lint_page.py reads.

The game's own text is shown as recorded. Markdown would read some of its characters as markup
(`*` in "22.50%*2", `~` in "1~2"), so `esc` puts a backslash before them. `~~B~~` is the one
markup the records keep (gametext.py) and stays.
"""
import re
import unicodedata

MAX_DESC = {'en': 110, 'zh-tw': 70, 'zh-cn': 70, 'ja': 70, 'ko': 90}

_STRIKE = re.compile(r'(~~[^~\n]+~~)')
_INLINE = re.compile(r'([\\`*_\[\]<>|~#])')
_ENTITY = re.compile(r'&(?=#?\w+;)')


def _esc_part(s):
    s = _INLINE.sub(r'\\\1', s)
    return _ENTITY.sub(r'\\&', s)


def esc(line):
    """One line of game text, with every character Markdown would read as markup escaped."""
    parts = _STRIKE.split(line)
    return ''.join(p if k % 2 else _esc_part(p) for k, p in enumerate(parts))


def cell(s):
    """A value in a table cell or a heading: one line, `|` and inline markup escaped."""
    return ' '.join(esc(x.strip(' \t')) for x in s.split('\n') if x.strip())


def slug(text):
    """The heading id github-slugger gives (the slugger of @astrojs/markdown-satteri): lower case,
    every character but letters, marks, numbers, connector punctuation, '-' and ' ' removed,
    spaces to '-'."""
    out = []
    for ch in text.lower():
        cat = unicodedata.category(ch)
        if ch in '- ' or cat[0] in 'LMN' or cat == 'Pc':
            out.append(ch)
    return ''.join(out).replace(' ', '-')


class Slugger:
    """Heading ids of one page, a repeated id numbered as github-slugger numbers it."""

    def __init__(self):
        self.seen = {}

    def __call__(self, heading_md):
        text = unesc_inline(heading_md)
        base = slug(text)
        result = base
        while result in self.seen:
            self.seen[base] += 1
            result = f'{base}-{self.seen[base]}'
        self.seen[result] = 0
        return result


def unesc_inline(s):
    """The text of a Markdown heading: links reduced to their text, escapes dropped."""
    s = re.sub(r'\[([^\]]*)\]\([^)]*\)', r'\1', s)
    return re.sub(r'\\([!-/:-@\[-`{-~])', r'\1', s)


def headings(body):
    """(level, text, id) for every ATX heading of a page body, ids as the build gives them."""
    sl, out, fence = Slugger(), [], False
    for line in body.split('\n'):
        if line.startswith('```'):
            fence = not fence
        if fence:
            continue
        m = re.match(r'(#{1,6}) (.*)$', line)
        if m:
            out.append((len(m.group(1)), m.group(2), sl(m.group(2))))
    return out
