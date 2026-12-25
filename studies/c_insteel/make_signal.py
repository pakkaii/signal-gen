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
    n = next(x for x in z.namelist() if os.path.basename(x).lower() in ("fstldata.txt", "pstldata.txt"))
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


def main():
    rows, ctry = [], []
    for path in sorted(glob.glob("data/zip/*.zip")):
        b = os.path.basename(path)
        ym = re.search(r"_(\d{4})\.zip", b).group(1)
        vint = "prelim" if b.startswith("steelp") else "final"
        stamp, o = read(path)
        for (y, m, p), L in sorted(o.items()):
            if f"{y % 100:02d}{m:02d}" != ym: print("month in file differs", b, y, m); continue
            v = sum(x[1] for x in L); t = sum(x[2] for x in L); du = sum(x[1] * month_rate(x[0], y, m) for x in L)
            rows.append([y, m, p, vint, round(t, 1), round(v), round(du), round(v / t, 2), round((v + du) / t, 2), stamp, b])
            for x in L: ctry.append([y, m, p, vint, x[0], x[1], x[2]])
    rows.sort(key=lambda r: (r[2], r[0], r[1], r[3]))
    with open("data/monthly.csv", "w", newline="") as f:
        w = csv.writer(f); w.writerow("year month product vintage tonnes customs_value duty value_per_t landed_per_t file_stamp file".split()); w.writerows(rows)
    with open("data/by_country.csv", "w", newline="", encoding="utf8") as f:
        w = csv.writer(f); w.writerow("year month product vintage country value tonnes".split()); w.writerows(ctry)
    print(len(rows), "rows")


if __name__ == "__main__":
    main()
