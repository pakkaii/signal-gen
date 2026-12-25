"""Checks after the first score. Reads forecasts.csv (frozen) and forecasts_amended.csv (amendment A1)."""
import csv, datetime as dt, json, pathlib, re, subprocess
H = pathlib.Path(__file__).resolve().parent
rd = lambda f: {r["quarter"]: r for r in csv.DictReader(open(H / f, encoding="utf-8"))}
mean = lambda x: sum(x) / len(x)
RIV = ["R1", "R2", "R3", "R4", "R5", "R6"]
for name, file in (("FROZEN", "forecasts.csv"), ("AMENDED", "forecasts_amended.csv")):
    D = rd(file)
    M = {q: {n: abs(float(r[n]) - float(r["reported"])) / float(r["reported"]) * 100 for n in RIV + ["MAIN", "V1", "V2", "V3", "C"] if r[n]} for q, r in D.items()}
    C = [q for q in M if "2018Q4" <= q <= "2019Q4" or q >= "2024Q1"]
    print("\n==", name)
    c15 = [q for q in C if "R4" in M[q]]
    print("same 15 quarters where R4 exists:", {n: round(mean([M[q][n] for q in c15]), 2) for n in ["MAIN", "V1"] + RIV}, "MAIN closer than R4 in", sum(M[q]["MAIN"] < M[q]["R4"] for q in c15))
    for lab, s in (("counted", C), ("last 8", C[-8:]), ("2024-2026", [q for q in C if q > "2023"])):
        t = {n: round(mean([M[q][n] for q in s if n in M[q]]), 2) for n in ["MAIN"] + RIV + ["C"]}
        print(lab, t)
    for r in ("R2", "R4", "R6", "C"):
        s = [q for q in C if r in M[q]]
        base = mean([M[q][r] - M[q]["MAIN"] for q in s])
        drop = sorted((mean([M[p][r] - M[p]["MAIN"] for p in s if p != q]), q) for q in s)
        print(f"MAIN minus {r}: lead {base:.2f} points; leave one out: lowest {drop[0][0]:.2f} without {drop[0][1]}, highest {drop[-1][0]:.2f} without {drop[-1][1]}")
    s = [q for q in C if q != "2019Q3"]
    print("without 2019Q3:", {n: round(mean([M[q][n] for q in s if n in M[q]]), 2) for n in ["MAIN"] + RIV + ["C"]}, "wins vs R6", sum(M[q]["MAIN"] < M[q]["R6"] for q in s), "vs R2", sum(M[q]["MAIN"] < M[q]["R2"] for q in s))
    print("signs of the last eight misses (forecast above + / below -):", " ".join("+" if float(D[q]["MAIN"]) > float(D[q]["reported"]) else "-" for q in C[-8:]))
# lead: release date minus the day INDEC's calendar gives for the last month's index
cpi = {"2018Q4": "2019-01-15", "2019Q1": "2019-04-16", "2019Q2": "2019-07-16", "2019Q3": "2019-10-16", "2024Q1": "2024-04-12", "2024Q2": "2024-07-12",
       "2024Q3": "2024-10-10", "2024Q4": "2025-01-14", "2025Q1": "2025-04-11", "2025Q2": "2025-07-14", "2025Q3": "2025-10-14", "2025Q4": "2026-01-13",
       "2026Q1": "2026-04-14", "2026Q2": "2026-07-14", "2026Q3": "2026-10-13"}
F = rd("figures.csv")
lead = {q: (dt.date.fromisoformat(F[q]["release_date"]) - dt.date.fromisoformat(d)).days for q, d in cpi.items()}
print("\nlead in days:", lead, "min", min(lead.values()), "median", sorted(lead.values())[len(lead) // 2])
# our closing rate against the one CCU prints in its accounts
S = rd("signals.csv")
print("\nChilean pesos per Argentine peso, ours against CCU's accounts")
for q in S:
    f = H / f"data/ccu/fs_{q}.pdf"
    if q < "2018Q3" or not f.exists():
        continue
    t = subprocess.run(["pdftotext", "-enc", "UTF-8", "-raw", str(f), "-"], capture_output=True).stdout.decode("utf-8", "replace")
    m = re.search(r"(?:Peso argentino|Argentine pesos?)\s+ARS\s+([\d.,]+)", t)
    print(q, S[q]["close_clp"][:6], m.group(1) if m else "not read", end=" | ")
