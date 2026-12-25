"""links.py FILE [pattern]: prints links and visible text of a saved page"""
import sys, re, html, gzip, pathlib
b = pathlib.Path(sys.argv[1]).read_bytes()
if b[:2] == b"\x1f\x8b": b = gzip.decompress(b)
t = b.decode("utf-8", "replace"); pat = sys.argv[2] if len(sys.argv) > 2 else "."
if pat != "TEXT":
    seen = []
    for u, x in re.findall(r'<a[^>]+href="([^"]+)"[^>]*>(.*?)</a>', t, re.S):
        s = (u, re.sub(r"\s+", " ", html.unescape(re.sub("<[^>]+>", " ", x))).strip()[:90])
        if s not in seen and re.search(pat, " ".join(s), re.I): seen.append(s); print(*s, sep=" | ")
else:
    t = re.sub(r"(?s)<(script|style).*?</\1>", " ", t); print(re.sub(r"\s*\n\s*", "\n", re.sub(r"[ \t]+", " ", html.unescape(re.sub("<[^>]+>", "\n", t)))))
