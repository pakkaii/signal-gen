"""Turn a downloaded SEC htm file into plain text, and find sentences around a phrase."""
import html
import re


def text_of(path):
    raw = open(path, "rb").read().decode("utf-8", errors="replace")
    raw = re.sub(r"(?is)<(script|style).*?</\1>", " ", raw)
    raw = re.sub(r"(?i)<br\s*/?>|</(p|div|tr|li|h\d)>", "\n", raw)
    raw = re.sub(r"(?s)<[^>]+>", " ", raw)
    t = html.unescape(raw).replace("\xa0", " ").replace("’", "'").replace("“", '"').replace("”", '"')
    t = t.replace("–", "-").replace("—", "-").replace("​", "")
    t = re.sub(r"[ \t]+", " ", t)
    t = re.sub(r"\n\s*\n+", "\n", t)
    return t


def snippets(text, pattern, before=300, after=300):
    flat = re.sub(r"\s+", " ", text)
    return [flat[max(0, m.start() - before): m.end() + after] for m in re.finditer(pattern, flat, re.I)]
