"""Turn each saved Paradox report page into plain text (data/paradox/text/<slug>.txt)."""
import json, os, re
HERE = os.path.dirname(os.path.abspath(__file__))
P = os.path.join(HERE, "data", "paradox")
os.makedirs(os.path.join(P, "text"), exist_ok=True)

def walk(n, out):
    t = n.get("nodeType")
    if t == "text":
        out.append(n.get("value", ""))
    for c in n.get("content", []) or []:
        walk(c, out)
    if t in ("paragraph", "list-item", "heading-1", "heading-2", "heading-3", "table-row"):
        out.append("\n")
    if t in ("table-cell", "table-header-cell"):
        out.append(" | ")

for f in sorted(os.listdir(os.path.join(P, "pages"))):
    h = open(os.path.join(P, "pages", f), encoding="utf8").read()
    m = re.search(r'<script id="__NEXT_DATA__"[^>]*>(.*?)</script>', h, re.S)
    pp = json.loads(m.group(1))["props"]["pageProps"]
    a = pp.get("articleProps") or {}
    out = []
    body = (a.get("body") or {}).get("json") or {}
    walk(body, out)
    txt = "".join(out)
    txt = re.sub(r"\n\s*\n+", "\n", txt)
    files = "\n".join(x.get("Url", "") for x in pp.get("files") or [])
    open(os.path.join(P, "text", f.replace(".html", ".txt")), "w", encoding="utf8").write(
        f"HEADING: {a.get('heading')}\nDATE: {a.get('title')}\nFILES: {files}\n\n{txt}")
    print(f, len(txt))
