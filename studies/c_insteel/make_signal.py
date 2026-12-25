"""Reads the saved Census zip files and writes data/monthly.csv: carbon wire rod and drawn wire by month, vintage:
tonnes, customs value, duty at the steel tariff rate in force (by country of origin and day), landed price per tonne."""
import calendar, csv, datetime as dt, glob, io, os, re, zipfile
D = dt.date
EU = {"Austria","Belgium","Bulgaria","Croatia","Cyprus","Czech Republic","Czechia","Denmark","Estonia","Finland","France","Germany",
      "Greece","Hungary","Ireland","Italy","Latvia","Lithuania","Luxembourg","Malta","Netherlands","Poland","Portugal","Romania",
      "Slovakia","Slovenia","Spain","Sweden","Federal Republic of Germany"}


def rate(c, d):
    """Section 232 steel duty (Federal Register proclamations; see frozen_choices.json)."""
    uk = c == "United Kingdom"
    if d < D(2018, 3, 23): return 0.0
    if d >= D(2025, 6, 4): return .25 if uk else .50
    if d >= D(2025, 3, 12): return .25
    if c in ("Argentina", "Australia", "Brazil") or c in ("South Korea", "Korea, South", "Korea"): return 0.0
    if c in ("Canada", "Mexico"): return .25 if D(2018, 6, 1) <= d < D(2019, 5, 20) else 0.0
    if c in EU: return .25 if D(2018, 6, 1) <= d < D(2022, 1, 1) else 0.0
    if uk: return .25 if D(2018, 6, 1) <= d < D(2022, 6, 1) else 0.0
    if c == "Japan": return .25 if d < D(2022, 4, 1) else 0.0
    if c == "Ukraine": return .25 if d < D(2022, 6, 1) else 0.0
    if c == "Turkey": return .50 if D(2018, 8, 13) <= d < D(2019, 5, 21) else .25
    return .25


def month_rate(c, y, m):
    n = calendar.monthrange(y, m)[1]
    return sum(rate(c, D(y, m, k)) for k in range(1, n + 1)) / n


def read(path):
    z = zipfile.ZipFile(path)
    n = next((x for x in z.namelist() if os.path.basename(x).lower() in ("fstldata.txt", "pstldata.txt")), None)
    if n is None: return exhibit(z, path)
    stamp = dt.datetime(*z.getinfo(n).date_time).date()
    out = {}
    for ln in z.read(n).decode("latin1").splitlines():
        if len(ln) < 100: continue
        ctry, comm, typ = ln[5:35].strip(), ln[36:76].strip().upper(), ln[77:78]
        if typ != "C": continue
        p = "rod" if comm.startswith("WIRE ROD") else "wire" if comm.startswith("WIRE DRAWN") else None
        if not p: continue
        f = ln[78:].split()
        val, met, mo, yr = float(f[0]), float(f[3]), int(f[5]), int(f[6])
        out.setdefault((yr, mo, p), []).append((ctry, val, met))
    return stamp, out


def exhibit(z, path):
    """Files without the country table (see frozen_amendment.json): national total of exhibit 1c, stored as country ALL."""
    import xlrd
    n = next(x for x in z.namelist() if os.path.basename(x).lower() in ("steel1cf.xls", "steel1cp.xls"))
    s = xlrd.open_workbook(file_contents=z.read(n)).sheet_by_index(0); ym = re.search(r"_(\d{4})\.zip", path).group(1); out = {}
    for i in range(s.nrows):
        r = [c for c in s.row_values(i) if c not in ("", None)]
        if r and str(r[0]).strip().upper() in ("WIRE RODS", "WIRE DRAWN"):
            out[(2000 + int(ym[:2]), int(ym[2:]), "rod" if "ROD" in str(r[0]).upper() else "wire")] = [("ALL", 1000 * r[2], r[1])]
    head = " ".join(str(c) for i in range(10) for c in s.row_values(i))
    assert calendar.month_name[int(ym[2:])] in head and "20" + ym[:2] in head, (path, head)
    return dt.datetime(*z.getinfo(n).date_time).date(), out


def main():
    rows, ctry, good = [], [], {}
    for path in sorted(glob.glob("data/zip/*.zip")):
        b = os.path.basename(path)
        ym = re.search(r"_(\d{4})\.zip", b).group(1)
        vint = "prelim" if b.startswith("steelp") else "final"
        try: stamp, o = read(path)
        except zipfile.BadZipFile: print("damaged file, skipped:", b); continue
        if o and all(f"{y % 100:02d}{m:02d}" != ym for y, m, _ in o):
            print("country table is for another month, not used:", b, sorted({k[:2] for k in o}))
            try: stamp, o = exhibit(zipfile.ZipFile(path), path)
            except StopIteration: continue
        for (y, m, p), L in sorted(o.items()):
            if f"{y % 100:02d}{m:02d}" != ym: print("country table is for another month, not used:", b, y, m); continue
            v = sum(x[1] for x in L); t = sum(x[2] for x in L); du = sum(x[1] * month_rate(x[0], y, m) for x in L)
            rows.append([y, m, p, vint, round(t, 1), round(v), round(du), round(v / t, 2), round((v + du) / t, 2), stamp, b])
            good[(y, m, p, vint)] = [[y, m, p, vint, x[0], x[1], x[2]] for x in L]
    # amendment 1: a month whose final file has no country table (or another month's) takes the preliminary country table, else the national total
    # (also when the final file itself is gone from the site: February 2016, March 2020 and others)
    last = max(k[0] * 12 + k[1] for k in good if k[3] == "final")
    for mi in range(2010 * 12 + 1, last + 1):
        y, m = (mi - 1) // 12, (mi - 1) % 12 + 1
        for p in ("rod", "wire"):
            g = good.get((y, m, p, "final"))
            if g and g[0][4] != "ALL": continue
            q = good.get((y, m, p, "prelim"))
            if q and q[0][4] != "ALL": good[(y, m, p, "final")] = [r[:3] + ["final"] + r[4:] for r in q]; print("preliminary country table used for", y, m, p)
            elif g: print("national total used for", y, m, p)
            else: print("NOTHING for", y, m, p)
    for k in sorted(good): ctry += good[k]
    rows.sort(key=lambda r: (r[2], r[0], r[1], r[3]))
    with open("data/monthly.csv", "w", newline="") as f:
        w = csv.writer(f); w.writerow("year month product vintage tonnes customs_value duty value_per_t landed_per_t file_stamp file".split()); w.writerows(rows)
    with open("data/by_country.csv", "w", newline="", encoding="utf8") as f:
        w = csv.writer(f); w.writerow("year month product vintage country value tonnes".split()); w.writerows(ctry)
    print(len(rows), "rows")


if __name__ == "__main__":
    main()
