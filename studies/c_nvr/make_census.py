"""Census releases (PDF, as first printed) -> census.csv.
One-family houses, not seasonally adjusted, US less West (NVR builds in no Western state).
Row = one release: completions in the quarter's months in print, houses under construction at the end of the quarter before."""
import csv, datetime as dt, pathlib, re, subprocess
import pdfplumber
D = pathlib.Path("data/nrc"); M = "January February March April May June July August September October November December".split()
def run(f, a, b): return subprocess.run(["pdftotext", "-raw", "-f", str(a), "-l", str(b), str(f), "-"], capture_output=True).stdout.decode("utf8", "replace")
def table(pg, title):
    """last 13 months of table 'title': {(year, month): [12 values]}"""
    ws = sorted(pg.extract_words(keep_blank_chars=False), key=lambda w: (w["top"], w["x0"]))
    if [w for w in ws if w["text"] == title]: y0 = [w for w in ws if w["text"] == title][0]["top"]
    else: y0 = [a for a, b in zip(ws, ws[1:]) if a["text"] == "Not" and b["text"] == "seasonally"][0]["top"] - 6   # to 2016: both tables on one page, unadjusted below
    lines = []
    for w in ws:
        if w["top"] <= y0 + 5 or not re.sub(r"[.]", "", w["text"]): continue
        if lines and abs(lines[-1][0]["top"] - w["top"]) < 3.5: lines[-1].append(w)
        else: lines.append([w])
    out, year = {}, None
    for ln in lines:
        ln.sort(key=lambda w: w["x0"]); toks = []
        for w in ln:
            if toks and w["x0"] - toks[-1][2] < 1.6 and re.fullmatch(r"[\d,.]+", w["text"]) and re.fullmatch(r"[\d,.]+", toks[-1][0]):
                toks[-1] = [toks[-1][0] + w["text"], toks[-1][1], w["x1"]]
            else: toks.append([w["text"], w["x0"], w["x1"]])
        words = [t[0].strip(".") for t in toks if t[0].strip(".")]
        if len(words) == 1 and re.fullmatch(r"20\d\d", words[0]): year = int(words[0]); continue
        if words and re.fullmatch(r"20\d\d:", words[0]): year = int(words[0][:4]); words = words[1:]      # to 2016: "2013: January"
        if words and words[0] in ("p", "Source:"): break
        if words and words[0] in M and year:
            v = [float(x.replace(",", "")) for x in words[1:] if re.fullmatch(r"[\d,]*\.\d", x)]
            assert len(v) in (11, 12), (title, words)      # the total (not used) is sometimes mixed up with the dotted line
            v = [None] * (12 - len(v)) + v
            assert abs(v[1] - v[5] - v[7] - v[9] - v[11]) <= 0.35, (title, words, "regions do not add up")
            out[(year, M.index(words[0]) + 1)] = v
    return out
def back(y, m, k): i = y * 12 + m - 1 - k; return i // 12, i % 12 + 1
rows = []
for f in sorted(D.glob("newresconst_*.pdf")):
    y, m = int(f.stem[-6:-2]), int(f.stem[-2:])
    first = run(f, 1, 1)
    d = re.search(r"(" + "|".join(M).upper() + r")\s+(\d{1,2}),\s+(20\d\d)", first.upper())
    date = dt.date(int(d[3]), [x.upper() for x in M].index(d[1]) + 1, int(d[2]))
    pages = {t: next(p for p in range(2, 13) if re.search(rf"Table {t[0]}(b|\. New)", run(f, p, p))) for t in ("4b", "5b")}
    with pdfplumber.open(f) as p: tb = {t: table(p.pages[pages[t] - 1], t) for t in pages}
    n = (m - 1) % 3 + 1                      # months of the quarter in print
    comp = [tb["5b"][back(y, m, k)] for k in range(n)]; uc = tb["4b"][back(y, m, n)]
    c = sum(v[1] - v[11] for v in comp); u = uc[1] - uc[11]
    rows.append([f"{y}Q{(m-1)//3+1}", f"{y}-{m:02d}", n, date, round(c, 1), round(u, 1), round(c / u, 5), f.name, pages["4b"], pages["5b"]])
    print(rows[-1])
w = csv.writer(open("census.csv", "w", newline="", encoding="utf8"))
w.writerow("quarter,release_month,months_in_print,release_date,completions_k,under_construction_k,pace,file,page_4b,page_5b".split(",")); w.writerows(rows)
