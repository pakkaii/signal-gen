"""Scores the frozen rules (frozen_choices.json). Reads va_counts.csv, va_files.csv, closings.csv, guidance.csv and ../c_nvr/census.csv.
Run: python -X utf8 score.py            (--test uses invented closings, to check the code before any figure is collected)"""
import csv, datetime as dt, email.utils, json, math, pathlib, random, sys
H = pathlib.Path(__file__).parent; Z = json.load(open(H / "frozen_choices.json", encoding="utf8")); K = Z["constants"]
LAM, LAM2, D, SG, SU, G = K["lag"], K["lag_two_months"], K["drift"], K["spread_guided"], K["spread_unguided"], K["growth_spread"]
rd = lambda f: list(csv.DictReader(open(f, encoding="utf8"))); num = lambda x: float(x) if x not in ("", None) else None
ix = lambda q: int(q[:4]) * 4 + int(q[5]) - 1; nm = lambda i: f"{i // 4}Q{i % 4 + 1}"; day = dt.date.fromisoformat
B6 = ["NVR", "MHO", "CCS", "PHM", "DHI", "TMHC"]; FYEND = {b: 3 for b in B6}; FYEND["DHI"] = 2       # last quarter of the business year: December, or September
va, post = {}, {}
for r in rd(H / "va_files.csv"): post[r["period"]] = email.utils.parsedate_to_datetime(r["posted_last_modified"]).date()
for r in rd(H / "va_counts.csv"): va[r["period"]] = {b: num(r[b]) for b in B6}
def loans(b, i, two=False):
    """(loans in quarter i, day the last file needed was posted)"""
    q = nm(i); m = [f"{q[:4]}-{(int(q[5]) - 1) * 3 + k:02d}" for k in (1, 2, 3)]; m = m[:2] if two else m
    if q in va and not two: return va[q][b], post[q]
    if all(x in va for x in m) and all(va[x][b] is not None for x in m): return sum(va[x][b] for x in m), max(post[x] for x in m)
    return None, None
cen = {(ix(r["quarter"]), int(r["months_in_print"])): (float(r["completions_k"]), day(r["release_date"])) for r in rd(H.parent / "c_nvr" / "census.csv")}
C, BK, REL = {}, {}, {}
if "--test" in sys.argv:
    random.seed(1); g = []
    for b in B6:
        for i in range(ix("2015Q4"), ix("2026Q3") + 1):
            C[b, i] = 1000 * math.exp(random.gauss(0, .1)); BK[b, i] = 2000 * math.exp(random.gauss(0, .1)); y, m = divmod(i + 1, 4); REL[b, i] = dt.date(y, m * 3 + 1, 25)
            if b in ("DHI", "PHM"): g.append(dict(builder=b, for_quarter=nm(i), kind="q", low=950, high=1050, print_date=str(dt.date(i // 4, i % 4 * 3 + 1, 25))))
            if b == "CCS": g.append(dict(builder=b, for_quarter=nm(i), kind="fy", low=3900, high=4200, print_date=str(dt.date(i // 4, i % 4 * 3 + 1, 25))))
else:
    for r in rd(H / "closings.csv"):
        k = r["builder"], ix(r["quarter"]); C[k] = num(r["closings"]); BK[k] = num(r["backlog_end"]); REL[k] = day(r["release_date"])
    g = rd(H / "guidance.csv")
GD = {(r["builder"], ix(r["for_quarter"]), r["kind"]): (float(r["low"]), float(r["high"]), day(r["print_date"])) for r in g}
EARLY = set(Z["builders_before_2020"]); c = lambda b, i: C.get((b, i))
def forecast(b, i):
    """all forecasts of builder b for quarter i, or None if an input is missing"""
    need = [c(b, i - k) for k in range(1, 6)]
    if None in need or (i < ix("2020Q1") and b not in EARLY): return None
    y, l, y1 = c(b, i - 4), c(b, i - 1), c(b, i - 5); res = REL.get((b, i)); o, f = {}, {}
    o["last quarter"] = l; o["year ago"] = y; o["year ago x latest growth"] = y * l / y1; o["half year ago, half last quarter"] = (y + l) / 2
    bl, by, b2 = BK.get((b, i - 1)), BK.get((b, i - 5)), BK.get((b, i - 2))
    gr = o["year ago x latest growth"]
    o["backlog x year-ago share"] = bl * y / by if bl and by else gr            # stand-in where the backlog was not printed
    o["backlog x last share"] = bl * l / b2 if bl and b2 else gr
    A = o["average of backlog and growth"] = (o["backlog x year-ago share"] + gr) / 2
    q, cv, fy = GD.get((b, i, "q")), GD.get((b, i, "conv")), GD.get((b, i, "fy")); mid = hi = None; how = ""
    if q: mid, hi, how = (q[0] + q[1]) / 2, q[1], "quarter"
    elif cv and bl: mid, hi, how = bl * (cv[0] + cv[1]) / 2, bl * cv[1], "share of backlog"
    n = (i - FYEND[b] - 1) % 4                                                  # quarters of the business year already done
    sp = None
    if fy:
        done = sum(c(b, i - k) for k in range(1, n + 1)); rest = (fy[0] + fy[1]) / 2 - done
        sp = rest * y / sum(c(b, i - 4 + k) for k in range(0, 4 - n)) if all(c(b, i - 4 + k) for k in range(0, 4 - n)) else None
        if mid is None and n == 3: mid, hi, how = rest, fy[1] - done, "year less done"
    B = o["best available"] = mid if mid else A
    o["best available, year forecast spread"] = mid if mid else (sp or A)
    guided = mid is not None
    if guided: o["company forecast, middle"] = mid; o["company forecast, top end"] = hi
    if sp: o["year forecast spread"] = sp
    # the signal
    v, pv = loans(b, i); base = [loans(b, i - k) for k in range(1, 5)]; two = False
    v2, p2 = loans(b, i, True); base2 = [loans(b, i - k, True) for k in range(1, 5)]
    E = lambda lam: sum((1 - lam) * c(b, i - k) + lam * c(b, i - k - 1) for k in range(1, 5))
    if v is None or any(x[0] is None for x in base): return None
    def implied(n, s, lam): return (n * E(lam) / s - lam * l) / (1 - lam), (1 / n + 1 / s) / (1 - lam) ** 2 + D ** 2
    full = implied(v, sum(x[0] for x in base), LAM); has2 = v2 is not None and all(x[0] is not None for x in base2)
    part = implied(v2, sum(x[0] for x in base2), LAM2) if has2 else None
    dates = [x[1] for x in base] + [pv]; S = SG if guided else SU
    blend = lambda im: B * (im[0] / B) ** (S ** 2 / (S ** 2 + im[1]))
    day_ok = lambda ds: res and (res - max(ds)).days >= Z["days_before_results"]
    ok3 = day_ok(dates); ok2 = bool(has2) and day_ok([x[1] for x in base2] + [p2]) and day_ok([x[1] for x in base])
    use = part if (not ok3 and ok2) else full
    f["MAIN"] = blend(use); f["_w"] = S ** 2 / (S ** 2 + use[1]); f["_implied"] = use[0]
    va4 = loans(b, i - 4)[0]; g4 = v / va4 - 1; f["S1 year ago x shrunk loan growth"] = y * (1 + G ** 2 / (G ** 2 + 1 / v + 1 / va4 + D ** 2) * g4)
    f["S2 main with two months"] = blend(part) if part else f["MAIN"]; f["S3 last quarter x loan change"] = l * v / loans(b, i - 1)[0]
    f["(info) loans alone"] = full[0]
    m = next(m for m in (2, 1) if (i, m) in cen and (i - 4, m) in cen); cg = cen[i, m][0] / cen[i - 4, m][0]
    o["year ago x national completions growth"] = y * cg; im = (y * cg, use[1]); o["main with national completions instead"] = blend(im)
    last = max([x[1] for x in (base2 if use is part else base)] + [p2 if use is part else pv, REL[b, i - 1]] + ([q[2]] if q else []))
    return dict(b=b, i=i, y=c(b, i), o=o, f=f, guided=guided, how=how, ok=bool(ok3 or ok2), months=2 if use is part and use is not full else 3, date=last, res=res)
R = [x for i in range(ix("2017Q1"), ix("2026Q4") + 1) for b in B6 if (x := forecast(b, i))]
def table(name, rows, show=True):
    rows = [r for r in rows if r["y"]]
    if not rows: print(f"\n== {name}: none"); return
    miss = lambda p, r: abs(p / r["y"] - 1); common = [k for k in rows[0]["o"] if all(k in r["o"] for r in rows)]
    dates = sorted({r["i"] for r in rows}); av = lambda k, rr, w: sum(miss(r[w][k], r) for r in rr) / len(rr)
    dav = lambda k, w, ds=dates: sum(av(k, [r for r in rows if r["i"] == d], w) for d in ds) / len(ds)
    rv = sorted(common, key=lambda k: av(k, rows, "o")); hard = rv[0]
    print(f"\n== {name}: {len(rows)} builder-quarters, {len(dates)} quarter dates; hardest rival: {hard}")
    if show:
        for k in rv: print(f"   rival {k:42s} {av(k, rows, 'o'):7.2%}   each date once {dav(k, 'o'):7.2%}")
    l8 = dates[-8:]; r8 = [r for r in rows if r["i"] in l8]
    for v in [k for k in rows[0]["f"] if k[0] != "_"]:
        for h in dict.fromkeys([hard, "best available", "best available, year forecast spread"]):
            if v != "MAIN" and h != hard: continue
            w = sum(miss(r["f"][v], r) < miss(r["o"][h], r) for r in rows); w8 = sum(miss(r["f"][v], r) < miss(r["o"][h], r) for r in r8)
            dm = lambda d: (av(v, [r for r in rows if r["i"] == d], "f"), av(h, [r for r in rows if r["i"] == d], "o"))
            wd = sum(a < b for a, b in map(dm, dates)); wd8 = sum(a < b for a, b in map(dm, l8))
            print(f"   {v:36s} {av(v, rows, 'f'):6.2%} v {av(h, rows, 'o'):6.2%} [{h}] won {w}/{len(rows)}, last 8 dates {w8}/{len(r8)} ({av(v, r8, 'f'):.2%} v {av(h, r8, 'o'):.2%})"
                  f" | dates once {dav(v, 'f'):6.2%} v {dav(h, 'o'):6.2%}, won {wd}/{len(dates)}, last 8 {wd8}/{len(l8)}")
cnt = [r for r in R if r["ok"] and not ix("2020Q1") <= r["i"] <= ix("2023Q4")]
info = [r for r in R if not r["ok"] and r["y"] and not ix("2020Q1") <= r["i"] <= ix("2023Q4")]
if __name__ == "__main__":
    table("COUNTED POOL", cnt); table("COUNTED, builder-quarters WITH a company forecast", [r for r in cnt if r["guided"]]); table("COUNTED, builder-quarters WITHOUT one", [r for r in cnt if not r["guided"]])
    table("Counted 2017 to 2019", [r for r in cnt if r["i"] < ix("2020Q1")], False); table("Counted 2025 on", [r for r in cnt if r["i"] > ix("2023Q4")], False)
    table("Counted without NVR and M/I (seen beforehand)", [r for r in cnt if r["b"] not in ("NVR", "MHO")], False)
    for b in B6: table("Counted, " + b, [r for r in cnt if r["b"] == b], False)
    table("INFORMATION: file not shown to be in print on time", info, False); table("INFORMATION: counted plus information", cnt + info, False)
    if "--test" not in sys.argv:
        rv = list(R[0]["o"]); w = csv.writer(open(H / "forecasts.csv", "w", newline="", encoding="utf8"))
        w.writerow("builder quarter counted guided guidance_kind months_used forecast_date results_date lead_days actual weight".split() + [k for k in R[0]["f"] if k != "_w"] + rv + ["company forecast"])
        for r in R:
            if ix("2020Q1") <= r["i"] <= ix("2023Q4"): continue
            w.writerow([r["b"], nm(r["i"]), int(r["ok"]), int(r["guided"]), r["how"], r["months"], r["date"], r["res"] or "", (r["res"] - r["date"]).days if r["res"] else "", r["y"] or "", round(r["f"]["_w"], 3)]
                       + [round(r["f"][k]) for k in r["f"] if k != "_w"] + [round(r["o"][k]) if k in r["o"] else "" for k in rv] + [round(r["o"].get("company forecast, middle", 0)) or ""])
