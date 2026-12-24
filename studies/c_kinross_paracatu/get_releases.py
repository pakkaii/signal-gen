"""Kinross's own results releases for 2014 Q4 to 2018 Q1 (ounces sold by mine) and the between-results notices that could hold early figures."""
import json, net
want = []
for y in range(2015, 2027):
    for r in reversed(json.load(open(net.DATA / f"list_{y}.json", encoding="utf-8"))["GetPressReleaseListResult"]):
        h, d = r["Headline"].strip(), r["PressReleaseDate"]
        low = h.lower()
        if " reports " in low and "quarter" in low and (y < 2018 or (y == 2018 and int(d[:2]) <= 5)):
            want.append((d, h, r["LinkToDetailPage"]))
        elif any(k in low for k in ("updates 2015 full-year", "returns to full production", "global update on covid", "sale of russian")):
            want.append((d, h, r["LinkToDetailPage"]))
for d, h, u in want:
    name = "rel_" + d[6:10] + d[:2] + d[3:5] + ".html"
    s, _, b = net.fetch("https://www.kinross.com" + u, net.DATA / name)
    print(s, len(b), name, d, h, "https://www.kinross.com" + u)
    if s in (401, 403, 429):
        raise SystemExit("refused, stopping")
