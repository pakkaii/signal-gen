"""Independent rescoring, written from the words of frozen_choices.json; score.py is not imported. Reads revenue.csv, ounces.csv and the price file;
out_first.txt is used only for the comparison. CLASS is the reviewer's reading of the tester's search log (kept outside this folder), not something the files here can prove."""
import json, re
import numpy as np, openpyxl, pandas as pd
R = pd.read_csv("revenue.csv", parse_dates=["results_date"]).set_index("quarter"); O = pd.read_csv("ounces.csv", parse_dates=["early_date"]).set_index("quarter")
rows = list(openpyxl.load_workbook("data/CMO-Historical-Data-Monthly.xlsx", read_only=True, data_only=True)["Monthly Prices"].iter_rows(values_only=True))
c1, c2 = rows[4].index("Silver"), rows[4].index("Gold"); px = {}
for r in rows[6:]:
    if r[0]: y, m = r[0].split("M"); px.setdefault(f"{y}Q{(int(m) + 2) // 3}", []).append((r[c1], r[c2]))
px = {q: np.mean(v, axis=0) for q, v in px.items() if len(v) == 3}
back = lambda q, n: (lambda k: f"{k // 4}Q{k % 4 + 1}")(int(q[:4]) * 4 + int(q[5]) - 1 - n)
S = ["S_last", "S_yearago", "S_growth", "S_avg2y", "S_price"]; F = ["form", "F_plain", "F_avg4", "F_add"]
def build(rev=R.revenue, early=None):
    out = []
    for q in O.index[O.early_seen.isin(["copy", "excerpt"])]:
        day = O.early_date[q]; ag, au = (early or {}).get(q, (O.early_ag[q], O.early_au[q])); k = [back(q, i) for i in range(9)]
        ok = lambda x: x in R.index and R.results_date[x] <= day
        r = [rev[x] if ok(x) else np.nan for x in k]; val = lambda a, g, p: (a * px[p][0] + g * px[p][1]) / 1e6; v = val(ag, au, q)
        V = [val(O.ag[x], O.au[x], x) if ok(x) else np.nan for x in k]; f = v * r[1] / V[1]
        out.append(dict(q=q, act=rev[q], form=f, F_plain=v, F_avg4=v * sum(r[1:5]) / sum(V[1:5]), F_add=v + r[1] - V[1], S_last=r[1], S_yearago=r[4], S_growth=r[4] * r[1] / r[5], S_avg2y=(r[4] + r[8]) / 2,
                        S_price=(val(O.ag[k[1]], O.au[k[1]], q) if ok(k[1]) else np.nan) * r[1] / V[1], lead=(R.results_date[q] - day).days))
    return pd.DataFrame(out).set_index("q").dropna(subset=["form"])
T = build(); T = T.assign(out=~T.index.str[:4].astype(int).isin(range(2020, 2024))); C = T[T.out]
miss = lambda d, c: (d[c] / d.act - 1).abs() * 100
def say(n, d, f="form", s="S_last"):
    w = miss(d, f) < miss(d, s); print(f"  {n}: won {w.sum()} of {len(d)}" + (f" ({100 * w.mean():.0f}%), miss {miss(d, f).mean():.2f} v {miss(d, s).mean():.2f}" if len(d) else "")); return w
print("1. REBUILD"); full = C.dropna(subset=S); rk = {s: round(float(miss(full, s).mean()), 2) for s in S}; print("  rivals, on", len(full), "quarters:", rk, "-> hardest", min(rk, key=rk.get))
for f in F: say(f"{f}, counted", C, f); say(f"{f}, last 8", C.tail(8), f)
say("against last quarter's ounces x new prices", C, s="S_price"); say("against ounces x price without the ratio (it also uses the early ounces)", C, s="F_plain"); say("the same, before the last 8", C[:-8], s="F_plain"); say("the same, last 8", C.tail(8), s="F_plain")
print("  lead:", C.lead.min(), "to", C.lead.max(), "days, middle", C.lead.median()); txt = open("out_first.txt").read(); bad = n = 0
for q, ld, a, f, b in re.findall(r"^ (20\d\dQ\d)\s+(\d+)\s+([\d.]+)\s+([\d.]+)\s+([\d.]+) S_last", txt, re.M):
    n += 1; t = T.loc[q]; bad += max(abs(t.act - float(a)), abs(t.form - float(f)), abs(t.S_last - float(b))) > .0101 or t.lead != int(ld)
for s in ["bar"] + S:
    blk = txt.split(f"== against {s}\n")[1]; ln = re.search(r"^outside 2020-23 .*$", blk, re.M)[0]
    for f, (w, of, m1, m2) in zip(F, re.findall(r"(\d+)/(\d+)\s+([\d.]+) v\s*([\d.]+)", ln)):
        d = C.dropna(subset=[f, "S_last" if s == "bar" else s]); g = "S_last" if s == "bar" else s; n += 1
        bad += (miss(d, f) < miss(d, g)).sum() != int(w) or len(d) != int(of) or abs(miss(d, f).mean() - float(m1)) > .006 or abs(miss(d, g).mean() - float(m2)) > .006
print(f"  {n} quarter rows and summary cells compared with out_first.txt; differences: {bad}")
print("2. DATES against the SEC list of filings"); r = json.load(open("data/sec/sub.json"))["filings"]["recent"]; sec = dict(zip([a.replace("-", "") for a in r["accessionNumber"]], r["filingDate"])); k = b = 0
for D, l, c in ((O, "early_link", "early_date"), (R, "link", "results_date")):
    for q in D.index:
        a = str(D[l][q]).split("/")[-1]
        if len(a) == 18: k += 1; b += sec.get(a) != str(D[c][q].date())
print(f"  {k} filing numbers looked up, {b} dates differ; counted quarters without one:", [q for q in C.index if len(str(O.early_link[q]).split('/')[-1]) != 18])
print("3. PROVENANCE")
# a = both metals reported by the search tool as coming from the early release (or a named copy), by a search that did not name that metal's figure; b = one metal or both not so; site: where the tool said it read them
CLASS = {"2015Q2": "a sec", "2015Q3": "b sec", "2015Q4": "b sec", "2016Q1": "a other", "2016Q2": "a sec", "2016Q3": "a other", "2016Q4": "a sec", "2017Q1": "a sec", "2017Q2": "b sec", "2017Q4": "a sec", "2018Q3": "a sec", "2018Q4": "a other",
         "2019Q1": "a other", "2019Q3": "a sec", "2019Q4": "b refused", "2024Q1": "a other", "2024Q2": "a unsaid", "2024Q3": "a unsaid", "2024Q4": "b other", "2025Q1": "b sec", "2025Q2": "a unsaid", "2025Q3": "a refused", "2025Q4": "a unsaid",
         "2026Q1": "a other", "2026Q2": "a unsaid", "2026Q3": "a other"}
assert set(CLASS) == set(C.index); cl = pd.Series({q: v.split()[0] for q, v in CLASS.items()}); site = pd.Series({q: v.split()[1] for q, v in CLASS.items()}); show = lambda m: " ".join(C.index[m[C.index]])
print("  a:", (cl == "a").sum(), show(cl == "a")); print("  b:", (cl == "b").sum(), show(cl == "b")); print("  site:", site.value_counts().to_dict())
A = C[(cl == "a")[C.index]]; say("class a only", A); say("class a only, last 8 of the study", A[A.index.isin(C.index[-8:])]); say("class a, its own last 8", A.tail(8)); say("class a, against last quarter's ounces x new prices", A, s="S_price"); say("a + b", C)
weak = ["2017Q4", "2019Q1", "2024Q1", "2025Q4"]; say("class a without its four weakest (2017Q4 garbled, 2019Q1 silver from a German reprint, 2024Q1 silver rounded, 2025Q4 gold not named)", A[~A.index.isin(weak)])
print("  without sites that are barred or refused:"); m = (cl == "a") & (site == "other"); say(f"site named and not barred ({show(m)})", C[m[C.index]]); m2 = (cl == "a") & site.isin(["other", "unsaid"]); say("adding those where the site was not said", C[m2[C.index]])
say("of these, with revenue of the quarter and of the one before both from Quartr", C[[m2[q] and R.how[q] == "Q" and R.how[back(q, 1)] == "Q" for q in C.index]]); print("  early release opened as a page: 2026Q3 only (a scout, before this test); held in Quartr: 2022Q2 only (not counted)")
print("4. FRAGILITY"); w = miss(C, "form") < miss(C, "S_last"); print("  lost:", list(C.index[~w]), "; wins by under 1 point:", {q: round(float(x), 2) for q, x in (miss(C, "S_last") - miss(C, "form"))[w].items() if x < 1})
for x in (1, 5, 6): print(f"  {x} fewer wins of {len(C)}: {100 * (w.sum() - x) / len(C):.0f}%", end=";")
print(); alt = R.revenue.copy(); alt["2015Q4"] = 41.9; D = build(alt).loc[C.index]; w2 = say("2015Q4 revenue 41.9, as reprinted a year later, in place of 42.7", D); print("   changes:", [q for q in C.index if w[q] != w2[q]], D.loc["2016Q1", ["act", "form", "S_last"]].astype(float).round(2).to_dict())
D = build(early={"2024Q1": (1.76e6, 10880)}).loc[C.index]; say("2024Q1 silver as the tool gave it, 'about 1.76 million'", D)
say("Kolpa in, 2025Q2 on", C[C.index >= "2025Q2"]); say("before Kolpa", C[C.index < "2025Q2"]); seen = ["2015Q4", "2016Q4", "2017Q4", "2018Q4", "2019Q4", "2024Q2", "2024Q3"] + list(C.index[-8:]); say("revenue not in the tester's log before the rules were fixed", C[~C.index.isin(seen)])
print("5. REVENUE of 2015: realised price x ounces, US$m:", {q: round((a * R_ag + g * R_au) / 1e6, 2) for q, R_ag, R_au, a, g in [("2015Q2", 16.34, 1191, 1912595, 13797), ("2015Q3", 14.67, 1074, 1844556, 14599), ("2015Q4", 14.93, 1105, 1682572, 15255)]}, "printed 47.7, 42.7, 42.7; year 183.556")
q = "2026Q3"; print("6. RATIO for the next forecast:", round(R.revenue[q] / ((O.ag[q] * px[q][0] + O.au[q] * px[q][1]) / 1e6), 3))
