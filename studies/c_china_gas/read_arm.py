"""Reads every notice of the arm in data/arm into data/arm.csv (stays local). Prints periods, dates and checks, never a figure of the arm.
First reading: pdfplumber's lines. Second reading: pypdfium2's raw text, by another rule. Differences are listed by notice."""
import collections, csv, pathlib, re, sys
import pdfplumber, pypdfium2
H = pathlib.Path(__file__).resolve().parent; W = {"THREE": 3, "SIX": 6, "NINE": 9}
N = r"\(?-?[\d,]{4,}(?:\.\d+)?\)?"
val = lambda s: (-1 if s.startswith(("(", "-")) else 1) * float(re.sub(r"[^\d.]", "", s))
def periods(t):
    """from the title: [(year, months)], in the order printed"""
    t = re.sub(r"\s+", " ", t).upper(); a = t.find("FINANCIAL INFORMATION OF"); b = t.find("VOLUNTARY ANNOUNCEMENT", a); s = t[a:b if b > 0 else a + 500]
    out = []
    for m in re.finditer(r"(YEAR|THREE MONTHS|SIX MONTHS|NINE MONTHS) ENDED (\d+) (\w+) (\d{4})", s): out.append((int(m[4]), 12 if m[1] == "YEAR" else W[m[1].split()[0]]))
    m = re.search(r"PERIOD ENDED 31 MARCH (\d{4})", s)              # notices of 2014 and 2015: two columns, the year before and the new first quarter
    if not out and m: out = [(int(m[1]) - 1, 12), (int(m[1]), 3)]
    return out, s
def row(lines, name):
    for l in lines:
        if re.match(name, l.strip(), re.I):
            v = re.findall(N, l)
            if v: return [val(x) for x in v]
    return []
rows, bad, n2 = [], [], 0
for p in sorted((H / "data" / "arm").glob("*.pdf")):
    day = f"{p.name[:4]}-{p.name[4:6]}-{p.name[6:8]}"
    with pdfplumber.open(p) as d: L = [l for q in d.pages for l in (q.extract_text() or "").splitlines()]
    per, title = periods("\n".join(L))
    rev, pro = row(L, r"(total )?(operating )?(revenue|turnover)"), row(L, r"(net )?(profit|loss)")
    t2 = re.sub(r"\s+", " ", " ".join(x.get_textpage().get_text_range() for x in pypdfium2.PdfDocument(p)))
    g = lambda name: [val(x) for x in re.findall(N, (re.search(name + r"(?P<v>(?: " + N + r")+)", t2, re.I) or {"v": ""})["v"])]
    rev2, pro2 = g(r"Revenue"), g(r"(?:Net profit|Profit attributable to owners of the Company|Profit for the (?:period|year)(?:/(?:period|year))?)")
    unit = "million" if re.search(r"RMB.{0,3}(million)|in millions", " ".join(L[:80]), re.I) and rev and max(rev) < 1e7 else "yuan"
    ok = len(per) == len(rev) == len(pro) > 0
    same = rev == rev2 and pro == pro2; n2 += same * 2 * len(per)
    print(day, p.name, per, "columns", len(rev), len(pro), unit, "second reading", "agrees" if same else "DIFFERS")
    if not ok or unit != "yuan" or not same: bad.append((p.name, title[:300]))
    if ok:
        k = 1e6 if unit == "yuan" else 1
        rows += [(day, y, m, round(b / k, 6), round(a / k, 6)) for (y, m), a, b in zip(per, rev, pro)]
with open(H / "data" / "arm.csv", "w", newline="", encoding="utf8") as f: w = csv.writer(f, lineterminator="\n"); w.writerow(["printed", "year", "months", "profit", "revenue"]); w.writerows(rows)
have = collections.Counter((r[1], r[2]) for r in rows)
print("figures read twice with the same result:", n2, "| to look at:", bad)
print("missing:", [(y, m) for y in range(2014, 2027) for m in (3, 6, 9, 12) if (y, m) not in have], "| twice:", [k for k, v in have.items() if v > 1])
F = {(r[1], r[2]): r for r in rows}
print("revenue not growing through the year:", [(y, a, b) for y in range(2014, 2027) for a, b in ((3, 6), (6, 9), (9, 12)) if (y, a) in F and (y, b) in F and F[y, a][4] >= F[y, b][4]])
print("margin outside 0 to 40%:", [k for k, r in F.items() if not 0 < r[3] / r[4] < .4])
