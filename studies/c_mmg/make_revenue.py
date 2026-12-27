"""First-print revenue from the results documents: total, by mine, by metal; hedge results inside revenue; sales table of the
first half of 2018. Checks that mines and metals add up to the total and compares the accounts' tonnes with the reports'."""
import csv, os, pathlib, re, sys
from look_tables import text
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
H = pathlib.Path(__file__).resolve().parent
NUM = re.compile(r"\(?-?\d[\d,]*\.?\d*\)?|(?<=\s)-(?=\s|$)")
def first(l, name):                                          # first figure after the row's name
    s = l.strip()[len(name):]; s = re.sub(r"^\s*(\(i+\)|\(US\$ ?million\)|US\$ ?million\))", " ", s) + " "
    m = NUM.search(s)
    if not m or m.group() == "-": return 0.0
    v = float(re.sub(r"[(),]", "", m.group())); return -v if m.group()[0] == "(" else v
MINES = ["Century", "Sepon", "Golden Grove", "Rosebery", "Kinsevere", "Las Bambas", "Dugald River", "Khoemacau", "Australian operations", "Other"]
METALS = ["Copper", "Zinc", "Lead", "Gold", "Silver", "Molybdenum", "Cobalt"]
TYPED = {"r_2010FY": {"total": 1919.9, "mine:Century": 711.4, "mine:Sepon": 596.7, "mine:Golden Grove": 391.3, "mine:Rosebery": 220.5},
         "r_2011FY": {"total": 2228.3, "mine:Century": 750.4, "mine:Sepon": 816.9, "mine:Golden Grove": 388.5, "mine:Rosebery": 272.5},
         "r_2012H1": {"total": 1218.7, "mine:Century": 377.0, "mine:Sepon": 429.9, "mine:Golden Grove": 165.2, "mine:Rosebery": 150.0, "mine:Kinsevere": 96.6}}
def norm(l): return re.sub(r"^(\s*)Kho\S*macau", r"\1Khoemacau", l)
rows, off = [], 0
for y in range(2010, 2027):
    for x in ("H1", "FY"):
        n = f"r_{y}{x}"
        if not (H / f"data/docs/{n}.pdf").exists(): continue
        D = dict(TYPED.get(n, {})); L = [norm(l) for l in text(n)]
        if not D:
            i = next(i for i, l in enumerate(L) if re.match(r"\s*(Las Bambas|Century|Sepon)(\s*\(i+\))?\s{2,}[\d,]+\.\d", l))
            for l in L[max(0, i - 3):i + 14]:
                s = l.strip()
                if re.match(r"Total\b", s): D["total"] = first(l, "Total"); break
                for m in MINES:
                    if s.lower().startswith(m.lower()) and re.match(r"\s*(\(i+\))?\s{2,}", s[len(m):]): D["mine:" + m] = first(l, m)
        j = next((i for i, l in enumerate(L) if re.search("REVENUE BY COMMODITY", l)), None)
        if j is not None:
            for l in L[j:j + 12]:
                s = l.strip()
                if s.startswith("Total"):
                    if abs(first(l, "Total") - D["total"]) > .06: print("!! totals differ", n)
                    break
                for m in METALS:
                    if s.startswith(m + " ") : D["metal:" + m.lower()] = first(l, m)
        for kind in ("mine:", "metal:"):
            v = [b for a, b in D.items() if a.startswith(kind)]
            if v:
                d = sum(v) - D["total"]; print(f"{n} {kind:6s} {len(v)} parts, sum less total {d:6.1f}", "<-- OFF" if abs(d) > .35 else ""); off += abs(d) > .35
        rows += [[n, a, b] for a, b in D.items()]
def wr(n, head, r):
    with open(H / n, "w", newline="", encoding="utf-8") as f: w = csv.writer(f); w.writerow(head); w.writerows(r)
wr("revenue.csv", ["doc", "item", "value"], rows)
HR = {"r_2020FY": (-78.8, -6.8), "r_2021H1": (24.8, -7.7), "r_2021FY": (23.4, -16.4), "r_2022H1": (2.4, 2.3), "r_2022FY": (58.2, 14.4), "r_2023H1": (-28.3, -3.0),
      "r_2023FY": (-15.9, -3.0), "r_2024H1": (-23.2, -.8), "r_2024FY": (13.6, -3.3), "r_2025H1": (-18.4, 1.9), "r_2025FY": (-171.4, 1.1), "r_2026H1": (-112.9, -13.7)}
wr("hedge_in_revenue.csv", ["doc", "metal", "value"], [[d, m, v] for d, p in HR.items() for m, v in zip(("copper", "zinc"), p)] + [["r_2025FY", "gold", -.1]])
wr("accounts_tonnes.csv", ["half", "metal", "sold"], [["2018H1", m, v] for m, v in zip(("copper", "zinc", "lead", "gold", "silver", "molybdenum"), (229651, 92293, 20875, 72479, 4552894, 947))])
print("tables that do not add up:", off)
