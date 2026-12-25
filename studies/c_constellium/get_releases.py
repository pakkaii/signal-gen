"""Downloads the results releases listed on the company's own site map (data/urls.txt)."""
import re
import net
urls = [u.strip() for u in open(net.DATA / "urls.txt", encoding="utf-8")]
W = {"first": 1, "second": 2, "third": 3, "fourth": 4}
got = {}
for u in urls:
    s = u.lower()
    if "/news/constellium-reports-" not in s and "preliminary-fourth-quarter-2020" not in s:
        continue
    k = re.search(r"(first|second|third|fourth)-quarter", s)
    y = re.search(r"20(1[5-9]|2[0-6])", s)
    if not k or not y:
        print("skip", u); continue
    p = f"{y.group(0)}Q{W[k.group(1)]}" + ("_prelim" if "prelim" in s else "")
    st, h, b = net.fetch(u, net.DATA / "releases" / f"{p}.html")
    got[p] = u
    print(p, st, len(b), u, flush=True)
import json
json.dump(got, open(net.HERE / "release_links.json", "w"), indent=1, sort_keys=True)
print(len(got))
