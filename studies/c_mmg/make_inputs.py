"""Puts the tables read from the production reports into the input files of score.py (no revenue here).
Hand decisions are listed in frozen_amendment.json (input rules) and marked in the 'source' column."""
import csv, pathlib
H = pathlib.Path(__file__).resolve().parent
rd = lambda n: list(csv.DictReader(open(H / n, encoding="utf-8")))
def wr(n, head, rows):
    with open(H / n, "w", newline="", encoding="utf-8") as f: w = csv.writer(f); w.writerow(head); w.writerows(rows)
q = lambda h: f"p_{h[:4]}Q{2 if h.endswith('1') else 4}"
T = {}
for n in ("tonnes_2011.csv", "tonnes_auto.csv"):
    for r in rd(n): T[r["report"], r["half"], r["mine"], r["metal"]] = [float(r["sold"]), float(r["produced"]), q(r["report"])]
# the year 2010 as printed in the December 2011 report (year to date a year ago): sold, produced
Y10 = {("Century", "zinc"): (406736, 510590), ("Century", "lead"): (21467, 25174), ("Century", "silver"): (234736, 0),
       ("Golden Grove", "zinc"): (60711, 73264), ("Golden Grove", "copper"): (27805, 33525), ("Golden Grove", "gold"): (30989, 0),
       ("Golden Grove", "silver"): (1307279, 0), ("Golden Grove", "lead"): (6422, 0), ("Rosebery", "zinc"): (65718, 82008),
       ("Rosebery", "lead"): (19048, 23246), ("Rosebery", "copper"): (1459, 0), ("Rosebery", "gold"): (30680, 0),
       ("Rosebery", "silver"): (1957195, 0), ("Sepon", "copper"): (62914, 64241), ("Sepon", "gold"): (95715, 0)}
for k, (a, b) in Y10.items(): T["2011H1", "2010FY", *k] = [a, b, "p_2011Q4 (printed 8 Feb 2012, after the forecast date)"]
# mine sold before the June 2017 report: its last half-year from the December 2016 report
for (rep, h, n, m), v in list(T.items()):
    if rep == h == "2016H2" and n == "Golden Grove": T["2017H1", "2016H2", n, m] = v
# misprint and double reading
T["2022H2", "2022H1", "Rosebery", "copper"][0] = 515; T["2022H2", "2022H1", "Rosebery", "copper"][2] += " (misprint 5,122,708 for a quarter; first half as in p_2022Q2)"
T["2024H1", "2023H2", "Rosebery", "copper"][0] = 571; T["2024H1", "2024H1", "Rosebery", "copper"][0] = 653
wr("tonnes.csv", ["report", "half", "mine", "metal", "sold", "produced", "source"], [[*k, *v] for k, v in sorted(T.items())])

G = {(r["half"], r["mine"], r["metal"]): [r["low"], r["high"], r["doc"], ""] for r in rd("guidance_auto.csv") if r["low"]}
def g(h, mine, metal, lo, hi, doc, note): G[h, mine, metal] = [lo, hi, doc, note]
for h, d, c in (("2011H1", "p_2011Q2", (490000, 510000)), ("2011H2", "p_2011Q3", (485000, 495000))):
    g(h, "Century", "zinc", *c, d, "text"); g(h, "Golden Grove", "zinc", 70000, 77000, d, "text"); g(h, "Golden Grove", "copper", 19000, 22000, d, "text")
    g(h, "Rosebery", "zinc", 77000, 82000, d, "text"); g(h, "Sepon", "copper", 75000, 80000, d, "text")
for h, d in (("2017H1", "p_2017Q2"), ("2017H2", "p_2017Q3")): g(h, "Sepon", "copper", 65000, 65000, d, "one number")
for h, d in (("2018H1", "p_2018Q2"), ("2018H2", "p_2018Q3")): g(h, "Kinsevere", "copper", 80000, 80000, d, "about")
g("2019H1", "Las Bambas", "copper", 385000, 385000, "p_2019Q2", "about"); g("2019H2", "Las Bambas", "copper", 385000, 385000, "p_2019Q3", "printed as below 385,000")
g("2021H1", "Las Bambas", "copper", 310000, 310000, "p_2021Q2", "about"); g("2021H2", "Las Bambas", "copper", 300000, 305000, "p_2021Q3", "table misprint 300,00")
g("2022H2", "Las Bambas", "copper", 250000, 250000, "p_2022Q3", "one number"); g("2024H2", "Las Bambas", "copper", 300000, 320000, "p_2024Q3", "higher end of 280,000 to 320,000: upper half used")
g("2025H2", "Las Bambas", "copper", 400000, 400000, "p_2025Q3", "one number"); g("2025H2", "Khoemacau", "copper", 43000, 48000, "p_2025Q3", "lower end of 43,000 to 53,000: lower half used")
wr("guidance.csv", ["half", "mine", "metal", "low", "high", "doc", "note"], [[*k, *v] for k, v in sorted(G.items())])

LB = 2204.62; hd = []
def swap(h, m, ms, t, p, d): hd.extend([h, m, x, "swap", round(t / len(ms), 1), p, "", "", d] for x in ms)
def collar(h, m, ms, t, a, b, d): hd.extend([h, m, x, "collar", round(t / len(ms), 1), "", a, b, d] for x in ms)
M = lambda y, *r: [f"{y}M{i:02d}" for i in r]
for h, r in (("2021H1", range(2, 7)), ("2021H2", range(7, 13))):                      # programme described once, July 2021
    n = len(r); swap(h, "copper", M(2021, *r), 50000 * n / 11, 4.53 * LB, "p_2021Q2"); collar(h, "copper", M(2021, *r), 70000 * n / 11, 4.11 * LB, 4.94 * LB, "p_2021Q2")
    k = [i for i in r if i >= 5]; collar(h, "copper", M(2021, *k), 18000 * len(k) / 8, 4.17 * LB, 5.03 * LB, "p_2021Q2")
    k = [i for i in r if i >= 6]; collar(h, "zinc", M(2021, *k), 67000 * len(k) / 7, 1.20 * LB, 1.46 * LB, "p_2021Q2")
collar("2024H1", "copper", M(2024, 1), 3000, 9000, 9300, "p_2023Q4")
for i, t, p, d in ((1, 1500, 8640, "p_2023Q4"), (2, 8750, 8618, "p_2023Q4"), (3, 11250, 8631, "p_2023Q4"), (4, 3000, 8643, "p_2023Q4"), (5, 4500, 9042, "p_2024Q1"), (6, 6000, 8903, "p_2024Q1")):
    swap("2024H1", "copper", M(2024, i), t, p, d)
# second half 2024: settled in a quarter = outstanding at its start less outstanding at its end, spread evenly
mid = lambda a, b: (a + b) / 2
collar("2024H2", "copper", M(2024, 7, 8, 9), 37100 - 30300, 9751, 10173, "p_2024Q2 less p_2024Q3"); swap("2024H2", "copper", M(2024, 7, 8, 9), 83900 - 32000, mid(9207, 9444), "p_2024Q2 less p_2024Q3")
collar("2024H2", "zinc", M(2024, 7, 8, 9), 6700 - 3900, 2887, 3347, "p_2024Q2 less p_2024Q3"); swap("2024H2", "zinc", M(2024, 7, 8, 9), 51600 - 31500, mid(2832, 2856), "p_2024Q2 less p_2024Q3")
collar("2024H2", "copper", M(2024, 10, 11, 12), 30300 - 5500, 9675, 10113, "p_2024Q3 less p_2024Q4"); swap("2024H2", "copper", M(2024, 10, 11, 12), 32000 - 5000, mid(9207, 9444), "p_2024Q3 less p_2024Q4")
collar("2024H2", "zinc", M(2024, 10, 11, 12), 3900 - 900, 2887, 3364, "p_2024Q3 less p_2024Q4"); swap("2024H2", "zinc", M(2024, 10, 11, 12), 31500 - 8550, mid(2856, 2883), "p_2024Q3 less p_2024Q4")
collar("2025H1", "copper", M(2025, 1), 5500, 9793, 10190, "p_2024Q4"); swap("2025H1", "copper", M(2025, 1), 5000, 9207, "p_2024Q4")
collar("2025H1", "zinc", M(2025, 1), 900, 2887, 3374, "p_2024Q4"); swap("2025H1", "zinc", M(2025, 1), 8550, 2905, "p_2024Q4")
wr("hedges.csv", ["half", "metal", "month", "type", "tonnes", "fixed", "put", "call", "doc"], hd)
print(len(T), "tonnes rows;", len(G), "guidance rows;", len(hd), "hedge rows")
