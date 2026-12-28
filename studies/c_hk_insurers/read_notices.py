"""Reads the net profit row of every solvency notice in data/notices into data/arms.csv (stays local). Prints periods and checks, never a
figure of an arm. First reading: pdfplumber lines. Second reading: pypdfium2 raw text with its own rule."""
import csv, pathlib, re, sys
import pdfplumber, pypdfium2
H = pathlib.Path(__file__).resolve().parent
N = r"\(?[-–—]?\s?\d[\d,]*(?:\.\d+)?\)?"
val = lambda s: (-1 if re.match(r"[(\-–—]", s.strip()) else 1) * float(re.sub(r"[^\d.]", "", s))
MON = {"January": 1, "April": 4, "July": 7, "October": 10}
ARM = [("life", "Taiping Life Insurance Company Limited"), ("general", "Taiping General Insurance Company Limited"), ("pension", "Taiping Pension Company Limited"), ("reinsurance", "Taiping Reinsurance (China)")]
def nums(l): return [val(x) for x in re.findall(N, l)]
def spans(t):
    """notes of a Taiping page: [(first month, last month, year)] in column order"""
    out = [(m[1], m[2], int(m[3])) for m in re.finditer(r"\d\.\s*(January|April|July|October) to (March|June|September|December) (\d{4})", t)]
    return out
def text1(p):
    with pdfplumber.open(p) as d: return [q.extract_text() or "" for q in d.pages]
def text2(p): return [q.get_textpage().get_text_range().replace("\r", "") for q in pypdfium2.PdfDocument(p)]
END = {"March": 3, "June": 6, "September": 9, "December": 12}
rows, notes = [], []
def add(day, co, who, a, b, y, v, v2): rows.append((day, co, who, a, b, y, v, v2))
for p in sorted((H / "data" / "notices").glob("*.pdf")):
    co, d8 = p.name.split("_")[:2]; day = f"{d8[:4]}-{d8[4:6]}-{d8[6:]}"; T, U = text1(p), text2(p); q1 = d8[4:6] == "04"; Y = int(d8[:4])
    got = 0
    if co == "tai":
        for t, u in zip(T, U):
            who = next((k for k, n in ARM if n in t and "Key Indicators" in t), None)
            if not who: continue
            l = [x for x in t.splitlines() if re.search(r"Net Profit\b", x)]; v = nums(l[0].split("Profit", 1)[1]) if l else []
            m = re.search(r"Net Profit\s*((?:" + N + r"\s*){1,3})", u); v2 = nums(m[1]) if m else []
            sp = spans(t)[:2]
            if len(v) != 2 or len(sp) != 2: notes.append((p.name, who, "values", len(v), "spans", len(sp))); continue
            if v != v2: notes.append((p.name, who, "second reading differs", len(v2)))
            for (a, b, y), x, x2 in zip(sp, v, v2 if len(v2) == 2 else ["", ""]): add(day, co, who, MON[a], END[b], y, x / 100, x2 / 100 if x2 != "" else ""); got += 1
    elif co == "za":
        t, u = "\n".join(T), "\n".join(U)
        l = [x for x in t.splitlines() if x.startswith("Net profit")]; v = nums(l[0][10:]) if l else []
        i = u.find("Net profit"); v2 = nums(re.search(r"Net profit[^\d\-–—(]*(" + N + ")", u)[1]) if re.search(r"Net profit[^\d\-–—(]*(" + N + ")", u) else []
        ok = re.search(r"[Ff]or the (first|third) quarter of\s*(\d{4})", t) or re.search(r"(first|third) quarter of\s*(\d{4})", t)
        if len(v) != 1 or not ok: notes.append((p.name, "values", len(v), bool(ok))); continue
        if v != v2: notes.append((p.name, "second reading differs", len(v2)))
        a, b = (1, 3) if ok[1] == "first" else (7, 9); add(day, co, "company", a, b, int(ok[2]), v[0] / 100, v2[0] / 100 if v2 else ""); got += 1
    else:
        t, u = "\n".join(T), "\n".join(U)
        l = [x for x in t.splitlines() if re.match(r"Net profit\b", x)]; v = nums(l[0][10:]) if l else []
        m = re.search(r"Net profit\s*((?:" + N + r"\s*){3,6})", u); v2 = nums(m[1]) if m else []
        mm = re.search(r"January (\d{4})?\s*(?:[-–—]|to)\s*(March|September) (\d{4})", t)
        if len(v) not in (4, 5) or not mm: notes.append((p.name, "values", len(v), bool(mm))); continue
        if v != v2: notes.append((p.name, "second reading differs", len(v2)))
        names = ["group", "parent", "p&c", "life", "continent"][-len(v):]
        for n, x, x2 in zip(names, v, v2 if len(v2) == len(v) else [""] * len(v)): add(day, co, n, 1, END[mm[2]], int(mm[3]), x, x2); got += 1
        g = re.search(r"net profit of the Group on a\s+consolidated basis from January to (March|September) (\d{4}) were\s+RMB([\d,]+)\s+million and\s+RMB([\d,]+)\s+million", t, re.I)
        if g and len(v) == 4: add(day, co, "group", 1, END[g[1]], int(g[2]), val(g[4]), val(g[4])); got += 1
        for g in list(re.finditer(r"The insurance income and net profit of the Group on a\s+consolidated basis from January to (March|September) (\d{4}) were\s+RMB([\d,]+)\s+million and\s+RMB([\d,]+)\s+million", t))[1:2]: add(day, co, "group a year before", 1, END[g[1]], int(g[2]), val(g[4]), val(g[4]))
    print(day, co, "figures", got)
with open(H / "data" / "arms.csv", "w", newline="", encoding="utf8") as f:
    w = csv.writer(f, lineterminator="\n"); w.writerow(["printed", "company", "arm", "from_month", "to_month", "year", "rmb_million", "second_reading"]); w.writerows(rows)
print("read", len(rows), "figures, second reading equal for", sum(r[6] == r[7] for r in rows)); print("to look at:"); [print("  ", *n) for n in notes]
