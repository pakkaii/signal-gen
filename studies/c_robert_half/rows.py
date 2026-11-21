"""Turn a release file into plain text and table rows (shared helper, copied from c_landstar)."""
import html
import re


def clean(s):
    s = re.sub(r"<[^>]+>", " ", s)
    s = html.unescape(s).replace("\xa0", " ").replace("‑", "-").replace("’", "'")
    s = s.replace("—", "-").replace("–", "-").replace("“", '"').replace("”", '"')
    s = s.replace("\x92", "'").replace("\x93", '"').replace("\x94", '"').replace("\x97", "-")
    s = s.replace("\x96", "-").replace("―", "-")
    return re.sub(r"\s+", " ", s).strip()


def read(path):
    raw = open(path, "rb").read()
    try:
        return raw.decode("utf-8")
    except UnicodeDecodeError:
        return raw.decode("cp1252", errors="ignore")


def table_rows(path):
    """List of (label, [numbers as strings]) for each <tr>."""
    t = read(path)
    t = re.sub(r"(?is)<(script|style).*?</\1>", "", t)
    out = []
    for tr in re.findall(r"(?is)<tr\b.*?</tr>", t):
        cells = [clean(c) for c in re.findall(r"(?is)<t[dh]\b.*?</t[dh]>", tr)]
        cells = [c for c in cells if c and c not in ("$", "%", ")", "(")]
        if not cells:
            continue
        label = []
        nums = []
        for c in cells:
            if re.fullmatch(r"\(?-?\$?\s?[\d,]+(\.\d+)?\)?%?", c.replace(" ", "")):
                nums.append(c.replace(" ", ""))
            elif not nums:
                label.append(c)
        out.append((" ".join(label), nums))
    return out


def text(path):
    t = read(path)
    t = re.sub(r"(?is)<(script|style).*?</\1>", "", t)
    return clean(t)
