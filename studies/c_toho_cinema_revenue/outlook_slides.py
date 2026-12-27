"""outlook_slides.py: the yearly outlook for the cinema line for the year to February 2027, printed only in the slides -> data/outlook_slides.csv.
Takes the pair (last year's actual, outlook) after the line's name; the first must equal the results paper's own total. Prints no amount."""
import csv, re, unicodedata
from masked import text
F = {(r["fy_end_feb"], r["quarter"]): r for r in csv.DictReader(open("data/figures.csv", encoding="utf-8"))}
want = {"映画興行": float(F["2026", "4"]["cinema_cum"]), "映画営業": float(F["2026", "4"]["dist_cum"])}
rows = []
for f, date, aq in (("2026-4", "2026-04-14", 0), ("2027-1", "2026-07-15", 1), ("2027-2", "2026-10-15", 2)):
    got = {}
    for n, p in enumerate(text(f"data/slides/{f}.pdf").split("\f"), 1):
        p = unicodedata.normalize("NFKC", p)
        for k, v in want.items():
            for m in re.finditer(k + r"\s+([\d,]{5,})\s+([\d,]{5,})", p):
                a, b = (float(x.replace(",", "")) for x in m.groups())
                if a == v and "予想" in p: got.setdefault(k, []).append((n, b))
    print(f, {k: ("pages", [n for n, _ in v], "values agree", len({b for _, b in v}) == 1) for k, v in got.items()})
    if "映画興行" in got: rows.append([date, 2027, aq, got["映画興行"][0][1], got.get("映画営業", [(0, "")])[0][1]])
csv.writer(open("data/outlook_slides.csv", "w", newline="", encoding="utf-8")).writerows([["release_date", "fy_end_feb", "after_quarter", "cinema", "dist"]] + rows)
