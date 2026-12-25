"""Scores the frozen forecast on the enlarged history (frozen_amendment.json). Uses score.py's own functions; changes none of its files.
Extra inputs: revenue_early.csv, guidance_early.csv, early_traffic_early.csv, and Eurocontrol files kept in data/."""
import csv, datetime as dt, random, statistics as st, sys
import xlrd
import score as s

def issue(fn, col, months=range(1, 13)):
    """one column of actual units from a dated Eurocontrol follow-up file"""
    sh = xlrd.open_workbook(fn).sheet_by_name("italy_li"); y = int(str(sh.cell_value(2, col))[:4]); assert "Actual" in sh.cell_value(2, col)
    return {(y, m): sh.cell_value(3 + m, col) for m in months}

def cols(fn):
    sh = xlrd.open_workbook(fn).sheet_by_name("italy_li")
    return {int(str(v)[:4]): c for c, v in enumerate(sh.row_values(2)) if "Actual" in str(v) and str(v)[:4].isdigit()}

A, B = "data/mon_2017_07.xls", "data/mon_2018_09.xls"
s.su.update(issue(A, cols(A)[2015])); s.su.update(issue(B, cols(B)[2016])); s.su.update(issue(B, cols(B)[2017]))
JAN = {"issue of October 2018": issue(B, cols(B)[2018], [1])[2018, 1], "today's file": s.su[2018, 1]}
for r in csv.DictReader(open("data/unit_rates_sheet.csv", encoding="utf-8")):
    if r["Entity_Name"] == "Italy" and r["Entity_Type"] == "ECZ" and 2015 <= int(r["Year"]) <= 2017:
        s.rate[int(r["Year"])] = round(float(r["Unit_Rate_EUR"]), 2); s.plan[int(r["Year"])] = round(float(r["SU_UR"]))
for r in s.rd("revenue_early.csv"):
    s.ytd[r["period"]] = float(r["ytd_eur_m"]); s.rel[r["period"]] = dt.date.fromisoformat(r["release_date"])
s.rev.clear()
for p, v in s.ytd.items():
    y, k = s.q(p)
    if k == 1: s.rev[p] = v
    elif s.lab(y, k - 1) in s.ytd: s.rev[p] = v - s.ytd[s.lab(y, k - 1)]
old_rd = s.rd
s.rd = lambda f: old_rd(f) + (old_rd(f.replace(".csv", "_early.csv")) if f in ("guidance.csv", "early_traffic.csv") else [])
ALL = ["MAIN", "S1", "S2", "S3"] + s.RIV + s.CO
SEEN = ["2019Q1", "2019Q2", "2019Q3", "2019Q4", "2026Q3"]
DATED = ["2018Q2", "2018Q3", "2019Q1", "2019Q2", "2019Q4", "2025Q4"]

def build(jan):
    s.su[2018, 1] = JAN[jan]; s.ratio.clear()
    s.ratio.update({p: v * 1e6 / (s.units(p) * s.rate[s.q(p)[0]]) for p, v in s.rev.items() if s.units(p)})
    F = {p: s.forecasts(p) for p in sorted(s.rev) if p >= "2017Q1"}
    s.F = {p: f for p, f in F.items() if f and "MAIN" in f}
    return [p for p in s.F if not "2020Q1" <= p <= "2023Q4"]

def closer(p, hard):
    c = [s.miss(p, n) for n in s.CO if n in s.F[p]]; return min(c) if c else s.miss(p, hard)

def closer_all(p, hard):
    return min(closer(p, hard), s.miss(p, hard))

def flips(name, ps, rival):
    w = [s.miss(p, "MAIN") < rival(p) for p in ps]; l8 = sum(w[-8:]); n = len(ps)
    print(f"  {name}: won {sum(w)} of {n} ({sum(w)/n:.0%}), last 8: {l8}; lost: {[p for p, x in zip(ps, w) if not x]}")
    print(f"     one older win turned into a loss: {(sum(w)-1)/n:.0%}, last 8 {l8}; one recent win turned: {(sum(w)-1)/n:.0%}, last 8 {l8-1}; narrowest wins: "
          + ", ".join(f"{p} by {d:.2f} points" for d, p in sorted((rival(p) - s.miss(p, 'MAIN'), p) for p, x in zip(ps, w) if x)[:3]))

if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    c = build("issue of October 2018"); new = [p for p in c if p < "2020"]; old = [p for p in c if p >= "2024"]
    hard = min((n for n in s.RIV if s.avg(c, n) is not None), key=lambda n: s.avg(c, n))
    print("counted:", len(c), c, "\nhardest simple forecast on them:", hard, "\nratio:", {p: round(v, 4) for p, v in sorted(s.ratio.items())})
    print("\nquarter  reported " + " ".join(f"{n[:14]:>14s}" for n in ALL) + "   lead(days)")
    with open("periods_all_public.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh); w.writerow(["period", "reported_eur_m", "ratio_from", "forecast_date", "release_date", "lead_days"] + ALL)
        for p, f in s.F.items():
            ld = (s.rel[p] - s.fdate(p)).days
            print(p, f"{s.rev[p]:9.1f}", " ".join(f"{(f[n]/s.rev[p]-1)*100:+13.2f}%" if n in f else " " * 14 for n in ALL), ld)
            w.writerow([p, round(s.rev[p], 1), f["last"], s.fdate(p), s.rel[p], ld] + [round(f[n], 1) if n in f else "" for n in ALL])
    print("middle lead, days:", st.median((s.rel[p] - s.fdate(p)).days for p in c), " new quarters:", st.median((s.rel[p] - s.fdate(p)).days for p in new), " shortest:", min((s.rel[p] - s.fdate(p)).days for p in c))
    sets = [("ALL COUNTED", c), ("new quarters alone", new), ("the old quarters", old), ("last 8", c[-8:]), ("without quarters seen beforehand", [p for p in c if p not in SEEN]), ("dated proof only", [p for p in c if p in DATED])]
    for n, ps in sets: s.table(n, ps, hard)
    print("\nwins, last 8 and one flipped quarter")
    for n, ps in sets[:3] + sets[4:5]:
        print(n); flips("simple", ps, lambda p: s.miss(p, hard)); flips("company number where given", ps, lambda p: closer(p, hard)); flips("closest of company number and simple", ps, lambda p: closer_all(p, hard))
    print("\nleave one out: ratio of MAIN's miss to the hardest's", {x: round(s.avg([p for p in c if p != x], "MAIN") / s.avg([p for p in c if p != x], hard), 2) for x in c})
    for nm, rv in (("simple", lambda p: s.miss(p, hard)), ("company number", lambda p: closer(p, hard))):
        random.seed(1); t = [sum(abs(s.F[p]["MAIN"] * (1 + random.gauss(0, .01)) / s.rev[p] - 1) * 100 < rv(p) for p in c) for _ in range(5000)]
        print("with 1% random error,", nm, ": middle wins", st.median(t), "of", len(c), " share of trials with 70% or more", round(sum(x >= .7 * len(c) for x in t) / len(t), 2))
    print("\n######## with today's January 2018 value"); c2 = build("today's file")
    for p in ("2018Q1", "2018Q2", "2019Q1", "2019Q2"): print(p, {n: f"{(s.F[p][n]/s.rev[p]-1)*100:+.2f}%" for n in ("MAIN", "S1", hard)})
    s.table("ALL COUNTED, today's January 2018", c2, hard); s.table("new quarters, today's January 2018", [p for p in c2 if p < "2020"], hard)
