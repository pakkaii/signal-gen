"""build_inputs.py: psc.csv, pax.csv, emb.csv, guidance.csv from data/. No forecast is computed here."""
import csv, datetime as dt, pathlib, re, sys, warnings
warnings.filterwarnings("ignore"); sys.stdout.reconfigure(encoding="utf-8")
import pandas as pd
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent)); import read_docs as rd
H = pathlib.Path(__file__).resolve().parent; DATA = H / "data"; B = "https://aot.listedcompany.com/misc/"
D = dt.date.fromisoformat
def qe(y, k): return [dt.date(y - 1, 12, 31), dt.date(y, 3, 31), dt.date(y, 6, 30), dt.date(y, 9, 30)][k]
MONTHS = "OCT NOV DEC JAN FEB MAR APR MAY JUN JUL AUG SEP".split()

# ---- charge revenue: first presentation for each period (fiscal year, months)
res = {}
for f in (DATA).glob("newsset_*.html"):
    t = re.sub(r"<[^>]+>", "\n", f.read_text(encoding="utf-8", errors="replace"))
    for d, a in re.findall(r"(\d\d \w{3} \d{4})\s*\n[\s\n]*(Financial Statement (?:Yearly|Quarter)[^\n]*)", t):
        day = dt.datetime.strptime(d, "%d %b %Y").date(); m = day.month
        if "Revi" in a and "Reviewed" not in a: continue
        q = {2: 0, 5: 1, 8: 2, 11: 3}.get(m)
        if q is None: continue
        k = (day.year, q); res[k] = min(res.get(k, day), day)
for y, days in {2023: ["2023-02-10", "2023-05-12", "2023-08-11", "2023-11-20"], 2026: ["2026-02-12", "2026-05-14", "2026-08-13", "2026-11-23"]}.items():   # Quartr event list
    for q, d in enumerate(days): res.setdefault((y, q), D(d))
ytd = {}
for r in csv.DictReader(open(DATA / "decks.csv", encoding="utf-8")):
    day = r["file"][:8]; n = r["file"].lower(); d = dt.date(int(day[:4]), int(day[4:6]), int(day[6:]))
    if re.search(r"2q2012|2q13|3q2012|3q2013", n) or not r["psc_ytd"]: continue       # three-month decks: used only as a check
    if "fy2011" in n: continue
    q = 0 if "1q" in n else 1 if "6m" in n else 2 if "9m" in n else 3
    y = int(re.search(r"(\d{4}|\d\d)(?=\D*(-\d\d|-add)?\.pdf$)", re.sub(r"^\d{8}-", "", n).replace("1q2018", "1q2018"))[1]) if q != 3 else int(re.search(r"fy(\d{4})", n)[1])
    y = y + 2000 if y < 100 else y
    if (y, q) in ytd: continue
    ytd[(y, q)] = (float(r["psc_ytd"]), r["file"], r["page"], float(r["psc_year_ago_col"] or 0))
rows = []
for (y, q), v in sorted(ytd.items()):
    if q and (y, q - 1) not in ytd: print("no earlier part for", y, q); continue
    x = v[0] - (ytd[(y, q - 1)][0] if q else 0); ago = ytd.get((y - 1, q))
    note = "" if not ago or not v[3] or abs(v[3] / ago[0] - 1) < 0.01 else f"later deck shows {v[3]} a year ago against {ago[0]} first printed"
    rows.append([qe(y, q), round(x, 2), v[0], res.get((y, q), ""), B + "PRESN/" + v[1], v[2], note])
with open(H / "psc.csv", "w", newline="", encoding="utf-8") as fh:
    w = csv.writer(fh); w.writerow("period_end psc_m psc_ytd_m results_date source page note".split()); w.writerows(rows)
print("psc rows", len(rows), "| restated notes:", [r[0].isoformat() + " " + r[6] for r in rows if r[6]], "| no results date:", [str(r[0]) for r in rows if not r[3]])

# ---- yearly workbooks: monthly heads, sheet TOTAL, both fiscal years shown
def book(f):
    d = pd.read_excel(f, sheet_name=None, header=None); k = next(s for s in d if s.strip().upper() == "TOTAL"); d = d[k]; out = {}
    hdr = [(i, j, str(d.iat[i, j]).strip().upper()) for i in range(len(d)) for j in range(d.shape[1]) if "PASSENGER" in str(d.iat[i, j]).upper()]
    for i, j, t in hdr:
        kind = "int" if t.startswith("INTERNATIONAL PASS") else "dom" if t.startswith("DOMESTIC PASS") else None
        if not kind: continue
        yrs = [(c, int(re.search(r"FY\s*(\d{4})", str(d.iat[i + 2, c]))[1])) for c in range(j, d.shape[1]) if re.search(r"FY\s*\d{4}", str(d.iat[i + 2, c]))][:2]
        for (c, y), stop in zip(yrs, (yrs[1][0], d.shape[1])):
            names = {cc: str(d.iat[i + 4, cc]).strip().upper().replace(" ", "") for cc in range(c, stop)}
            emb = next(cc for cc, s in names.items() if s == "EMB."); tot = [cc for cc, s in names.items() if s == "TOTAL"][-1]
            for r in range(i + 5, min(i + 22, len(d))):
                lab = " ".join(str(x) for x in d.iloc[r, max(0, j - 1):j + 2]).upper(); m = next((q for q, s in enumerate(MONTHS) if s in lab), None)
                if m is None or "-" in lab: continue
                out[(kind, y, m, "emb")] = d.iat[r, emb]; out[(kind, y, m, "tot")] = d.iat[r, tot]
    return out
books = {}
for f in (DATA / "books").glob("*"):
    if "2011" in f.name or "2021" in f.name: continue
    y = int(re.search(r"(?:FY|fiscal-)(20\d\d)", f.name)[1]); books[y] = (f.name, book(f))
with open(H / "emb.csv", "w", newline="", encoding="utf-8") as fh:
    w = csv.writer(fh); w.writerow("period_end workbook intl_emb dom_emb intl_all dom_all file".split())
    for y in sorted(books):
        name, b = books[y]
        for yy in (y - 1, y):
            for q in range(4):
                s = [sum(float(b[(k, yy, m, c)]) for m in range(3 * q, 3 * q + 3)) for c in ("emb", "tot") for k in ("int", "dom")]
                w.writerow([qe(yy, q), y] + [int(x) for x in s] + [name])

# ---- traffic PDFs, as posted
lm = {}
for r in csv.DictReader(open(H / "requests_log.csv", encoding="utf-8")):
    if r["last_modified"]: lm[r["saved_as"].split("/")[-1]] = dt.datetime.strptime(r["last_modified"][5:16], "%d %b %Y").date()
F, Cal = {}, {}
for r in csv.DictReader(open(DATA / "traffic.csv", encoding="utf-8")):
    m = re.search(r"(Fiscal|Calendar)\s*Year\s*(\d{4})(?:\D{1,6}?(\d+)\s*Month)?", r["title"], re.I)
    if not m or not r["total"] or "LCC" in r["title"]: print("traffic file not read:", r["file"], "|", r["title"], r["total"]); continue
    y, n = int(m[2]), int(m[3] or 12); day = r["file"][:8]; d = dt.date(int(day[:4]), int(day[4:6]), int(day[6:]))
    if n % 3: print("title says", n, "months:", r["file"], r["title"]); continue
    pe = qe(y, n // 3 - 1) if m[1].lower() == "fiscal" else dt.date(y, n, 30 if n in (6, 9) else 31)
    if not 0 < (d - pe).days < 75: print("title and date do not fit:", r["file"], r["title"]); continue
    (F if m[1].lower() == "fiscal" else Cal)[pe] = (int(r["intl"]), int(r["dom"]), r["file"], d)
ends = [qe(y, q) for y in range(2012, 2027) for q in range(4)]
rows = []
def prev(p): return ends[ends.index(p) - 1]
for p in ends:
    y = p.year + (p.month > 9); q = [12, 3, 6, 9].index(p.month); got = None
    if p >= D("2025-12-31"):
        x = {D("2025-12-31"): (6357043 + 6791040 + 7768758, 4444601 + 4331910 + 4772245, "20260520-aot-analystmeetingpresentation6m2026.pdf"),
             D("2026-03-31"): (7797903 + 7357839 + 7269002, 5151339 + 4586165 + 4660151, "20260520-aot-analystmeetingpresentation6m2026.pdf"),
             D("2026-06-30"): (6383337 + 5543481 + 4972870, 4214873 + 3545955 + 3079934, "20260817-aot-analystmeetingpresentation9m2026.pdf"),
             D("2026-09-30"): (5771288 + 6074184 + 4991153, 3816507 + 3993585 + 3178586, "20261124-aot-analystmeetingpresentation-fy2026-en.pdf")}[p]
        n = p + dt.timedelta(25); rows.append([p, x[0], x[1], n, "assumed", "sum of three months, analyst meeting presentation", x[2]]); continue
    def need(S, a): return p in S and (a is None or a in S)
    for S, first, how in ((F, q == 0, "fiscal year to date"), (Cal, p.month == 3, "calendar year to date")):
        a = None if first else prev(p)
        if need(S, a):
            v, u = S[p], S[a] if a else (0, 0); got = [p, v[0] - u[0], v[1] - u[1], max(v[3], lm.get(v[2], v[3]) if (lm.get(v[2], v[3]) - v[3]).days > 3 else v[3]), "file name", how, v[2]]; break
    if not got and y in books and (y <= 2013 or 2022 <= y <= 2023):
        b = books[y][1]; got = [p] + [int(sum(float(b[(k, y, m, "tot")]) for m in range(3 * q, 3 * q + 3))) for k in ("int", "dom")] + ["", "", "workbook, base only", books[y][0]]
    if got: rows.append(got)
    elif p >= D("2013-12-31") and not 2020 <= p.year <= 2021: print("NO TRAFFIC for", p, "| fiscal", p in F, "calendar", p in Cal)
with open(H / "pax.csv", "w", newline="", encoding="utf-8") as fh:
    w = csv.writer(fh); w.writerow("period_end intl dom forecast_date date_from how source".split()); w.writerows(rows)
print("traffic rows", len(rows))
# signal against signal: PDFs against the workbooks of the same year, and last-modified dates
E2 = {(r["period_end"], r["workbook"]): r for r in csv.DictReader(open(H / "emb.csv", encoding="utf-8"))}
for r in rows:
    y = r[0].year + (r[0].month > 9); e = E2.get((r[0].isoformat(), str(y)))
    if e:
        a, b = r[1] / int(e["intl_all"]) - 1, r[2] / int(e["dom_all"]) - 1
        if max(abs(a), abs(b)) > 0.001: print("PDF against workbook", r[0], f"{a:+.2%} {b:+.2%}", r[5])
    f = r[6]
    if f in lm and r[4] == "file name" and abs((lm[f] - dt.date(int(f[:4]), int(f[4:6]), int(f[6:8]))).days) > 3: print("server date differs", r[0], f, lm[f])
with open(H / "guidance.csv", "w", newline="", encoding="utf-8") as fh:
    w = csv.writer(fh); w.writerow("fiscal_year kind value published from_day source".split())
    s = "https://investor.airportthai.co.th/misc/PRESN/20260520-aot-analystmeetingpresentation6m2026.pdf, labelled 'FY2026 Forecast (Feb 2026)' in the August deck; the last day of February is assumed as print date"
    w.writerow([2026, "pax_intl", 75080000, "2026-02-28", "", s]); w.writerow([2026, "pax_dom", 50870000, "2026-02-28", "", s])
    w.writerow([2026, "extra_income", 10000, "2026-02-20", "2026-06-20", "https://www.nationthailand.com/business/corporate/40062778 quoting the company: around THB 10 billion a year"])
