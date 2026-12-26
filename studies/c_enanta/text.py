"""text.py FILE PATTERN [context] [--raw]: matching lines of a saved page, table rows joined with |, every number masked unless --raw."""
import re, html, sys, pathlib
sys.stdout.reconfigure(encoding="utf-8")
def body(p):
    t = pathlib.Path(p).read_text(encoding="utf-8", errors="replace")
    t = re.sub(r"(?s)<(script|style)\b.*?</\1>|<!--.*?-->", "", t)
    t = re.sub(r"[\r\n\t]+", " ", t); t = re.sub(r"(?i)</t[dh]>", "|", t); t = re.sub(r"(?i)</(tr|p|div|h\d|li|table)>|<br[^>]*>", "\n", t)
    t = html.unescape(re.sub(r"<[^>]+>", " ", t)).replace("\xa0", " ")
    rows = [re.sub(r"\s+", " ", re.sub(r"(\|\s*)+", "| ", l)).strip(" ") for l in t.split("\n")]
    out, buf = [], ""
    for r in rows:
        if r: out.append(r)
    return out
if __name__ == "__main__":
    a = [x for x in sys.argv[1:] if x != "--raw"]; L = body(a[0]); c = int(a[2]) if len(a) > 2 else 0
    keep = sorted({j for i, l in enumerate(L) if re.search(a[1], l, re.I) for j in range(max(0, i - c), min(len(L), i + c + 1))}); p = None
    for i in keep:
        if p is not None and i != p + 1: print("--")
        s = L[i][:700]; print(s if "--raw" in sys.argv else re.sub(r"\d[\d,.]*", "#", s)); p = i
