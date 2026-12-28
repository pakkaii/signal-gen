"""Later checks, written before the first score was seen and run after it. No figure of an arm, no forecast, no signed miss is printed."""
import contextlib, csv, io, statistics as st, zipfile, pathlib
import score as s
H = pathlib.Path(__file__).resolve().parent
ALL = [f for c, k, y in sorted(s.G, key=lambda t: (t[2], t[1], t[0])) for f in [s.forecast(c, k, y)] if f]
s.YRULES = list(dict.fromkeys(k for r in ALL for k in r["W"])); C = [r for r in ALL if s.out23(r)]; s.SCALE = s.scales(C)
# 1. our forecasts once more with separate code, written from the words of frozen_choices.json
g = {(r["company"], r["kind"], int(r["year"])): float(r["owners_profit"]) for r in csv.DictReader(open(H / "reported.csv", encoding="utf8"))}
a = {}
for r in csv.DictReader(open(H / "data" / "arms.csv", encoding="utf8")):
    if (r["printed"][:4] == r["year"]): a.setdefault((r["company"], r["arm"], r["from_month"] + "-" + r["to_month"], int(r["year"])), float(r["rmb_million"]))
z = zipfile.ZipFile(H.parent / "c_largo" / "data" / "eurofxref-hist-2026-12-23.zip")
fx = [(r["Date"], float(r["HKD"]) / float(r["CNY"])) for r in csv.DictReader(io.TextIOWrapper(z.open(z.namelist()[0]), "utf8")) if r["CNY"].strip() not in ("", "N/A")]
def rate(y, q): return st.mean(v for d, v in fx if d[:4] == str(y) and int(d[5:7]) in ((1, 2, 3) if q == "1-3" else (7, 8, 9)))
def tai(y, q): return rate(y, q) * (.751 * a["tai", "life", q, y] + a["tai", "general", q, y] + a["tai", "pension", q, y] + (.75 if y > 2020 else 1) * a["tai", "reinsurance", q, y])
def re_(y, q): return a["re", "p&c", q, y] + a["re", "life", q, y] + (.643 if y > 2018 or (y == 2018 and q == "1-9") else .9318) * a["re", "continent", q, y]
def za(y, q): return a["za", "company", q, y]
worst = 0
for r in ALL:
    c, y = r["co"], r["y"]; f = {"tai": tai, "re": re_, "za": za}[c]
    if r["kind"] == "H": v = (g.get((c, "H", y - 1)) if (c, "H", y - 1) in g else None); v = None if v is None else v + f(y, "1-3") - f(y - 1, "1-3")
    elif c == "re": v = g[c, "Y", y - 1] + f(y, "1-9") - f(y - 1, "1-9")
    else: v = (g[c, "H", y] + g[c, "Y", y - 1] - g[c, "H", y - 1]) + f(y, "7-9") - f(y - 1, "7-9") if (c, "H", y - 1) in g else None
    if v is None: print("  not repeated:", s.lab(r)); continue
    worst = max(worst, abs(v - r["ours"]))
print(f"1. second calculation of {len(ALL)} forecasts: largest difference {worst:.4f} million")
# 2. odd periods taken out
for t, out in (("without China Taiping's year 2025 (profit three times the year before)", {("tai", "Y", 2025)}), ("without ZhongAn's year 2024 (year-ago base with the one-off gain)", {("za", "Y", 2024)}),
               ("without both", {("tai", "Y", 2025), ("za", "Y", 2024)}), ("without China Taiping's half 2024 (arms change their accounting rules)", {("tai", "H", 2024)})):
    b = io.StringIO()  # misses are held back: set beside the full pool they would give away the one period taken out
    with contextlib.redirect_stdout(b): s.table([r for r in C if (r["co"], r["kind"], r["y"]) not in out], t)
    print("2. " + t + ": won " + " and ".join(x.split("won ")[1].split(";")[0] for x in b.getvalue().splitlines() if x.startswith("     ours")) + ";" + [x for x in b.getvalue().splitlines() if "GRADE" in x][0])
# 3. where rules agree and where not (China Re: arms on old rules, group on new ones since 2023)
s.table([r for r in C if r["co"] == "re" and r["y"] > 2023], "3. China Re since 2024", least=1); s.table([r for r in C if r["co"] == "re" and r["y"] < 2020], "3. China Re 2017 to 2019", least=1)
# 4. one simple rival at a time: how often do we win
print("\n4. against single plain rivals, share of the average half or year")
for nm in ("a year ago", "last half", "average of last 4 halves", "a year ago x growth of middle of the five, to date", "half average of last 4, half a year ago x growth of middle of the five, to date"):
    o = [(abs(r["ours"] - r["a"]) / s.SCALE[r["co"], r["kind"]], abs(r["F"][nm] - r["a"]) / s.SCALE[r["co"], r["kind"]]) for r in C if nm in r["F"]]
    print(f"   {nm}: ours {st.mean(x for x, _ in o):.1%}, rival {st.mean(x for _, x in o):.1%}, won {sum(x < y for x, y in o)} of {len(o)}")
# ---- written AFTER the score was seen ----
def corr(p): x, y = zip(*p); return st.correlation(x, y)
print("\n5. China Taiping alone against single plain rivals, share of the average half or year (share of the period itself)")
T = [r for r in C if r["co"] == "tai"]
for nm in ("a year ago", "last half", "average of last 4 halves", "a year ago x growth of middle of the five, to date"):
    o = [(abs(r["ours"] - r["a"]), abs(r["F"][nm] - r["a"]), s.SCALE["tai", r["kind"]], abs(r["a"])) for r in T if nm in r["F"]]
    print(f"   {nm}: ours {st.mean(x / z for x, _, z, _ in o):.1%} ({st.mean(x / q for x, _, _, q in o):.1%}), rival {st.mean(y / z for _, y, z, _ in o):.1%} ({st.mean(y / q for _, y, _, q in o):.1%}), won {sum(x < y for x, y, _, _ in o)} of {len(o)}")
def move(r): b = r["F"]["a year ago"]; z = s.SCALE[r["co"], r["kind"]]; return (r["ours"] - b) / z, (r["a"] - b) / z
print("6. link of our change with the real one, by company, all periods with 2020 to 2023:", {c: (round(corr([move(r) for r in ALL if r["co"] == c]), 2), sum(move(r)[0] * move(r)[1] > 0 for r in ALL if r["co"] == c), sum(r["co"] == c for r in ALL)) for c in ("tai", "re", "za")})
print("   China Taiping, counted, without its year 2025:", round(corr([move(r) for r in T if (r["kind"], r["y"]) != ("Y", 2025)]), 2))
# 7. is China Re's reading at fault? its arms' sum against the group's own figure in the same notice
G = {k[2:]: v for k, v in a.items() if k[0] == "re" and k[1] == "group"}
if G:
    p = [(re_(y, q), v) for (q, y), v in G.items() if ("re", "life", q, y) in a]
    d = [(re_(y, q) - re_(y - 1, q), v - G[q, y - 1]) for (q, y), v in G.items() if (q, y - 1) in G and ("re", "life", q, y - 1) in a]
    print(f"7. China Re, arms' sum against the group's own profit in the same notices: levels {corr(p):.2f} ({len(p)}), changes {corr(d):.2f}, same direction {sum(x * y > 0 for x, y in d)} of {len(d)}")
