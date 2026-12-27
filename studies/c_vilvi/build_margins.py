"""One row per quarter from data/extract.json, with every check. Writes data/margins.csv and data/checks.csv (local only).
By-hand readings, each with its reason, sit in HAND below."""
import csv, datetime as dt, email.utils, json, pathlib, re, sys
sys.stdout.reconfigure(encoding="utf-8")
H = pathlib.Path(__file__).resolve().parent; D = H / "data"
X = json.load(open(D / "extract.json"))
HAND = json.load(open(D / "hand.json")) if (D / "hand.json").exists() else {}   # name -> {"ytd":[s,c,g],"ytd_prev":..,"q":..,"q_prev":..,"why":..}
links = json.load(open(D / "links.json"))
lm = {}
for log in (H / "requests_log.csv", H.parent / "idea_scout/requests_log.csv"):
    for r in csv.DictReader(open(log, encoding="utf-8")):
        if "upload/reports" in r["url"] and r["last_modified"]: lm[r["url"].split("/reports/")[1]] = r["last_modified"]
def close(a, b, t=2): return a and b and all(abs(x - y) <= t for x, y in zip(a, b))
def sub(a, b): return [x - y for x, y in zip(a, b)]
rep = {}
for k in links:
    co, per = k.split("_"); y, q = int(per[:4]), int(per[5])
    d = dict(ytd=None, ytd_prev=None, q=None, q_prev=None, how="script")
    if k in HAND: d.update({a: b for a, b in HAND[k].items() if a != "why"}); d["how"] = "hand: " + HAND[k]["why"]
    elif X.get(k):
        t = next((r for r in X[k] if len(r["triples"]) >= 2), X[k][0])["triples"]      # first page that has the statement
        # sales and cost on two pages (year to date, then quarter)
        if len(t) == 2 and len(X[k]) > 1 and q > 1:
            o = [r["triples"] for r in X[k] if len(r["triples"]) == 2 and r["triples"] != t]
            if o: t = t + o[0]
        if q == 1: d["ytd"] = d["q"] = t[0]; d["ytd_prev"] = d["q_prev"] = t[1] if len(t) > 1 else None
        elif len(t) == 3: d.update(ytd=t[0], ytd_prev=t[1], third=t[2])
        elif len(t) >= 4:
            a, b = (t[:2], t[2:4]) if t[0][0] > t[2][0] else (t[2:4], t[:2])
            d.update(ytd=a[0], ytd_prev=a[1], q=b[0], q_prev=b[1])
        else: d.update(ytd=t[0], ytd_prev=t[1] if len(t) > 1 else None)
    rep[co, y, q] = d
out, chk = [], []
for (co, y, q), d in sorted(rep.items()):
    prev = rep.get((co, y, q - 1), {}).get("ytd") if q > 1 else [0, 0, 0]
    calc = sub(d["ytd"], prev) if d["ytd"] and prev else None
    if d.get("third") and calc and close(d["third"], calc): d["q"] = d["third"]
    use = d["q"] or calc
    ny = rep.get((co, y + 1, q), {})
    f = links[f"{co}_{y}Q{q}"][0].split("/reports/")[1]
    end = dt.date(y + (q == 4), (q * 3) % 12 + 1, 1) - dt.timedelta(1)
    rel = email.utils.parsedate_to_datetime(lm[f]).date() if f in lm else None
    lag = (rel - end).days if rel else ""
    ok = rel is not None and 20 <= lag <= 120
    c = dict(company=co, quarter=f"{y}Q{q}", how=d["how"], source="printed" if d["q"] else "subtraction" if calc else "MISSING",
             sums=("ok" if use and abs(use[0] - use[1] - use[2]) <= 2 else "BAD") if use else "",
             printed_vs_subtraction="" if not (d["q"] and calc) else "ok" if close(d["q"], calc) else f"DIFF {sub(d['q'], calc)}",
             next_year_ytd="" if not (ny.get("ytd_prev") and d["ytd"]) else "ok" if close(ny["ytd_prev"], d["ytd"]) else f"DIFF {sub(ny['ytd_prev'], d['ytd'])}" if y != 2014 else "euro",
             file_date=rel, days_after=lag, date_used=ok)
    chk.append(c)
    if use: out.append(dict(company=co.upper(), quarter=f"{y}Q{q}", sales=use[0], cost=use[1], gross=use[2], release_date=rel if ok else ""))
for name, rows in (("margins.csv", out), ("checks.csv", chk)):
    with open(D / name, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
bad = [c for c in chk if c["source"] == "MISSING" or c["sums"] == "BAD" or "DIFF" in c["printed_vs_subtraction"] or "DIFF" in c["next_year_ytd"]]
print(len(out), "quarters; printed", sum(c["source"] == "printed" for c in chk), "subtraction", sum(c["source"] == "subtraction" for c in chk), "| proven file date", sum(c["date_used"] for c in chk), "| to look at", len(bad))
for c in bad: print(c["company"], c["quarter"], c["source"], c["sums"], "| printed-sub:", c["printed_vs_subtraction"], "| next yr:", c["next_year_ytd"], "|", c["how"][:60])
