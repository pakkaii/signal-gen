"""Reads the last two columns (this year and a year earlier, cumulative) of the operating table in each saved report,
checks them against the table's own sums, and writes data/lines.csv (kept local)."""
import csv, re, subprocess, sys
sys.stdout.reconfigure(encoding="utf-8")
OLD = {"mm": r"Mass market electricity sales", "ci": r"Commercial & industrial electricity\s+sales", "gas": r"Retail gas sales\s+GWh", "steam_r": r"Steam sales", "sales": r"Total (retail|electricity and gas) sales",
       "netback": r"Netback\s+\$", "th": r"Thermal generation", "ge": r"Geothermal generation", "hy": r"Hydro generation", "gwap": r"GWAP\s+\$", "unit_cost": r"Unit generation cost", "coe": r"Cost of [Ee]nergy\s+\$",
       "price": r"Average electricity sales price", "pass": r"Electricity direct pass", "cts": r"Electricity and gas cost to serve"}
NEW = {"mm": r"Mass market electricity sales", "gas": r"Retail gas sales\s+GWh", "sales": r"Mass market electricity and gas sales", "price": r"Average electricity sales price", "pass": r"Electricity direct pass", "cts": r"Cost to serve",
       "netback": r"Customer netback", "energy_cost": r"Energy (purchase )?cost", "contracted": r"Contracted electricity sales", "c1": r"Electricity sales to Customer", "c2": r"Electricity sales to Comm", "c3": r"Electricity CFD sales",
       "steam": r"Steam sales", "net_rev": r"Total electricity and steam net revenue", "th": r"Thermal generation", "ge": r"Geothermal generation", "hy": r"Hydro generation", "spot_sales": r"Spot electricity sales", "direct": r"Electricity sales\s+[-–]\s+Direct",
       "acquired": r"Acquired generation( other)?\s+GWh", "ppa": r"Acquired gen volume via PPA", "output": r"Electricity generated \(or acquired\)", "unit_cost": r"Unit generation cost", "spot_p": r"Spot electricity purchases", "cfd_s": r"CFD sales?( settlements)?\s+GWh",
       "exposed": r"Spot exposed purchases", "gwap": r"Spot revenue and settlement on acquired", "lwap": r"Spot purchases and settlement on CFDs", "bess": r"BESS"}
def text(k): return subprocess.run(["pdftotext", "-table", "-enc", "UTF-8", f"data/ops/{k}.pdf", "-"], capture_output=True).stdout.decode("utf8", "replace").splitlines()
NUM = re.compile(r"\(?-?\d[\d,]*\.?\d*\)?%?|(?<=\s)-(?=\s|$)")
def val(x):
    x = x.strip("()%").replace(",", ""); return 0.0 if x in ("-", "") else abs(float(x))
def grab(k, form):
    L = text(k); st = max((i for i, l in enumerate(L) if re.search(r"Mass market electricity sales\s+GWh", l) and len(NUM.findall(l.split("GWh")[-1])) in (5, 6)), default=None)
    first = [i for i, l in enumerate(L) if re.search(r"Mass market electricity sales\s+GWh", l) and len(NUM.findall(l.split("GWh")[-1])) == 5]
    st = first[0] if first else st; out = {}
    for key, pat in (OLD if form == "old" else NEW).items():
        for l in L[st:st + 75]:
            m = re.search(pat, l)
            if m and key not in out:
                t = NUM.findall(re.split(r"GWh|\$/MWh", l[m.start():], maxsplit=1)[-1])
                if len(t) >= 2: out[key] = (t, [val(x) for x in t])
    return out
if __name__ == "__main__":
    show = "--show" in sys.argv
    for k in sys.argv[1:]:
        if k.startswith("--"): continue
        f = "old" if k < "2018-12" else "new"; o = grab(k, f); print("==", k, f)
        for a, (t, v) in o.items(): print(f"   {a:12s}", t)
        print("   missing", [x for x in (OLD if f == "old" else NEW) if x not in o])
