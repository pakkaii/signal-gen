"""Builds data/signal.csv (US dollars by month) and data/fx.csv (ringgit per dollar, quarter average) from the saved files. Prints checks only."""
import csv, io, zipfile, pathlib, xlrd, openpyxl, datetime, collections, sys
H = pathlib.Path(__file__).resolve().parent; N = H / "data" / "ny"
def grid(f):
    if f.endswith(".xls"):
        w = xlrd.open_workbook(N / f)
        for s in w.sheets(): yield s.name, [[(xlrd.xldate_as_datetime(c.value, w.datemode) if c.ctype == 3 else c.value) for c in s.row(i)] for i in range(s.nrows)]
    else:
        for s in openpyxl.load_workbook(N / f, data_only=True).worksheets: yield s.title, [list(r) for r in s.iter_rows(values_only=True)]
OUT = collections.defaultdict(dict); prob = []
def vlt(f, tag):
    for name, g in grid(f):
        h = next(i for i, r in enumerate(g) if str(r[0]).strip() == "Month")
        col = {}
        for j in range(len(g[h])):
            t = (str(g[h - 1][j] or "") + " " + str(g[h][j] or "")).strip()
            for k, w in (("commission", "Agent Commission"), ("marketing", "Marketing Allowance"), ("capital", "Capital Award"), ("net_win", "Net Win"), ("education", "Education Contribution"), ("admin", "Gaming Floor & Admin")):
                if t == w: col[k] = j
        if "commission" not in col or "net_win" not in col: prob.append((f, name, "columns", col)); continue
        tot = collections.Counter(); last = None
        for r in g[h + 1:]:
            if isinstance(r[0], datetime.datetime):
                m = r[0].strftime("%Y-%m")
                v = {k: r[j] for k, j in col.items() if isinstance(r[j], (int, float))}
                if v.get("net_win"):
                    for k in ("commission", "marketing", "capital"): OUT[m][f"{tag}_{k}"] = OUT[m].get(f"{tag}_{k}", 0) + v.get(k, 0)
                    OUT[m][f"{tag}_net_win"] = v["net_win"]; tot.update(v)
                    p = sum(v.get(k, 0) for k in ("commission", "marketing", "capital", "education", "admin")) / v["net_win"]
                    if abs(p - 1) > .002: prob.append((f, name, m, "parts do not add up", round(p, 4)))
            elif str(r[0]).strip() == "Total":
                for k, j in col.items():
                    if isinstance(r[j], (int, float)) and abs(r[j] - tot[k]) > 2: prob.append((f, name, k, "total differs", round(r[j] / tot[k] - 1, 5) if tot[k] else None))
                break
def ggr(f, tag):
    for name, g in grid(f):
        h = next(i for i, r in enumerate(g) if str(r[0]).strip() == "Month"); j = max(k for k, c in enumerate(g[h]) if str(c or "").strip() == "Total GGR"); t = 0
        for r in g[h + 1:]:
            if isinstance(r[0], datetime.datetime) and isinstance(r[j], (int, float)): OUT[r[0].strftime("%Y-%m")][tag] = r[j]; t += r[j]
            elif str(r[0]).strip() == "Total":
                if abs(r[j] - t) > 2: prob.append((f, name, "total differs", round(r[j] / t - 1, 5) if t else None))
                break
vlt("rw_m.xls", "rw"); vlt("nas_m.xls", "nas"); vlt("hv_m.xls", "hv"); ggr("cat_m.xlsx", "cat_ggr"); ggr("rwc_m.xlsx", "rwc_ggr")
K = ["rw_commission", "rw_marketing", "rw_capital", "nas_commission", "nas_marketing", "nas_capital", "hv_commission", "cat_ggr", "rwc_ggr"]
ms = sorted(m for m in OUT if m >= "2011-10")
with open(H / "data" / "signal.csv", "w", newline="") as f:
    w = csv.writer(f); w.writerow(["month"] + K)
    for m in ms: w.writerow([m] + [round(OUT[m].get(k, 0), 2) for k in K])
print("months", ms[0], ms[-1], len(ms)); print("problems:", *prob, sep="\n  ")
for k in K: s = [m for m in ms if OUT[m].get(k)]; print(k, s[:1], s[-1:], len(s))
for tag in ("rw", "nas"):   # shares of net win by month group: legal percentages, public
    c = collections.OrderedDict()
    for m in ms:
        n = OUT[m].get(tag + "_net_win")
        if n: c.setdefault(tuple(round(OUT[m][f"{tag}_{k}"] / n, 3) for k in ("commission", "marketing", "capital")), []).append(m)
    print(tag, "parts of net win:", [(k, v[0], v[-1], len(v)) for k, v in c.items()])
z = zipfile.ZipFile(H.parent / "c_cmport/data/eurofxref-hist-2026-12-23.zip"); r = csv.reader(io.TextIOWrapper(z.open(z.namelist()[0]))); h = next(r); i, j = h.index("USD"), h.index("MYR")
q = collections.defaultdict(list)
for x in r:
    if x[0] >= "2011" and x[i] not in ("", "N/A") and x[j] not in ("", "N/A"): q[f"{x[0][:4]}Q{(int(x[0][5:7]) + 2) // 3}"].append(float(x[j]) / float(x[i]))
with open(H / "data" / "fx.csv", "w", newline="") as f:
    w = csv.writer(f); w.writerow(["quarter", "myr_per_usd", "days"])
    for k in sorted(q): w.writerow([k, round(sum(q[k]) / len(q[k]), 5), len(q[k])])
print("rates", min(q), max(q), "fewest days", min(len(v) for k, v in q.items() if k < "2026Q4"))
