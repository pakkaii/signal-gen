"""Notices, results and profit alerts of 0686 and 0295 from hkexnews.hk (permission reported by the owner, 21 December 2026).
Restartable; stops for good at the first answer that is not 200. Files already saved by the project's scout are copied.
Writes documents.csv (name, company, kind, period, date, time, url)."""
import csv, re, shutil, sys
from net import fetch, DATA, HERE
from titles import load
B = "https://www1.hkexnews.hk/listedco/listconews/sehk/"
SC = HERE.parent / "idea_scout/notes/round11/files/12_work"
HAVE = {"beh_n_2015Q2": "bei_15q2.pdf", "beh_n_2026Q2": "bei_26q2.pdf", "beh_r_2024H2": "bei_fy24.pdf", "beh_r_2019H1": "bei_h119.pdf"}
O = {"FIRST": 1, "SECOND": 2, "THIRD": 3, "FOURTH": 4}

def items():
    out = []
    for d, t, title, link, _ in load("beh"):
        T = title.upper(); link = link.split("/sehk/")[-1]
        m = re.search(r"GENERATION VOLUME OF .*FOR THE (\w+) QUARTER OF (\d{4})", T)
        if m: out.append((f"beh_n_{m[2]}Q{O[m[1]]}" + ("c" if "CLARIF" in T else ""), "beh", "notice", f"{m[2]}Q{O[m[1]]}", d, t, link)); continue
        out += res("beh", T, d, t, link, "2013")
    for d, t, title, link, _ in load("kongsun"):
        T = title.upper(); link = link.split("/sehk/")[-1]
        m = re.search(r"GENERATION VOLUME OF .*?(YEAR ENDED 31 DECEMBER|JANUARY TO JUNE)(?: OF)? (\d{4})", T)
        if m: p = m[2] + ("H1" if "JUNE" in m[1] else "H2"); out.append((f"ks_n_{p}", "ks", "notice", p, d, t, link)); continue
        out += res("ks", T, d, t, link, "2014")
    return out
def res(c, T, d, t, link, frm):
    m = re.search(r"ANNOUNCEMENT OF (?:THE )?(?:UNAUDITED |AUDITED )?(ANNUAL|INTERIM) RESULTS FOR THE (?:SIX MONTHS|YEAR) ENDED (?:30 JUNE|31 DECEMBER) (\d{4})", T)
    if m and m[2] >= frm:
        p = m[2] + ("H1" if m[1] == "INTERIM" else "H2")
        return [(f"{c}_r_{p}" + ("b" if (d, p) in (("20200825", "2019H2"), ("20140331", "2013H2"), ("20170327", "2016H2")) else ""), c, "results", p, d, t, link)]
    if c == "beh" and re.search(r"FINANCIAL INFORMATION FOR THE YEAR|VOLUNTARY ANNOUNCEMENT BUSINESS UPDATE", T) and d >= "2024": return [(f"{c}_a_{d}", c, "alert", "", d, t, link)]
    if re.search(r"PROFIT (ALERT|WARNING)|REDUCTION IN LOSS", T) and d >= frm: return [(f"{c}_a_{d}", c, "alert", "", d, t, link)]
    return []

if __name__ == "__main__":
    L = items(); assert len({x[0] for x in L}) == len(L), "double names"
    pr = {("beh", "results"): 0, ("beh", "notice"): 1, ("beh", "alert"): 2, ("ks", "results"): 3, ("ks", "notice"): 4, ("ks", "alert"): 5}
    L.sort(key=lambda x: (pr[x[1], x[2]], x[4]))
    with open(HERE / "documents.csv", "w", newline="", encoding="utf8") as f:
        w = csv.writer(f); w.writerow(["name", "company", "kind", "period", "date", "time", "url"]); w.writerows((*x[:6], B + x[6]) for x in L)
    from collections import Counter; print(Counter((x[1], x[2]) for x in L), len(L), flush=True)
    if "--list" in sys.argv: raise SystemExit
    for i, x in enumerate(L, 1):
        if x[1:3] == ("ks", "alert"): continue                 # Kong Sun is a side member: its alerts are listed, not fetched
        p = DATA / "docs" / (x[0] + ".pdf")
        if p.exists(): continue
        if x[0] in HAVE: shutil.copy(SC / HAVE[x[0]], p); continue
        s, h, b = fetch(B + x[6], p); print(i, x[0], s, len(b), flush=True)
        if s != 200: raise SystemExit("STOPPED")
    print("DONE", flush=True)
