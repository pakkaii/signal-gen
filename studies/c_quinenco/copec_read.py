"""Reads Copec's Chilean litres row out of each release by position on the page. Prints for checking; --write saves copec.csv."""
import csv, pathlib, re, sys
import pdfplumber
HERE = pathlib.Path(__file__).resolve().parent
MES = dict(enero=1, febrero=2, marzo=3, abril=4, mayo=5, junio=6, julio=7, agosto=8, septiembre=9, octubre=10, noviembre=11, diciembre=12)
rows = []
for p in sorted((HERE / "data/copec").glob("20*.pdf")):
    q = p.stem
    with pdfplumber.open(p) as pdf:
        t = (HERE / f"data/copec/{q}.txt").read_text(encoding="utf-8", errors="replace")      # made with pdftotext -layout
        m = re.search(r"(\d{1,2}) de ([a-z]+) de (20\d\d)", t)
        date = f"{m[3]}-{MES[m[2]]:02d}-{int(m[1]):02d}"
        got = []
        for pg in pdf.pages:
            w = pg.extract_words(x_tolerance=1.5, y_tolerance=2)
            for i, a in enumerate(w):
                if a["text"] == "Copec" and 3 < i < len(w) - 1 and [x["text"] for x in w[i - 4:i]][1:2] == ["ventas"] and w[i + 1]["text"] == "Chile":
                    y = (a["top"] + a["bottom"]) / 2
                    r = sorted([x for x in w if x["x0"] > w[i + 1]["x1"] and abs((x["top"] + x["bottom"]) / 2 - y) < 4], key=lambda x: x["x0"])
                    got.append(" ".join(x["text"] for x in r))
    print(q, date, got, flush=True)
    rows.append((q, date, got))

if "--write" in sys.argv:
    num = lambda t: float(t.replace(".", ""))
    fix = {"2018Q4": "2019-03-08"}       # printed as 8 March 2018, a slip for 2019 (the quarter ended in December 2018)
    with open(HERE / "copec.csv", "w", newline="", encoding="utf-8") as f:
        c = csv.writer(f); c.writerow(["period", "release_date", "litres_thousand_m3", "year_ago_same_release", "litres_growth_pct"])
        for q, d, got in rows:
            n = re.findall(r"(?<![\d,(.])\d\.\d{3}(?![\d,.])", got[0])
            a, b = num(n[0]), num(n[2])
            c.writerow([q, fix.get(q, d), int(a), int(b), round(100 * (a / b - 1), 2)])
