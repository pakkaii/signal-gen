"""Downloads the press release PDF linked from each saved results page (company file host, robots: no rules in force)."""
import html, json, re, time
import net
from pathlib import Path
R = net.DATA / "releases"
N = json.load(open(net.HERE / "release_links.json")) if (net.HERE / "release_links.json").exists() else None
out = {}
while N is None:
    time.sleep(5)
    if (net.HERE / "release_links.json").exists():
        N = json.load(open(net.HERE / "release_links.json"))
for p in sorted(N):
    t = html.unescape((R / f"{p}.html").read_text(encoding="utf-8"))
    L = sorted(set(re.findall(r'href="(https?://[^"]+\.pdf[^"]*)"', t)))
    pr = [u for u in L if not re.search(r"presentation|slides", u, re.I)] or L
    print(p, len(L), pr[:3], flush=True)
    if pr:
        st, h, b = net.fetch(pr[0], net.DATA / "pdf" / f"{p}.pdf")
        print("   ", st, len(b), flush=True)
        out[p] = pr[0]
json.dump(out, open(net.HERE / "pdf_links.json", "w"), indent=1, sort_keys=True)
