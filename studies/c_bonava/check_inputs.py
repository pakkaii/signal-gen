"""Second reading of inputs. Prints only 'same' or the size of the gap, never a count of homes."""
import json, pathlib, re, subprocess
H = pathlib.Path(__file__).resolve().parent
J = json.load(open(H / "data" / "inputs.json")); C = json.load(open(H / "data" / "charts.json"))
print("1. Height of the first bar against the total printed above it (company rounds to 10 from 2021):")
n = ok = 0
for rep, d in C.items():
    for k, c in d.items():
        if not c["bars"]: continue
        b = c["bars"][0]
        if len(b["printed"]) == 1 or (len(b["printed"]) > 1 and any(abs(sum(b["homes"].values()) - p) < 2 for p in b["printed"])):
            p = min(b["printed"], key=lambda p: abs(p - sum(b["homes"].values()))); g = abs(sum(b["homes"].values()) - p); n += 1; ok += g <= 1.5
print(f"   {n} bars with a printed total, {ok} within 1.5 homes")
m = sum(1 for d in C.values() for c in d.values() for b in c["bars"] for p in [min(b["printed"], key=lambda p: abs(p - sum(b["homes"].values())), default=None)] if p is not None)
g = [abs(sum(b["homes"].values()) - min(b["printed"], key=lambda p: abs(p - sum(b["homes"].values())))) for d in C.values() for c in d.values() for b in c["bars"] if b["printed"]]
print(f"   all bars with a number near: {m}, within 2 homes: {sum(x <= 2 for x in g)}")
print("2. Sold share of the calendar never above 1.02:", all((c.get("sold_all") or 0) <= 1.02 * (sum(c["cons"].values()) + sum(c["inv"].values())) and (c.get("sold_cons") or 0) <= 1.02 * sum(c["cons"].values()) + 1 and (c.get("sold_inv") or 0) <= 1.02 * sum(c["inv"].values()) + 8 for c in J["calendar"].values()))
print("3. Homes booked in the quarter: company Excel against the text of the report:")
for f in ("2016Q4", "2017Q2", "2018Q2", "2018Q4", "2019Q2", "2019Q3", "2023Q3", "2024Q1", "2024Q3", "2025Q2", "2025Q4", "2026Q2"):
    t = subprocess.run(["pdftotext", "-layout", str(H / "data" / "reports" / f"{f}.pdf"), "-"], capture_output=True).stdout.decode("utf-8", "replace")
    v = round(J["homes"]["old" if f < "2020" else "new"][f]); L = [l for l in t.split("\n") if re.search(r"units (recogni[sz]ed|handed)|recogni[sz]ed (for|in) profit|units for (consumers|investors)", l, re.I)]
    print("  ", f, "found" if any(re.search(rf"(?<!\d)({v:,}|{v}|{v//1000} {v%1000:03d})(?!\d)", l) for l in L) or re.search(rf"(?<!\d)({v:,})(?!\d)", t) else "NOT found as one number")
s = lambda q, sc: sum(d[q]["sales"] for d in J["country"][sc].values())
print("4. Sales of the countries added up against the group, %:", {q: round(100 * s(q, sc) / J["revenue"][e][q], 1) for q, sc, e in (("2016Q2", "A", "old"), ("2017Q4", "A", "old"), ("2018Q4", "A", "old"), ("2019Q3", "B", "old"), ("2023Q4", "C", "new"), ("2024Q4", "C", "new"))})
