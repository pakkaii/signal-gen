"""Builds documents.csv (names, filing times, links) from the exchange's title list saved by the idea scout."""
import csv, json, pathlib, re
H = pathlib.Path(__file__).resolve().parent
d = json.load(open(H.parent / "idea_scout/notes/round11/files/19_work/l_mmg.json", encoding="utf8"))
L = json.loads(d["result"])
out = []
Q = {"MARCH": 1, "JUNE": 2, "SEPTEMBER": 3, "DECEMBER": 4}
for x in L:
    t = re.sub(r"\s+", " ", x["TITLE"]).upper(); dt = x["DATE_TIME"]; y = int(dt[6:10])
    if y < 2011: continue
    k = n = None
    if re.search(r"QUARTERLY UPDATE - PROD|QUARTER UPDATE - PROD|QUARTER PRODUCTION REPORT", t) and "REPUBLISHED" not in t:
        m = re.search(r"(MARCH|JUNE|SEPTEMBER|DECEMBER)( QUARTER)? (20\d\d)", t)
        k = "p"
        n = "p_2010Q4" if "SEPTEMBER AND DECEMBER 2010" in t else f"p_{m[3]}Q{Q[m[1]]}"
        if "CLARIFICATION" in t: n += "_clar"
    elif re.search(r"ANNOUNCEMENT (OF|ON) .*(ANNUAL|INTERIM) RESULTS", t):
        yy = re.search(r"ENDED \d+ (JUNE|DECEMBER) (20\d\d)", t); k = "r"
        n = f"r_{yy[2]}{'H1' if yy[1]=='JUNE' else 'FY'}"
    elif re.search(r"PROFIT (WARNING|ALERT)|PROFIT IMPACT|PROFIT$|COMMODITY HEDGING$|COMMERCIAL PRODUCTION|CHANGE TO LAS BAMBAS PRODUCTION GUIDANCE", t):
        k = "o"; n = "o_" + dt[6:10] + dt[3:5] + dt[:2]
    if k: out.append(dict(name=n, kind=k, filed_hk_time=dt, title=t[:140], url="https://www1.hkexnews.hk" + x["FILE_LINK"]))
out.sort(key=lambda r: (r["filed_hk_time"][6:10], r["filed_hk_time"][3:5], r["filed_hk_time"][:2]))
assert len({r["name"] for r in out}) == len(out), [r["name"] for r in out]
with open(H / "documents.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, out[0].keys()); w.writeheader(); w.writerows(out)
for r in out: print(r["name"], r["filed_hk_time"], r["title"][:80])
