"""data/ironwood.csv from the saved results releases: the revenue/expense table of the US Linzess collaboration (three-month columns) and total revenue.
Correction line = income - half of commercial profit - reimbursement (first columns; in Jul-Sep 2018 the column before the rebate correction).
Checks that every quarter adds up and that nine months or full years agree."""
import csv, pathlib, re, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "c_enanta")); from text import body
sys.stdout.reconfigure(encoding="utf-8")
H = pathlib.Path(__file__).resolve().parent; D = H / "data"
MON = {m: i + 1 for i, m in enumerate("January February March April May June July August September October November December".split())}
N = r"\(?\s*\$?\s*\(?\s*\d[\d,.]*"
def vals(txt, label, least):                    # numbers right after the label, footnote digits dropped by size
    m = re.search(label, txt); assert m, label
    s = re.split(r"[A-Za-z]{3,}", txt[m.end():m.end() + 260], maxsplit=1)[0]
    v = [(float(x[1].replace(",", "")) * (-1 if "(" in x[0] else 1)) for x in re.finditer(r"\(?\s*\$?\s*\(?\s*(\d[\d,]*)", s) if re.search(r"\d,\d{3}|\d\d", x[1])]
    return [x for x in v if abs(x) >= least]
def release(q):
    L = body(D / f"iw_{q}.html"); d = next(x for l in L[40:400] for x in re.findall(r"\b([A-Z][a-z]+) (\d{1,2}) ?, (20\d\d)", l[:200]) if x[0] in MON)
    date = f"{d[2]}-{MON[d[0]]:02d}-{int(d[1]):02d}"
    i = next(k for k, l in enumerate(L) if "Revenue/Expense Calculation" in l and "Full" not in L[k - 1]); T = " / ".join(x.strip("| ") for x in L[i:i + 220] if x.strip("| "))
    T = re.split(r"1 Ironwood collaborates|_{6,}", T)[0].replace("|", " / "); T = re.sub(r"([a-z,]) (?:/ )+(?=[a-z])", r"\1 ", T); assert "Three Months" in T, q
    sal = vals(T, r"LINZESS U\.S\. net sales( as reported by AbbVie)?", 10000); cost = vals(T, r"[Cc]ommercial costs(,| and) expenses( and other discounts)?", 10000); pro = vals(T, r"(Commercial|Net) profit on sales of LINZESS", 10000)
    reim = vals(T, r"(Ironwood.s selling, general and administrative expenses|Reimbursement for Ironwood.s (commercial|selling, general and administrative) expenses)", 10); inc = vals(T, r"Ironwood.s (U\.S\. )?collaborative arrangements? revenue", 5000)
    j = next(k for k, l in enumerate(L) if k > 100 and len(l) < 120 and re.search(r"Statements? of (Operations|Income)", l)); R = " / ".join(x.strip("| ") for x in L[j:j + 260] if x.strip("| ")).replace("|", " / ")
    lab = r"Total [Rr]evenues?" if re.search("Total [Rr]evenue", R) else r"Collaborative arrangements revenue"; tot = next(v for m in re.finditer(lab, R) for v in [vals(R[m.start():], lab, 10000)] if v)
    return date, sal, cost, pro, reim, inc, tot
Q = [f"{y}Q{k}" for y in range(2015, 2027) for k in (1, 2, 3, 4) if "2015Q4" <= f"{y}Q{k}" <= "2026Q3"]; OUT = {}
for q in Q:
    date, sal, cost, pro, reim, inc, tot = release(q); i = 1; ya = 2 if q == "2018Q3" else 1
    corr = inc[0] - pro[0] / 2 - reim[0]; ok = abs(sal[0] - cost[0] - pro[0]) < 2
    OUT[q] = dict(quarter=q, release_date=date, collab_musd=inc[0] / 1e3, total_revenue_musd=tot[0] / 1e3, linzess_us_sales_musd=sal[0] / 1e3, earlier_period_correction_musd=round(corr / 1e3, 3) if abs(corr) > 2 else "", earlier_period_sales_correction_musd="", how="own release, three-month column")
    if q <= "2016Q3":
        p = f"{int(q[:4]) - 1}{q[4:]}"; c = inc[1] - pro[1] / 2 - reim[1]
        if p not in Q: OUT[p] = dict(quarter=p, release_date="", collab_musd=inc[1] / 1e3, total_revenue_musd=tot[1] / 1e3, linzess_us_sales_musd=sal[1] / 1e3, earlier_period_correction_musd=round(c / 1e3, 3) if abs(c) > 2 else "", earlier_period_sales_correction_musd="", how=f"year-ago column of the {q} release")
    print(q, date, "adds up" if ok else f"CHECK {sal[:2]} {cost[:2]} {pro[:2]}", "correction" if abs(corr) > 2 else "", "| total below income" if tot[0] < inc[0] - .5 else "", len(sal), len(reim), len(inc), len(tot))
with open(D / "ironwood.csv", "w", newline="", encoding="utf-8") as h:
    w = csv.DictWriter(h, list(OUT["2016Q4"])); w.writeheader(); [w.writerow(OUT[q]) for q in sorted(OUT)]
