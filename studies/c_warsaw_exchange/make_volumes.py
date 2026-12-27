"""Reads the quarter-end monthly files into data/volumes.csv (local). Quarter = year to date less the earlier year to date, as first printed.
2016 comes from the comparison columns of the 2017 files. Prints only checks, no values."""
import csv
import pathlib
import re
import sys

import openpyxl

H = pathlib.Path(__file__).resolve().parent
NUM = (int, float)


def norm(s):
    return re.sub(r"\s+", " ", str(s or "")).strip().lower()


def read(path, cols=(4, 5)):
    """returns {field: (ytd, ytd a year earlier)}"""
    ws = openpyxl.load_workbook(path, data_only=True).worksheets[0]
    sec, sub, out = "", "", {}
    for r in ws.iter_rows(min_col=1, max_col=7, values_only=True):
        a = norm(r[0])
        if not a:
            continue
        for key in ("główny rynek", "newconnect", "globalconnect", "instrumenty pochodne", "catalyst", "treasury", "produkty strukturyzowane i etf",
                    "energia elektryczna", "prawa majątkowe", "gaz ziemny", "rejestr gwarancji", "towary rolno"):
            if a.startswith(key) and not isinstance(r[1], NUM):
                sec, sub = key, ""
        if a.startswith("ogółem"):
            sub = "total"
        if a.startswith("średnie dzienne"):
            sub = "avg"
        v = (r[cols[0]], r[cols[1]])
        f = None
        if sec in ("główny rynek", "newconnect"):
            p = "main" if sec == "główny rynek" else "nc"
            if sub == "total" and a.startswith("wartość obrotu - arkusz"):
                f = p + "_book"
            elif sub == "total" and a.startswith("wartość obrotu - transakcje pakiet"):
                f = p + "_block"
            elif sub == "avg" and a.startswith("wartość obrotu - arkusz") and p == "main":
                f = "avg_book"
            elif a.startswith("wig na koniec"):
                f = "wig_end"
        elif sec in ("energia elektryczna", "gaz ziemny", "prawa majątkowe") and "wolumen" in a and "mwh" in a:
            p = {"energia elektryczna": "power", "gaz ziemny": "gas", "prawa majątkowe": "cert"}[sec]
            f = p + ("_spot" if "spot" in a else "_fwd" if "termin" in a else "_??")
        if f:
            if f in out:
                raise ValueError(f"{path.name}: {f} twice")
            out[f] = tuple(x if isinstance(x, NUM) else 0.0 if f == "cert_fwd" else None for x in v)
    out.setdefault("cert_fwd", (0.0, 0.0))      # the row is left out of the 2018 to early 2020 files, when nothing traded forward
    return out


if __name__ == "__main__":
    D = {p.stem: read(p) for p in sorted((H / "data" / "files").glob("*.xlsx"))}
    # The March 2024 link on the exchange's list is dead (404). January to March = the April 2024 file's January to April less its April.
    apr = H / "data" / "extra" / "2024-04.xlsx"
    y4, m4 = read(apr), read(apr, (1, 2))
    t = {f: tuple(a - b for a, b in zip(y4[f], m4[f])) for f in y4 if f not in ("avg_book", "wig_end")}
    n = [round(y4["main_book"][i] / y4["avg_book"][i]) - round(m4["main_book"][i] / m4["avg_book"][i]) for i in (0, 1)]
    t["avg_book"] = tuple(t["main_book"][i] / n[i] for i in (0, 1))
    t["wig_end"] = (D["2025Q1"]["wig_end"][1], D["2023Q1"]["wig_end"][0])
    D["2024Q1"] = t
    D = dict(sorted(D.items()))
    fields = ["main_book", "main_block", "nc_book", "nc_block", "power_spot", "power_fwd", "gas_spot", "gas_fwd", "cert_spot", "cert_fwd"]
    for q, d in D.items():
        miss = [f for f in fields + ["avg_book", "wig_end"] if f not in d or d[f][0] is None or d[f][1] is None]
        if miss:
            print("CHECK", q, "missing", miss)
    ytd = {f"2016Q{k}": {f: x[1] for f, x in D[f"2017Q{k}"].items()} for k in (1, 2, 3, 4)}
    ytd.update({q: {f: x[0] for f, x in d.items()} for q, d in D.items()})
    rows = []
    for q in sorted(ytd):
        y, k = q[:4], int(q[5])
        p = f"{y}Q{k - 1}"
        if k > 1 and p not in ytd:
            print("CHECK", q, "no earlier file")
            continue
        val = lambda f: ytd[q].get(f, 0) - (ytd[p].get(f, 0) if k > 1 else 0)
        r = {"quarter": q, **{f: val(f) for f in fields}}
        s = lambda a: ytd[a]["main_book"] / ytd[a]["avg_book"]
        r["sessions"] = round(s(q)) - (round(s(p)) if k > 1 else 0)
        if abs(s(q) - round(s(q))) > .02:
            print("CHECK", q, "sessions not whole", s(q))
        r["wig_end"] = ytd[q]["wig_end"]
        if min(r[f] for f in fields if f != "cert_fwd") <= 0:
            print("CHECK", q, "zero or negative", [f for f in fields if r[f] <= 0])
        rows.append(r)
    with open(H / "data" / "volumes.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    print(len(rows), "quarters", rows[0]["quarter"], rows[-1]["quarter"], "sessions", [r["sessions"] for r in rows])
    # year to date as first printed against the same number a year later
    for q, d in D.items():
        later = D.get(f"{int(q[:4]) + 1}{q[4:]}")
        if later:
            for f in fields:
                a, b = d[f][0], later[f][1]
                if a and b is not None and abs(b / a - 1) > .005:
                    print(f"revised later: {q} {f} {100 * (b / a - 1):+.1f}%")
