"""Forward test: saves Meridian's half-year New Zealand energy margin once the December (or June) monthly report is out. Method: frozen_choices.json, by the same code as the test (score.py); nothing is fitted.

    python forecast_live.py --check                   # rebuilds the scored halves and re-reads four saved reports; must say "0 differ" twice
    python forecast_live.py 2027H1                    # July to December 2026: one page and one report downloaded, then the forecast
    python forecast_live.py 2026H1 --rehearse         # dry run on a saved report: no request, nothing saved

Periods are Meridian's financial halves: 2027H1 = July to December 2026. NZ$ million. Appends to live_forecasts.csv; never overwrites a saved row.
The monthly table stays in data/ (the site's terms allow one private copy)."""
import argparse, csv, datetime as dt, html, os, pathlib, re, sys
H = pathlib.Path(__file__).resolve().parent; os.chdir(H)      # score.py reads its files from here
import extract as x, net, score as s
OUT = H / "live_forecasts.csv"; SITE = "https://www.meridianenergy.co.nz"; PAGE = SITE + "/about-us/investors/reports/operating-reports"
KEEP = ["MAIN", "S1", "S2", "S3", "last_half", "year_ago", "year_ago_x_growth", "avg_two_years", "guidance"]      # the three on generation stay out: volumes could be worked back
LINES = "ret ret_p nzas deriv whs_p ret_supply cost_retail cost_whs cost_fin bess cost_bess dr gen gen_p acq acq_cost acq_spot closeouts".split()
OPT = {"bess", "cost_bess", "dr"}      # lines that exist only since 2024 or 2025
ADD = "ret nzas deriv ret_supply gen acq".split()      # volumes: five months + December = six months


def read(n):
    """six values of each line of a saved report (month, year ago, two months before, total, total a year ago) and the names of all rows with a unit"""
    got, names = {}, set()
    for _, t in x.text_rows(n):
        m = re.match(r"(.*?)\((GWh|\$/MWh|\$NZ/MWh|\$NZ ?m|\$m)\)(.*)", t, re.I)
        if not m: continue
        names.add(re.sub(r"[^a-z]", "", m[1].lower())); v = x.nums(m[3])
        for k, pat in x.KEYS:
            if k not in got and re.match(pat, re.sub(r"\s+", " ", t)):
                if len(v) == 6: got[k] = v
                elif k in OPT: got[k] = None
    return got, names


def printed(n, p):
    """the print date; the report must name the right month"""
    y = int(p[:4]) - (p[4:] == "H1"); mon = "DECEMBER" if p[4:] == "H1" else "JUNE"
    import pdfplumber
    with pdfplumber.open(H / "data/mor" / (n + ".pdf")) as d: t = re.sub(r"\s+", " ", " ".join(q.extract_text() or "" for q in d.pages)).upper()
    c = re.findall(rf"OPERATING REPORT FOR {mon} {y} (\d{{1,2}} [A-Z]+ 20\d\d)", t); span = 6 if p[4:] == "H1" else 12
    if not c:      # older layout: no date in the footer, so the commonest date in the seven weeks after the half
        end = dt.datetime.strptime(f"{31 if span == 6 else 30} {mon} {y}", "%d %B %Y")
        for z in re.findall(r"\b(\d{1,2} (?:JANUARY|FEBRUARY|JULY|AUGUST) 20\d\d)\b", t):
            if 0 < (dt.datetime.strptime(z, "%d %B %Y") - end).days < 49: c.append(z)
    if not c or not re.search(rf"{mon} {y}", t): sys.exit(f"cannot confirm that the report is for {mon} {y}, or its date; nothing saved")
    if not re.search(rf"{span} MONTHS TO", t): sys.exit(f"no '{span} months to' column; nothing saved")
    return dt.datetime.strptime(max(set(c), key=c.count), "%d %B %Y").date()


def stem(p): return f"m_{int(p[2:4]) - (p[4:] == 'H1'):02d}{'12' if p[4:] == 'H1' else '06'}"


def links(t, p):
    y = int(p[:4]) - (p[4:] == "H1"); mon = "december" if p[4:] == "H1" else "june"; L = dict.fromkeys(html.unescape(u) for u in re.findall(r'<a[^>]*href="([^"]+\.pdf[^"]*)"', t, re.I))
    return [u for u in L if mon in u.split("/")[-1].lower() and str(y) in u.split("/")[-1]]


def rows(p, got, day):
    y = int(p[:4]); sp = 6 if p[4:] == "H1" else 12; blank = dict.fromkeys(s.L[0], "")
    return [dict(blank, report=stem(p)[2:] + c, printed=day.isoformat(), span=sp, year=y - j, **{k: got[k][4 + j] if k in got else "" for k in LINES}) for j, c in ((0, ""), (1, "c"))]


def check():
    n = bad = 0
    for r in csv.DictReader(open("periods.csv", encoding="utf-8")):
        f = s.forecasts(r["period"])
        for k in KEEP:
            w = r.get(k + "_miss_pct", ""); g = f"{(f[k] / s.rep[r['period']][1] - 1) * 100:.1f}" if k in f else ""; n += 1; bad += g != w
    print("scored halves:", n, "values rebuilt,", bad, "differ"); n = bad = 0
    for p in ("2025H1", "2026H1", "2026H2"):
        got, _ = read(stem(p)); own = {r["report"]: r for r in s.L}
        for r in rows(p, got, s.own_report(p)):
            for k in LINES:
                o = own[r["report"]][k]
                if o == "": continue
                n += 1; d = r[k] == "" or abs(float(o) - r[k]) > 1e-9; bad += d
                if d: print("  differs", r["report"], k)
    print("table read again from three saved reports:", n, "values,", bad, "differ")


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("half", nargs="?"); ap.add_argument("--check", action="store_true"); ap.add_argument("--rehearse", action="store_true"); a = ap.parse_args(); sys.stdout.reconfigure(encoding="utf-8")
    if a.check: return check()
    p = a.half or ""; today = dt.date.today()
    if not re.fullmatch(r"20\d\dH[12]", p): ap.error("give a financial half such as 2027H1 (July to December 2026)")
    n = stem(p); last = s.back(p, 1); end = dt.date(int(p[:4]) - 1, 12, 31) if p[4:] == "H1" else dt.date(int(p[:4]), 6, 30); src = "saved file"
    if last not in s.rep: sys.exit(f"add {last}'s reported margin to margin.csv first; nothing saved")
    if not a.rehearse:
        if today <= end: sys.exit(f"{p} has not ended; nothing saved")
        if p in s.rep: sys.exit(f"{p} is already reported; nothing saved")
        if today > end + dt.timedelta(days=48): sys.exit("the results may already be out: too late, nothing saved")
        if OUT.exists() and any(r["period"] == p for r in csv.DictReader(open(OUT, encoding="utf-8"))): sys.exit(f"{p} is already saved; nothing changed")
        def get(url, dest, again):
            st, _, b = net.fetch(url, H / "data" / dest, refresh=again)
            if st in (401, 403, 418, 429): sys.exit(f"refused by the server ({st}): stop, do not retry. Nothing saved")
            if st != 200 or not b: sys.exit(f"{url} answered {st}; nothing saved")
            return b
        L = links(get(PAGE, f"live/list_{today}.html", True).decode("utf-8", "replace"), p)
        if not L: sys.exit(f"the report for {p} is not on Meridian's page yet; nothing saved")
        if len(L) > 1: sys.exit(f"{len(L)} files could be the report: {[u.split('/')[-1] for u in L]}; nothing saved")
        u = L[0] if L[0].startswith("http") else SITE + L[0]
        if not u.startswith(SITE + "/"): sys.exit("the report is on another site; nothing saved")
        if not get(u, f"mor/{n}.pdf", False).startswith(b"%PDF"): sys.exit("the file is not a PDF; nothing saved")
        src = "Meridian Energy, monthly operating report"
    got, names = read(n); miss = [k for k in LINES if k not in got and k not in OPT or k in got and got[k] is None]
    if miss: sys.exit(f"lines not found in the table: {miss}. Read the report by eye; nothing saved")
    day = printed(n, p)
    # 1. rows never seen in the two reports before it
    m = int(n[2:4]) * 12 + int(n[4:6]) - 1; prev = f"m_{(m - 1) // 12:02d}{(m - 1) % 12 + 1:02d}"; ya = f"m_{(m - 12) // 12:02d}{(m - 12) % 12 + 1:02d}"
    g1, n1 = read(prev); _, n2 = read(ya); new = names - n1 - n2; gone = n1 - names
    if gone: print("NOTE: rows no longer in the table:", sorted(gone))
    if new and not a.rehearse: sys.exit(f"NEW ROWS in the table: {sorted(new)}. They may belong in the margin: ask the owner. Nothing saved")
    if new: print("NOTE: new rows:", sorted(new))
    # 2. five months + December = six months
    off = [k for k in ADD if k in g1 and abs(g1[k][4] + got[k][0] - got[k][4]) > max(5, .01 * got[k][4])]; ok = [k for k in ADD if k in g1]
    print(f"months add up for {len(ok) - len(off)} of {len(ok)} volumes" + (f"; not for {off}" if off else ""))
    # 3. last year's column against the report printed a year ago
    own = next(r for r in s.L if r["report"] == ya[2:]); chg = [k for k in LINES if own[k] != "" and k in got and abs(got[k][5] - float(own[k])) > max(.5, .01 * abs(float(own[k])))]
    print(f"last year's column agrees with last year's report on {len(LINES) - len(chg)} of {len(LINES)} lines" + (f"; not on {chg}" if chg else ""))
    if not a.rehearse and (len(ok) < 5 or off or len(chg) > 2): sys.exit("the table was not read cleanly or was changed: check it by eye. Nothing saved")
    s.L[:] = [r for r in s.L if r["report"] not in (n[2:], n[2:] + "c")] + rows(p, got, day); f = s.forecasts(p); assert f["_"][1] == last and f["_"][2] == "full", f["_"]
    print("report printed", day, " formula base:", last, " carried forward: NZ$", round(f["MAIN"] - f["S3"], 1), "m")
    if a.rehearse and p in s.rep: print("reported:", s.rep[p][1], f" our miss {f['MAIN'] / s.rep[p][1] - 1:+.2%}, plain sum {f['S3'] / s.rep[p][1] - 1:+.2%}, last half {f['last_half'] / s.rep[p][1] - 1:+.2%}")
    if not .4 < f["MAIN"] / f["last_half"] < 1.8: sys.exit(f"the forecast ({f['MAIN']:.0f}) looks impossible: check the file. Nothing saved")
    row = dict(saved_utc=dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"), period=p, months=f"Jul-Dec {end.year}" if p[4:] == "H1" else f"Jan-Jun {end.year}", report_printed=day.isoformat(), base_half=last, **{k: round(f[k], 1) if k in f else "" for k in KEEP}, unit="NZ$ million", source=src)
    if a.rehearse: return print("REHEARSAL, nothing saved:", row)
    first = not OUT.exists()
    with open(OUT, "a", newline="", encoding="utf-8") as h: w = csv.DictWriter(h, list(row)); first and w.writeheader(); w.writerow(row)
    print("SAVED", row)
    print("Verdict of the test: worth building against the simple forecasts (12 of 14 won), caution against the plain sum of the same table (7 of 14).")


if __name__ == "__main__": main()
