"""Turn a downloaded 6-K HTML document into plain text (shared by build_reported.py and lead.py)."""
import html
import re


def to_text(path):
    raw = open(path, "rb").read().decode("utf-8", errors="replace")
    raw = re.sub(r"(?is)<(script|style).*?</\1>", " ", raw)
    raw = re.sub(r"(?i)<br\s*/?>|</p>|</div>|</tr>", "\n", raw)
    raw = re.sub(r"(?i)</td>|</th>", " | ", raw)
    t = html.unescape(re.sub(r"<[^>]+>", " ", raw))
    t = t.replace("\xa0", " ").replace("’", "'").replace("“", '"').replace("”", '"')
    t = t.replace("�", "'")
    t = re.sub(r"[ \t]+", " ", t)
    t = re.sub(r"\n\s*\n+", "\n", t)
    return t
