"""Checks that every typed number is in the announcement it is credited to, and records the page of the fare revenue figures. Writes pages.csv"""
import csv, logging, re, sys, pathlib, pdfplumber
from concurrent.futures import ProcessPoolExecutor
logging.disable(50); C = "total domestic cross airport lightrail_bus intercity hsr other".split()
def one(r):
    with pdfplumber.open(f"data/results/{r['announced'].replace('-', '')}.pdf") as d: T = [re.sub(r"(?<=\d) ?,(?=\d)", ",", p.extract_text() or "") for p in d.pages]
    T = [re.sub(r"\b(\d) (?=,?\d)", r"\1", t) + "\n" + t for t in T]; out = {}
    for c in C:
        v = r[c]
        if not v or float(v) == 0: continue
        s = f"{int(float(v.split('+')[0])):,}"; out[c] = [i for i, t in enumerate(T, 1) if re.search(rf"(?<![\d,]){s}(?![\d,])", t)]
    best = max(range(1, len(T) + 1), key=lambda i: sum(i in x for x in out.values()))
    return r["period"], best, [c for c, x in out.items() if best not in x], [c for c, x in out.items() if not x]
if __name__ == "__main__":
    R = list(csv.DictReader(open("printed.csv", encoding="utf-8")))
    with ProcessPoolExecutor(6) as ex: O = list(ex.map(one, R))
    with open("pages.csv", "w", newline="") as h:
        w = csv.writer(h); w.writerow(["period", "page_with_most_figures", "figures_not_on_that_page", "figures_not_printed_there_or_worked_out"])
        for p, b, x, y in O: w.writerow([p, b, " ".join(x), " ".join(y)]); print(p, b, x, y)
