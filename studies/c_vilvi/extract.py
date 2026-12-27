"""Reads sales, cost of sales and gross profit from every report (data/rep/*.pdf) by position on the page.
Every column of the income statement must satisfy sales - cost = gross profit, or it is not accepted. Writes data/extract.json."""
import json, logging, pathlib, re, subprocess, sys
import pdfplumber
logging.disable(logging.CRITICAL)
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
H = pathlib.Path(__file__).resolve().parent; REP = H / "data/rep"
def words(pdf):
    """words with positions, only on pages where the plain text names gross profit"""
    t = subprocess.run(["pdftotext", str(pdf), "-"], capture_output=True).stdout.decode("utf8", "replace").split("\f")
    want = [i for i, x in enumerate(t) if "gross" in x.lower()]
    with pdfplumber.open(str(pdf)) as d:
        for i in want:
            if i >= len(d.pages): break
            p = d.pages[i]
            yield i + 1, [(w["x0"], w["top"], w["x1"], w["bottom"], w["text"]) for w in p.extract_words(x_tolerance=1.5, y_tolerance=2)]
            p.close()
def numbers(ws):
    """joins '179 071' written as two words; returns (xright, ymid, value, xleft)"""
    toks = sorted([w for w in ws if re.fullmatch(r"[-–(]?\d{1,3}(?:[.,]\d{3})*\)?|[-–(]?\d{4,6}\)?|[-–(]|\)", w[4]) and not re.fullmatch(r"(19[89]|20[0-3])\d", w[4])], key=lambda w: (round((w[1] + w[3]) / 2), w[0]))
    out, i, used = [], 0, set()
    for i, w in enumerate(toks):
        if i in used or not re.search(r"\d", w[4]): continue
        s, x1, x0, ym, h = w[4], w[2], w[0], (w[1] + w[3]) / 2, w[3] - w[1]
        grow = True
        while grow:
            grow = False
            for j, v in enumerate(toks):
                if j != i and j not in used and abs((v[1] + v[3]) / 2 - ym) < .35 * h and 0 <= v[0] - x1 + .6 < .55 * h and re.fullmatch(r"\d{3}\)?", v[4]) and not re.search(r"[.,)]", s):
                    s += v[4]; x1 = v[2]; used.add(j); grow = True; break
        d = re.sub(r"\D", "", s)
        if d: out.append((x1, ym, int(d), x0))
    return out
def columns(ns):
    cols = []
    for n in sorted(ns, key=lambda n: n[0]):
        for c in cols:
            if abs(c[-1][0] - n[0]) < 9: c.append(n); break
        else: cols.append([n])
    return cols
def page_triples(ws):
    ns = [n for n in numbers(ws) if n[2] >= 100]
    found = []
    for c in columns(ns):
        c.sort(key=lambda n: n[1]); v = [n[2] for n in c]
        for i in range(len(v) - 2):
            r, k, g = v[i], v[i + 1], v[i + 2]
            if r > 3000 and r - k in (g, g - 1, g + 1, -g, -g - 1, -g + 1) and k > .5 * r and g < .5 * r:
                found.append((round(c[i][0]), round(c[i][1]), r, k, r - k)); break
    return sorted(found)
if __name__ == "__main__":
    J = H / "data/extract.json"
    out = json.load(open(J)) if J.exists() and "--fresh" not in sys.argv else {}      # reports already read are kept
    for pdf in sorted(REP.glob("*.pdf")):
        if out.get(pdf.stem): continue
        res = []
        try:
            for pn, ws in words(pdf):
                low = " ".join(w[4].lower() for w in ws)
                if not re.search(r"cost (price )?of (sales|goods)", low): continue
                t = page_triples(ws)
                if t: res.append(dict(page=pn, triples=[x[2:] for x in t], x=[x[0] for x in t]))
        except Exception as e:  # noqa: BLE001
            print("UNREADABLE", pdf.stem, repr(e)[:80])
        out[pdf.stem] = res
        json.dump(out, open(H / "data/extract.json", "w"), indent=0)
    for k, v in out.items(): print(k, [(r["page"], r["triples"]) for r in v][:4])
