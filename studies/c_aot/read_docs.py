"""read_docs.py: reads charge revenue from the presentations and passengers from the traffic PDFs into data/ (no forecasts)."""
import csv, pathlib, re, subprocess, sys
sys.stdout.reconfigure(encoding="utf-8")
H = pathlib.Path(__file__).resolve().parent; DATA = H / "data"
MON = "jan feb mar apr may jun jul aug sep oct nov dec".split()
def text(f, first=None, last=None):
    a = ["pdftotext", "-layout", "-enc", "UTF-8"] + (["-f", str(first), "-l", str(last)] if first else [])
    return subprocess.run(a + [str(f), "-"], capture_output=True).stdout.decode("utf8", "replace")
def n(s): return float(s.replace(",", ""))
def deck(f):
    """Page, heading, charge revenue to date, total to date, same a year earlier. A column counts only if its six parts add up to its total."""
    pages = text(f).split("\f")
    i = next((i for i, t in enumerate(pages) if re.search(r"Revenues? Breakdown", t) and "PSC" in t), None)
    if i is None: return None
    head = re.search(r"Breakdown\s*\(?([^)\n]*)", pages[i])[1].strip()[:20]
    import pdfplumber
    with pdfplumber.open(f) as pdf: ws = pdf.pages[i].dedupe_chars(tolerance=2).extract_words(x_tolerance=1.5)
    w = [(z["x1"], z["top"], n(z["text"])) for z in ws if re.fullmatch(r"\d[\d,]*\.\d\d", z["text"])]
    cols = []
    for c in sorted({round(a) for a, _, _ in w}):
        g = [v for _, v in sorted((y, v) for a, y, v in w if abs(a - c) <= 6)]
        for k in range(len(g) - 6):
            if g[k + 6] > 1000 and abs(sum(g[k:k + 6]) - g[k + 6]) < 0.06 and (not cols or cols[-1][1:] != (g[k + 1], g[k + 6])): cols.append((c, g[k + 1], g[k + 6]))
    if not cols: return i + 1, head, None, None, None, None
    p = cols[-2] if len(cols) > 1 else (0, None, None)
    return i + 1, head, cols[-1][1], cols[-1][2], p[1], len(cols)
def traffic(f):
    """Title, total, international, domestic from the Total row under Passenger Movements; the parts must add up."""
    import pdfplumber
    t = text(f); title = re.sub(r"\s+", " ", next((l for l in t.splitlines() if re.search(r"Traffic", l)), "")).strip()[:95]
    # words are built from the printed characters without blanks (blanks overlap digits in some files); a gap over 3 points starts a new word
    with pdfplumber.open(f) as pdf: ch = [c for c in pdf.pages[0].dedupe_chars(tolerance=1).chars if c["text"].strip()]
    ws, rowsof = [], {}
    for c in ch: rowsof.setdefault(round(c["top"]), []).append(c)
    for top, cs in rowsof.items():
        cs.sort(key=lambda c: c["x0"]); w = None
        for c in cs:
            if w and c["x0"] - w["x1"] <= 3: w["text"] += c["text"]; w["x1"] = c["x1"]
            else: w = {"text": c["text"], "x0": c["x0"], "x1": c["x1"], "top": top}; ws.append(w)
    p = [z["top"] for z in ws if z["text"].startswith("Passenger") and z["x0"] < 200]
    for z in ws:
        if p and z["text"] == "Total" and z["x0"] < 200 and z["top"] > p[0]:
            r = sorted((w["x0"], int(w["text"].replace(",", ""))) for w in ws if abs(w["top"] - z["top"]) < 6 and re.fullmatch(r"\d{1,3}(,\d{3})+", w["text"]))
            if len(r) == 3 and r[0][1] + r[1][1] == r[2][1]: return title, r[2][1], r[0][1], r[1][1]
            return title + " ROW " + str(r), None, None, None
    return title, None, None, None
if __name__ == "__main__":
    with open(DATA / "decks.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh); w.writerow("file page heading psc_ytd total_ytd psc_year_ago_col columns".split())
        for f in sorted((DATA / "pres").glob("2*.pdf")):
            d = deck(f); w.writerow([f.name] + (list(d) if d else ["", "NO PAGE"])); print(f.name, d)
    with open(DATA / "traffic.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh); w.writerow("file title total intl dom".split())
        for f in sorted((DATA / "traffic").glob("2*.pdf")):
            r = traffic(f); w.writerow([f.name, *r]); print(f.name, *r, sep=" | ")
