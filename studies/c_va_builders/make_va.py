"""VA lender files -> va_counts.csv: PURCHASE loans guaranteed, by builder's lending arm, per file (quarter or month).
Only visible sheets are read. Also va_files.csv: the dates that show when each file existed and was posted."""
import csv, pathlib, re, collections
import openpyxl, pdfplumber
H = pathlib.Path(__file__).parent
NAMES = {"NVR": r"^NVR MORTG", "MHO": r"^M/?I FINANCIAL", "CCS": r"^INSPIRE HOME LOANS", "PHM": r"^PULTE MORTGAGE",
         "DHI": r"^DHI MORTGAGE", "TMHC": r"^TAYLOR MORRISON"}
def rows_xlsx(f):
    wb = openpyxl.load_workbook(f, data_only=True); p = wb.properties
    s = [w for w in wb if w.sheet_state == "visible" and "purchase" in w.title.lower()]
    assert len(s) == 1, (f, [(w.title, w.sheet_state) for w in wb])
    it = list(s[0].iter_rows(values_only=True)); h = next(i for i, r in enumerate(it[:12]) if r and any(re.search(r"(?i)lender", str(c or "")) for c in r) and any(re.search(r"(?i)loans", str(c or "")) for c in r))
    head = [str(c or "").replace("\n", " ").strip().lower() for c in it[h]]
    ln = next(i for i, c in enumerate(head) if "lender" in c and "rank" not in c)
    lc = next(i for i, c in enumerate(head) if re.search(r"loans|number|count|volume", c) and "avg" not in c and "amount" not in c and "lender" not in c)
    out = [(re.sub(r"\s+", " ", str(r[ln])).strip().upper(), r[lc]) for r in it[h + 1:] if r[ln]]
    return out, p.created, p.modified, "|".join(head)
def rows_pdf(f):
    out = []
    with pdfplumber.open(f) as pdf:
        md = pdf.metadata
        for pg in pdf.pages:
            ws = sorted(pg.extract_words(), key=lambda w: (w["top"] + w["bottom"]) / 2); L = []
            for w in ws:
                y = (w["top"] + w["bottom"]) / 2
                if L and abs(L[-1][0] - y) < 3: L[-1][1].append(w)
                else: L.append([y, [w]])
            for _, l in L:
                l.sort(key=lambda w: w["x0"]); t = " ".join(w["text"] for w in l)
                m = re.match(r"(?:\d+ )?(.+?) (\d[\d,]*) (?:[\d.]+% )?\$", t)
                if m: out.append((m.group(1).upper(), int(m.group(2).replace(",", ""))))
    return out, md.get("CreationDate"), md.get("ModDate"), "pdf"
lm = {}
for r in csv.DictReader(open(H / "requests_log.csv", encoding="utf8")):
    if r["saved_as"].startswith("data/va/") and r["status"] == "200": lm[r["saved_as"].split("/")[-1]] = (r["last_modified"], r["url"])
C, F = [], []
for f in sorted((H / "data" / "va").iterdir()):
    out, cr, mo, head = (rows_pdf if f.suffix == ".pdf" else rows_xlsx)(f)
    if not any(n.startswith("GRAND TOTAL") for n, v in out): print("NO TOTAL", f, out[:5])
    tot = next((v for n, v in out if n.startswith("GRAND TOTAL")), None); d = collections.Counter(); names = collections.defaultdict(list)
    for n, v in out:
        for k, p in NAMES.items():
            if re.search(p, n): d[k] += int(v); names[k].append(n)
    s = sum(int(v) for n, v in out if not n.startswith("GRAND") and v not in (None, ""))
    F.append([f.stem, *lm[f.name], cr, mo, len(out), tot, s, head[:60]])
    C.append([f.stem, tot] + [d.get(k, "") for k in NAMES] + ["; ".join(sorted({x for v in names.values() for x in v}))])
w = csv.writer(open(H / "va_counts.csv", "w", newline="", encoding="utf8")); w.writerow(["period", "all_lenders", *NAMES, "names_matched"]); w.writerows(C)
w = csv.writer(open(H / "va_files.csv", "w", newline="", encoding="utf8")); w.writerow(["period", "posted_last_modified", "url", "made", "changed", "rows", "grand_total", "sum_of_rows", "header"]); w.writerows(F)
for r in F: print(r[0], r[1][5:16], str(r[3])[:16], str(r[4])[:16], r[5], r[6], r[7], r[8])
