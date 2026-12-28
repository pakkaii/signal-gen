"""Adds up the Electricity Authority's monthly files by fuel and by Huntly unit. Writes counted.csv (GWh by month).
Prints codes it does not know. Never touches reported figures."""
import collections, csv, sys
from net import DATA, HERE


def fuel(code):
    c = code.strip().lower()
    for k, v in (("coal", "coal"), ("gas", "gas"), ("diesel", "diesel"), ("oil", "diesel"), ("hyd", "hydro"), ("geo", "geo"),
                 ("wind", "wind"), ("win", "wind"), ("sol", "solar"), ("ele", "battery"), ("bat", "battery"), ("wood", "wood")):
        if c.startswith(k):
            return v
    return "other:" + code


COLS = ["coal", "gas_thrml", "gas_cogen", "diesel", "hydro", "all", "hly_rank", "hly_5", "hly_6", "hly_other"]
if __name__ == "__main__":
    rows, odd, codes = [], collections.Counter(), collections.defaultdict(set)
    for f in sorted((DATA / "md").glob("*.csv")):
        s = dict.fromkeys(COLS, 0.0)
        for r in csv.DictReader(open(f, encoding="utf-8-sig")):
            v = sum(float(x) for k, x in r.items() if k and k.startswith("TP") and (x or "").strip("\x00 ")) / 1e6
            fu = fuel(r["Fuel_Code"])
            if fu.startswith("other"):
                odd[(f.stem, fu)] += v
            if fu != "battery":
                s["all"] += v
            if fu == "gas":
                s["gas_cogen" if r["Tech_Code"].lower().startswith("cog") else "gas_thrml"] += v
            elif fu in ("coal", "diesel", "hydro"):
                s[fu] += v
            if r["Site_Code"] == "HLY":
                codes[(r["Gen_Code"], r["Fuel_Code"], r["Nwk_Code"])].add(f.stem)
                if fu in ("coal", "gas", "diesel"):
                    g = r["Gen_Code"].lower()
                    s["hly_rank" if "1_4" in g else "hly_5" if "e3p" in g else "hly_6" if "p40" in g else "hly_other"] += v
        rows.append([f.stem] + ["%.4f" % s[c] for c in COLS])
    with open(HERE / "counted.csv", "w", newline="", encoding="utf-8") as g:
        w = csv.writer(g); w.writerow(["month"] + [c + "_gwh" for c in COLS]); w.writerows(rows)
    print(len(rows), "months", rows[0][0], rows[-1][0]); print("unknown fuels:", dict(odd) or "none")
    for k, v in sorted(codes.items()):
        print(k, len(v), min(v), max(v))
