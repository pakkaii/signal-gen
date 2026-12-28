"""First-printed quarterly net sales: the 'Net sales' line of the income statement in each report (2024 on: the IFRS statement).
Lists every line that starts with 'Net sales' on pages holding the income statement; the first number is the quarter."""
import re, sys, pdfplumber, json, pathlib
H = pathlib.Path(__file__).resolve().parent
idx = json.load(open(H / "data" / "report_index.json"))
Q = [f"{y}Q{q}" for y in (2016, 2017, 2018, 2019, 2024, 2025, 2026) for q in (1, 2, 3, 4) if (y, q) >= (2016, 3) and (y, q) <= (2026, 3)]
for f in Q:
    with pdfplumber.open(H / "data" / "reports" / f"{f}.pdf") as p:
        for i, pg in enumerate(p.pages):
            t = pg.extract_text() or ""
            if re.search(r"production costs?", t, re.I) and re.search(r"gross profit", t, re.I) and re.search("financial (income|expense)", t, re.I) or (f >= "2024" and i in (1, 5) and "IFRS" in t):
                L = [l for l in t.split("\n") if re.match(r"\s*(Net sales|IFRS)", l) and re.search(r"\d", l)]
                if L: print(f, idx[f]["released"], "page", i + 1, " || ".join(x[:85] for x in L[:4]))
