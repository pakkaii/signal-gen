"""Builds data/revenue.csv from data/extract.json: first-printed quarter values; 2010 from the year-ago columns of the 2011 reports.
data/hand.json: quarters whose table has another column order or broken digits (2010 to Q2 2012, Q2 2017), read by eye.
Checks: segment row adds up to the group total; countries add up to it; year-ago reprints against first prints; quarters against year totals."""
import csv, json, pathlib, re, sys
sys.stdout.reconfigure(encoding="utf-8")
H = pathlib.Path(__file__).resolve().parent
D = json.loads((H / "data" / "extract.json").read_text()); RN = {"I": 1, "II": 2, "III": 3, "IV": 4}
fix = json.loads((H / "data" / "hand.json").read_text()) if (H / "data" / "hand.json").exists() else {}
rel = {}
for r in csv.DictReader(open(H / "requests_log.csv", encoding="utf-8")):
    m = re.search(r"tkm/(20\d\d)_q(\d)", r["url"])
    if m: rel[f"{m[1]}Q{m[2]}"] = r["last_modified"]
out, prior, cum, warn = {}, {}, {}, []
for k, d in sorted(D.items()):
    y, q = int(k[:4]), int(k[-1]); name = f"{y}Q{q}"; page = ""
    for n, per, v in d["seg"]:
        m = re.search(r"(I{1,3}|IV) quarter (20\d\d)", per); c = re.search(r"(\d+) months (20\d\d)|year (20\d\d)", per)
        if m: yy, qq = int(m[2]), RN[m[1]]
        elif c and c[1] == "3": yy, qq = int(c[2]), 1
        else:
            if c and v: cum[(name, int(c[2] or c[3]))] = v
            continue
        if qq != q: warn.append((name, "quarter mismatch", per)); continue
        if sum(v[:-1]) != v[-1]: warn.append((name, "segment row does not add up", per, v))
        if yy == y: out[name] = {"quarter": name, "car": v[2], "total": v[-1], "page": n}
        elif yy == y - 1: prior[f"{yy}Q{qq}"] = (v[2], n, name)
    g = {}
    for n, s in d["geo"]:
        m = re.match(r"(Estonia|Latvia|Lithuania)\s+([\d, -]+)$", s)
        if m and m[1] not in g and (m[1] == "Estonia" or "Estonia" in g): g[m[1]] = [int(x.replace(",", "")) for x in re.findall(r"\d[\d]*(?:,\d{3})*", m[2])]
    if name in out and len(g) == 3:
        t = [g[c][0] for c in ("Estonia", "Latvia", "Lithuania")]
        if sum(t) != out[name]["total"]: warn.append((name, "countries do not add up", t, out[name]["total"]))
        out[name].update(latvia=t[1], lithuania=t[2])
    else: warn.append((name, "missing", name in out, list(g)))
for q, v in fix.items(): out.setdefault(q, {"quarter": q}).update(v)
for q, p in sorted(prior.items()):
    if q > "2012Q3" and q in out and abs(p[0] / out[q]["car"] - 1) > .005: print("reprinted a year later:", q, "first", out[q]["car"], "later", p[0], f"{p[0] / out[q]['car'] - 1:+.1%}")
for (n, y), v in sorted(cum.items()):
    if n[:4] == str(y) and n > "2012Q3":
        s = sum(out[f"{y}Q{i}"]["car"] for i in range(1, int(n[5]) + 1) if f"{y}Q{i}" in out)
        if s != v[2]: print("quarters against the running total:", n, s, v[2])
for w in warn: print("WARN", w)
with open(H / "data" / "revenue.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, ["quarter", "car", "latvia", "lithuania", "total", "page", "report_file_saved"], extrasaction="ignore"); w.writeheader()
    for q in sorted(out): w.writerow({**out[q], "report_file_saved": rel.get(q, "")})
print(len(out), "quarters", min(out), max(out))
