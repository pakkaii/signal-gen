"""data/partner.csv: US Linzess sales from the results releases of Allergan and AbbVie (first number of the first US row, three-month table)."""
import csv, pathlib, re, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "c_enanta")); from text import body; from get_dates import D as ABBV
sys.stdout.reconfigure(encoding="utf-8")
H = pathlib.Path(__file__).resolve().parent; D = H / "data"; E = H.parent / "c_enanta/data"
AGN = {"2017Q4": "2018-02-06", "2018Q1": "2018-04-30", "2018Q2": "2018-07-26", "2018Q4": "2019-01-29", "2019Q2": "2019-08-06", "2019Q3": "2019-11-05", "2019Q4": "2020-02-10"}
def rows(p, pat):
    L = body(p); out = []
    for i, l in enumerate(L):
        if re.fullmatch(pat, l.strip("| "), re.I):
            v = []
            for x in L[i + 1:i + 40]:
                x = x.strip("| ")
                if not x: continue
                if re.search(r"[A-Za-z]{3}", x): break
                v.append(0.0 if x in "—–-" else float(x.replace(",", "").strip("()$ ") or 0) if re.fullmatch(r"[($ \d,.)]+", x) else x)
            out.append(v)
    return out
OUT, chk = {}, {}
for q, d in AGN.items():
    r = rows(D / f"agn_{q}.html", r"Linzess®"); OUT[q] = (d, r[0][0], "Allergan's release, US table"); chk[q] = r; print(q, [x[:2] for x in r])
f = chk["2018Q4"][1]; OUT["2018Q3"] = ("2018-10-30", round(f[0] - OUT["2018Q4"][1] - OUT["2018Q1"][1] - OUT["2018Q2"][1], 1), "full year 2018 less the three other quarters")
print("2018Q3 derived", OUT["2018Q3"][1], "year-ago column of 2019Q3:", chk["2019Q3"][0][1])
OUT["2016Q4"] = ("2017-02-08", chk["2017Q4"][0][1], "year-ago column of the Oct-Dec 2017 release")
y17 = chk["2017Q4"][1][0]; OUT["2017Q3"] = ("2017-11-01", round(y17 - OUT["2017Q4"][1] - chk["2018Q1"][0][1] - chk["2018Q2"][0][1], 1), "full year 2017 less the three other quarters")
for q, d in ABBV.items():
    if q < "2020Q3": continue
    r = rows(E / f"abbv_{q}.html", r"Linzess(/Constella)?\*?"); OUT[q] = (d, r[0][0], "AbbVie's release, US column"); print(q, [x[:3] for x in r[:2]])
IW = {r["quarter"]: r for r in csv.DictReader(open(D / "ironwood.csv", encoding="utf-8"))}
with open(D / "partner.csv", "w", newline="", encoding="utf-8") as h:
    w = csv.writer(h); w.writerow(["quarter", "release_date", "linzess_us_sales_musd", "how"]); [w.writerow([q, *OUT[q]]) for q in sorted(OUT)]
bad = [(q, OUT[q][1], IW[q]["linzess_us_sales_musd"]) for q in sorted(OUT) if abs(OUT[q][1] - float(IW[q]["linzess_us_sales_musd"])) > 1]; print("partner and Ironwood print sales more than $1m apart:", bad or "never")
