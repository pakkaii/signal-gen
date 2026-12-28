"""Builds data/inputs.json (private) from the charts and the company's own Excel files, and reported.csv (revenue only).
Company Excel: finstat (23 October 2026), finstat_hist (27 March 2026)."""
import csv, json, pathlib, re, sys
import openpyxl
H = pathlib.Path(__file__).resolve().parent
qi = lambda s: int(s[:4]) * 4 + int(s[-1]) - 1
qs = lambda i: f"{i // 4}Q{i % 4 + 1}"
WB = {f: openpyxl.load_workbook(H / "data" / "excel" / f"{f}.xlsx", data_only=True) for f in ("finstat", "finstat_hist")}
def sheet(f, n):
    """[(heading path, label, {quarter: value})]"""
    ws = WB[f][n]
    cols = {c.column: c.value.replace(" ", "") for c in ws[6] if isinstance(c.value, str) and re.match(r"20\d\d Q\d$", c.value)}
    h3 = h2 = ""; out = []
    for r in range(7, ws.max_row + 1):
        t = [str(ws.cell(r, k).value) for k in range(1, 8) if isinstance(ws.cell(r, k).value, str)]
        lab = " / ".join(t)
        if t and t[0].startswith("Heading3"): h3, h2 = lab, ""; continue
        if t and t[0].startswith("Heading2"): h2 = lab; continue
        if "Bostadsutveckling" in lab and not any(isinstance(ws.cell(r, c).value, (int, float)) for c in cols): h2 = lab; continue
        v = {q: ws.cell(r, c).value for c, q in cols.items() if isinstance(ws.cell(r, c).value, (int, float))}
        if v: out.append((h3, h2, lab, v))
    return out
def pick(S, h3, rx, h2=""):
    m = [v for a, b, l, v in S if re.search(h3, a) and re.search(rx, l, re.I) and (not h2 or re.search(h2, b, re.I))]
    if len(m) != 1: raise SystemExit(f"{h3} {rx} {h2}: {len(m)} rows")
    return m[0]
A, B = sheet("finstat", "Segments_before_201901-Q"), sheet("finstat", "Segments_before_1_Jan_2022-Q")
C, D, E = sheet("finstat_hist", "Segments_IFRS-Q"), sheet("finstat_hist", "Segments-Q Segment rep"), sheet("finstat", "Segments-Q")
def add(*ds, f=(lambda *x: sum(x))): return {q: f(*[d[q] for d in ds]) for q in ds[0] if all(q in d for d in ds)}
def old_country(S, h3):
    s, c, i = pick(S, h3, "Net sales"), pick(S, h3, "Handed over units to cons"), pick(S, h3, "Handed over units inv")
    p = pick(S, h3, "Units in production to inv")
    return {q: {"sales": s[q], "homes": c.get(q, 0) + i.get(q, 0), "inv_prod": p.get(q, 0)} for q in s}
def new_country(S, h3):
    sc, si, l, o = (pick(S, h3, x) for x in ("Net sales, cons", "Net sales, inv", "Net sales, land", "Other revenue"))
    nc = pick(S, h3, r"units recognised in profit", "consumers"); ni = pick(S, h3, r"units recognised in profit", "investors")
    return {q: {"sales": sc[q] + si.get(q, 0) + l.get(q, 0) + o.get(q, 0), "homes": nc[q] + ni.get(q, 0), "sales_cons": sc[q], "homes_cons": nc[q], "sales_inv": si.get(q, 0), "homes_inv": ni.get(q, 0)} for q in sc}
country = {
 "A": {"Sweden": old_country(A, "Bonava Sweden"), "Germany": old_country(A, "Bonava Germany"), "Finland": old_country(A, "Bonava Finland"), "Denmark-Norway": old_country(A, "Denmark/Norway"), "St Petersburg": old_country(A, "Petersburg")},
 "B": {"Germany": old_country(B, "Bonava Germany"), "Sweden": old_country(B, "Bonava Sweden"), "Nordic": old_country(B, "Bonava Nordic"), "St Petersburg": old_country(B, "Baltics")},
 "C": {k: new_country(C, "Bonava " + k) for k in ("Germany", "Sweden", "Finland", "Baltics")}}
fr = lambda v: {q: (x / 100 if abs(x) > 1.5 else x) for q, x in v.items()}
def group_old(S, one_rate):
    g = "Bonava Group"
    pc, pi_ = pick(S, g, "Units in production to cons"), pick(S, g, "Units in production to inv")
    if one_rate: r = fr(pick(S, g, "Sales ratio in ongoing")); sp = {q: (pc[q] + pi_[q]) * r[q] for q in pc if q in r}
    else:
        rs = [fr(v) for a, b, l, v in S if g in a and "Sales ratio in ongoing" in l]
        sp = {q: pc[q] * rs[0][q] + pi_[q] * rs[1].get(q, 0) for q in pc if q in rs[0]}
    return {"revenue": pick(S, g, "Net sales"), "homes": add(pick(S, g, "Handed over units to cons"), pick(S, g, "Handed over units inv")), "sold_in_production": sp,
            "starts": add(pick(S, g, "Started units to cons"), pick(S, g, "Started units to inv")), "homes_sold": add(pick(S, g, "Sold units to cons"), pick(S, g, "Sold units to inv"))}
def group_new(S):
    g = "Bonava Group"; f = lambda rx, k: pick(S, g, rx, k)
    zero = lambda c, i: {q: c[q] + i.get(q, 0) for q in c}
    c, i = "konsumenter", "investerare"
    rc, ri = fr(f("Sales rate for ongoing", c)), fr(f("Sales rate for ongoing", i))
    pc, p2 = f("Housing units in ongoing production", c), f("Housing units in ongoing production", i)
    return {"homes": zero(f("units recognised in profit", c), f("units recognised in profit", i)), "sold_in_production": {q: pc[q] * rc[q] + p2.get(q, 0) * ri.get(q, 0) for q in pc},
            "starts": zero(f(r"Production starts", c), f(r"Production starts", i)), "homes_sold": zero(f(r"/ Housing units sold", c), f(r"/ Housing units sold", i)),
            "order_book": zero(f("Value of sold housing units, not yet", c), f("Value of sold housing units, not yet", i))}
GA, GB, GC, GD, GE = group_old(A, True), group_old(B, False), group_new(C), group_new(D), group_new(E)
is1 = next(v for a, b, l, v in sheet("finstat_hist", "Incomestatement_IFRS-Q") if "Net sales" in l); is2 = next(v for a, b, l, v in sheet("finstat", "Incomestatement_IFRS-Q") if "Net sales" in l)
print("2018 revenue the same in both tables:", {q: round(GB["revenue"][q] - GA["revenue"][q], 2) for q in GA["revenue"] if q in GB["revenue"]})
for n in ("homes", "sold_in_production", "starts", "homes_sold"):
    print("2018", n, "largest gap between tables:", round(max(abs(GB[n][q] - GA[n][q]) for q in GA[n] if q in GB[n]), 1), "| 2024 C and D:", round(max(abs(GC[n][q] - GD[n][q]) for q in GC[n] if q in GD[n]), 1), "| 2025Q4 D and E:", round(abs(GD[n]["2025Q4"] - GE[n]["2025Q4"]), 1))
J = {"country": country, "alias": {"Baltics": "St Petersburg"}}
OB = json.load(open(H / "data" / "order_book_2018_19.json"))      # read from the 2019 reports
J["order_book"] = {"old": OB, "new": {**GC["order_book"], **{q: v for q, v in GD["order_book"].items() if q > "2024Q4"}, **{q: v for q, v in GE["order_book"].items() if q > "2025Q4"}}}
J["revenue"] = {"old": {**GA["revenue"], **{q: v for q, v in GB["revenue"].items() if q > "2018Q4"}}, "new": {**is1, **{q: v for q, v in is2.items() if q > "2025Q4"}}}
for n in ("homes", "sold_in_production", "starts", "homes_sold"):
    J[n] = {"old": {**GA[n], **{q: v for q, v in GB[n].items() if q > "2018Q4"}}, "new": {**GC[n], **{q: v for q, v in GD[n].items() if q > "2024Q4"}, **{q: v for q, v in GE[n].items() if q > "2025Q4"}}}
# the calendar
CH = json.load(open(H / "data" / "charts.json")); cal, sch = {}, {}
lab = lambda q: (f"Q{q[-1]}", q[2:4])
for rep, c in CH.items():
    q = qs(qi(rep) + 1)
    first = [c[k]["bars"][0] if c[k]["bars"] else None for k in sorted(c)]
    if rep == "2022Q4": continue
    for b in first:
        assert b["label"].startswith("Q" + q[-1]) and (len(b["label"]) < 4 or b["label"].endswith(q[2:4])), (rep, b["label"])
    clean = lambda d: {k: v for k, v in d.items() if v >= 2}
    if len(first) == 1:
        h = clean(first[0]["homes"]); cons = {k: v for k, v in h.items() if k != "ALL"}
        w = {k: country["A"][k][rep]["inv_prod"] for k in country["A"] if country["A"][k][rep]["inv_prod"]}
        cal[q] = {"cons": cons, "inv": {"ALL": h["ALL"]} if h.get("ALL") else {}, "sold_all": first[0]["sold"], "inv_weights": w}
    else: cal[q] = {"cons": clean(first[0]["homes"]), "inv": clean(first[1]["homes"]), "sold_cons": first[0]["sold"], "sold_inv": max(first[1]["sold"] or 0, 0)}
# December 2022: the page holds no text; blocks read from the drawing, Norway left out (share sold is for all)
sys.argv = ["x"]; ns = {}; exec((H / "geom.py").read_text().split("if __name__")[0], ns)
def bar22(x0, x1, y0, ytop, mx, sold_y):
    names = [((1, .74, 0), "Finland"), ((.97, .78, .78), "Norway"), ((.43, .76, .7), "Sweden"), ((.58, 0, .34), "Baltics"), ((0, .23, .18), "Germany"), ((.09, .09, .09), "Germany")]
    u = mx / (y0 - ytop); d = {}
    for r in ns["chart"]("2022Q4", 8, x0, ytop, x1, y0 + 1)[0]:
        if r[5] and 8 < r[2] - r[1] < 12:
            n = next(n for c, n in names if max(abs(a - b) for a, b in zip(c, r[6])) < .02); d[n] = d.get(n, 0) + (r[4] - r[3]) * u
    return d, (y0 - sold_y) * u
import os; os.chdir(H)
P22 = json.load(open(H / "data" / "bar_2022Q4.json"))          # ends of the drawn axis and first point of the sold line
a, sa = bar22(*P22["cons"]); b, sb = bar22(*P22["inv"])
share = sa / sum(a.values()); a.pop("Norway")
cal["2023Q1"] = {"cons": a, "inv": b, "sold_cons": share * sum(a.values()), "sold_inv": sb}
# Excel calendar of 4 February 2026
def xl(f, skip=0):
    ws = WB[f]["Estimated_completions-Q"]; rows = {}; kind = ""
    for r in range(8, ws.max_row + 1):
        t = " ".join(str(ws.cell(r, k).value) for k in range(1, 6) if isinstance(ws.cell(r, k).value, str))
        if "Projects to consumers" in t: kind = "cons"
        if "Projects to investors" in t: kind = "inv"
        if "B2M" in t: break
        v = [ws.cell(r, k).value for k in range(6, 11)]; v = [x for x in v if isinstance(x, (int, float))]
        if len(v) < 5: v = [ws.cell(r, k).value for k in range(5, ws.max_column + 1) if isinstance(ws.cell(r, k).value, (int, float))]
        if v: rows.setdefault((kind, "rate" if "Sales rate" in t else "homes"), []).append((t, v[:5]))
    o = {}
    for kd in ("cons", "inv"):
        t, v = rows[(kd, "homes")][skip]; t2, r = rows[(kd, "rate")][skip]
        o["label"] = re.search(r"20\d\d, Q\d", t).group().replace(", ", ""); assert o["label"][:4] in t2 and o["label"][4:] in t2, (t, t2)
        o[kd] = {n: x for n, x in zip(("Germany", "Sweden", "Finland", "Baltics"), v) if x}
        assert abs(sum(v[:4]) - v[4]) <= 25, (t, "total")
        rate = r[4] / 100 if r[4] > 1.5 else r[4]; o["sold_" + kd] = rate * sum(v[:4])
    return o
for f, want in (("finstat_hist", "2026Q1"),):          # amendment 2: the sheet in finstat is October's calendar under July's row names
    x = xl(f); assert x.pop("label") == want; cal[want] = x
old = {}
for i, q in ((1, "2025Q2"), (2, "2025Q3"), (3, "2025Q4")):
    b1, b2 = CH["2024Q4"]["chart1"]["bars"][i], CH["2024Q4"]["chart2"]["bars"][i]
    old[q] = {"cons": {k: v for k, v in b1["homes"].items() if v >= 2}, "inv": {k: v for k, v in b2["homes"].items() if v >= 2}, "sold_cons": b1["sold"], "sold_inv": max(b2["sold"] or 0, 0)}
for i, q in ((1, "2026Q2"), (2, "2026Q3")):
    x = xl("finstat_hist", i); assert x.pop("label") == q; old[q] = x
J["calendar"], J["older_calendar"] = dict(sorted(cal.items())), old
J["scheme"] = {q: "A" if q <= "2019Q1" else "B" if q < "2020" else "C" for q in list(cal) + list(old)}
J["outlook"] = json.load(open(H / "data" / "outlook.json"))
F = {r["quarter"]: r for r in csv.DictReader(open(H / "reported.csv", encoding="utf8"))}
J["actual"] = {q: float(r["revenue_sek_million"]) for q, r in F.items()}
json.dump(J, open(H / "data" / "inputs.json", "w"), indent=1)
print("calendars:", len(cal), "older:", len(old), "reported:", len(F))
gap = {q: round(J["actual"][q] - J["revenue"]["old" if q < "2020" else "new"].get(q, float("nan")), 2) for q in F}
print("first print less the company's later table (not zero):", {q: v for q, v in gap.items() if abs(v) > .6})
