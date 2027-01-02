"""Before the freeze: dates and tag names only, never a value."""
import json, pathlib, datetime as dt
D = pathlib.Path(__file__).resolve().parent / "data"; d = dt.date.fromisoformat
for k in ("rdi", "mcs", "cnk", "amc"):
    s = json.load(open(D / f"sub_{k}.json")); r = s["filings"]["recent"]; f = json.load(open(D / f"facts_{k}.json"))
    print("\n###", s["name"], s["cik"], "fiscal year end", s["fiscalYearEnd"], len(r["form"]), min(r["filingDate"]), max(r["filingDate"]), "older files:", [(x["name"], x["filingFrom"], x["filingTo"]) for x in s["filings"]["files"]])
    for ns in f["facts"]:
        for t, v in f["facts"][ns].items():
            if ("evenue" in t or "dmission" in t or "Sales" in t) and "USD" in v["units"]:
                e = sorted({x["end"] for x in v["units"]["USD"] if "start" in x and 75 <= (d(x["end"]) - d(x["start"])).days <= 105})
                if len(e) > 8: print("   ", ns, t, len(e), e[0], e[-1])
def subs(k):
    a = [json.load(open(D / f"sub_{k}.json"))["filings"]["recent"]]
    if (D / f"sub_{k}_old.json").exists(): a.append(json.load(open(D / f"sub_{k}_old.json")))
    o = []
    for r in a: o += list(zip(r["form"], r["filingDate"], r["reportDate"], r["items"], r["acceptanceDateTime"], r["accessionNumber"]))
    return sorted(set(o), key=lambda x: x[1])
print()
for k in ("rdi", "mcs", "cnk", "amc"):
    s = subs(k); print("\n###", k)
    for form, fd, rd, it, acc, no in s:
        if form.split("/")[0] in ("10-Q", "10-K", "10-KT", "10-QT") and rd >= "2011-09":
            lo = (d(rd) + dt.timedelta(1)).isoformat()
            e = [(x[1], x[4][11:16], x[2]) for x in s if x[0].startswith("8-K") and "2.02" in x[3] and lo <= x[1] <= (d(rd)+dt.timedelta(130)).isoformat()]
            print(form, rd, "filed", fd, acc[11:16], "| 8-K 2.02:", e[:4])
