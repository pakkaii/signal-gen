"""Read operating-statistics rows out of an airline results release (HTML with real tables)."""
import html
import re

NUM = re.compile(r"^\(?-?[\d,]+(?:\.\d+)?\)?$")


def rows(raw):
    """HTML -> list of rows, each a list of non-empty cell texts."""
    raw = re.sub(r"(?is)<(script|style).*?</\1>", " ", raw)
    out = []
    for tr in re.findall(r"(?is)<tr[^>]*>(.*?)</tr>", raw):
        cells = []
        for td in re.findall(r"(?is)<t[dh][^>]*>(.*?)</t[dh]>", tr):
            t = html.unescape(re.sub(r"<[^>]+>", "", td)).replace("\xa0", " ")
            t = re.sub(r"\s+", " ", t).strip()
            if t and t not in ("$", "%", ")", "pts", "pt"):
                cells.append(t)
        if cells:
            out.append(cells)
    return out


def nums(cells):
    """Numeric cells of a row after its label, as floats (percent-change cells are skipped)."""
    v = []
    for c in cells[1:]:
        c2 = c.replace("$", "").strip()
        if c2.endswith("%") or c2.lower() in ("n/a", "nm", "-", "—"):
            continue
        if NUM.match(c2):
            v.append(float(c2.strip("()").replace(",", "")))
    return v


def find(rws, pattern):
    """All (row index, label, numbers) whose label matches the pattern."""
    rx = re.compile(pattern, re.I)
    return [(i, r[0], nums(r)) for i, r in enumerate(rws) if rx.search(r[0]) and nums(r)]
