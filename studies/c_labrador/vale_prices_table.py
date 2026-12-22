"""Vale average realised prices per quarter: hand-checked values, each tied to the exact words in the filing.

Every snippet below must be found in the named filing (spaces ignored) or the script stops, and every
price must appear inside its snippet. Then each quarter is checked against later documents' columns.
Usage (from the project root): python -I -X utf8 studies/c_labrador/vale_prices_table.py
Writes extraction/vale_prices.csv. No internet.
"""
import csv, datetime as dt, re, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from vale_prices import SRC, to_text

# document key: (file, columns of its price table, pellet snippet, fines snippet)
# columns: quarters in printed order, None = a cell that is not a quarter's price (percent change, year to date)
D = {
 "1Q17": ("2017-04-27_0001104659-17-026579", "2017Q1 2016Q4 2016Q1", "Pellets CFR/FOB (wmt)115.9692.2767.61", "Iron ore fines CFR/FOB realized price 75.78 69.40 46.50"),
 "3Q17": ("2017-10-26_0001104659-17-063846", "2017Q3 2017Q2 2016Q3", "Pellets CFR/FOB (wmt)109.71106.6882.58", "Iron ore fines CFR/FOB realized price67.1751.3550.95"),
 "4Q17": ("2018-02-28_0001104659-18-013024", "2017Q4 2017Q3 2016Q4", "Pellets CFR/FOB (wmt) | 104.71 | 109.71 | 92.27", "Iron ore fines CFR/FOB realized price | 63.10 | 67.17 | 69.40"),
 "1Q18": ("2018-04-26_0001104659-18-026869", "2018Q1 2017Q4 2017Q1", "Pellets CFR/FOB (wmt) 120.78 104.71 115.96", "Iron ore fines CFR/FOB realized price 66.41 63.10 75.78"),
 "3Q18": ("2018-10-25_0001104659-18-063757", "2018Q3 2018Q2 2017Q3", "Pellets CFR/FOB (wmt) 114.2 114.7 109.7", "Iron ore fines CFR/FOB realized price67.062.767.2"),
 "4Q18": ("2019-03-28_0001104659-19-018066", "2018Q4 2018Q3 2017Q4", "Pellets CFR/FOB (wmt)120.1114.2104.7", "Iron ore fines CFR/FOB realized price68.467.063.1"),
 "1Q19": ("2019-05-10_0001104659-19-028354", "2019Q1 2018Q4 2018Q1", "Pellets CFR/FOB (wmt)135.9120.1120.8", "Iron ore fines CFR/FOB realized price81.168.466.4"),
 "2Q19": ("2019-08-01_0001104659-19-043163", "2019Q2 2019Q1 2018Q2", "Pellets CFR/FOB (wmt) 147.1 135.9 114.7", "Iron ore fines CFR/FOB realized price94.681.162.7"),
 "3Q19": ("2019-10-25_0001104659-19-056220", "2019Q3 2019Q2 2018Q3", "Pellets CFR/FOB (wmt) 144.1 147.1 114.2", "Iron ore fines CFR/FOB realized price89.294.667.0"),
 "4Q19": ("2020-02-21_0001104659-20-023553", "2019Q4 2019Q3 2018Q4", "Pellets CFR/FOB (wmt) 125.7 144.1 120.1", "Iron ore fines CFR/FOB realized price83.589.268.4"),
 "1Q20": ("2020-07-06_0001104659-20-080930", "2020Q1 2019Q1", "Iron ore pellets | 116.55 | 135.91", "Iron ore | 83.80 | 81.09"),
 "2Q20": ("2020-07-30_0001104659-20-088151", "2020Q2 2020Q1 2019Q2", "Pellets CFR/FOB (wmt) | 129.4 | 116.6 | 147.1", "Iron ore fines CFR/FOB realized price | 88.9 | 83.8 | 94.6"),
 "3Q20": ("2020-10-29_0001104659-20-119161", "2020Q3 2020Q2 2019Q3", "Pellets CFR/FOB (wmt)141.2129.4144.1", "Iron ore fines CFR/FOB realized price112.188.989.2"),
 "4Q20": ("2021-02-26_0001104659-21-028608", "2020Q4 2020Q3 2019Q4", "Pellets CFR/FOB (wmt) 152.6 141.2 125.7", "Iron ore fines Vale CFR/FOB realized price130.7112.183.5"),
 "1Q21": ("2021-04-27_0001104659-21-055305", "2021Q1 2020Q4 2020Q1", "Pellets CFR/FOB (wmt) 192.6 152.6 116.6", "Iron ore fines Vale CFR/FOB realized price 155.5 130.7 83.8"),
 "3Q21": ("2021-10-29_0001104659-21-131409", "2021Q3 2021Q2 2020Q3", "Pellets CFR/FOB (wmt) 249.9 254.7 141.2", "Iron ore fines Vale CFR/FOB realized price 126.7 182.8 112.1"),
 "1Q22": ("2022-05-02_0001292814-22-002044", "2022Q1 2021Q4 2021Q1", "Pellets CFR/FOB (wmt) | 194.6 | 182.6 | 192.6", "Iron ore fines Vale CFR/FOB realized price | 141.4 | 107.2 | 157.2"),
 "3Q22": ("2022-10-28_0001292814-22-004178", "2022Q3 2022Q2 2021Q3", "Pellets CFR/FOB (wmt) | 194.3 | 201.3 | 249.9", "Iron ore fines Vale CFR/FOB realized price | 92.6 | 113.3 | 127.2"),
 "1Q23": ("2023-06-07_0001292814-23-002571", "2023Q1 2022Q1", "Iron ore pellets | 162.5 | 194.6", "Iron ore fines | 108.6 | 141.4"),
 "2Q23": ("2023-07-19_0001292814-23-003105", "2023Q2 2023Q1 2022Q2", "Iron ore pellets (CFR/FOB, wmt) | 160.4 | 162.5 | 201.3", "Iron ore fines (CFR/FOB, wmt) | 98.5 | 108.6 | 113.3"),
 "3Q23": ("2023-10-27_0001292814-23-004329", "2023Q3 2022Q3 2023Q2", "Pellets CFR/FOB (wmt) | 161.2 | 194.3 | 160.4", "Iron ore fines Vale CFR/FOB realized price | 105.1 | 92.6 | 98.5"),
 "4Q23": ("2024-01-29_0001292814-24-000242", "2023Q4 2023Q3 2022Q4", "Iron ore pellets (CFR/FOB, wmt) | 163.4 | 161.2 | 165.6", "Iron ore fines (CFR/FOB, wmt) | 118.3 | 105.1 | 95.6"),
 "1Q24": ("2024-04-17_0001292814-24-001407", "2024Q1 2023Q4 - 2023Q1", "Iron ore pellets (CFR/FOB, wmt) | 171.9 | 163.4 | 5.2% | 162.5", "Iron ore fines (CFR/FOB, wmt) | 100.7 | 118.3 | -14.9% | 108.6"),
 "2Q24": ("2024-07-17_0001292814-24-002767", "2024Q2 2024Q1 - 2023Q2", "Iron ore pellets (CFR/FOB, wmt) | 157.2 | 171.9 | -8.6% | 160.4", "Iron ore fines (CFR/FOB, wmt) | 98.2 | 100.7 | -2.5% | 98.5"),
 "3Q24": ("2024-10-16_0001292814-24-003767", "2024Q3 2024Q2 - 2023Q3", "Iron ore pellets (CFR/FOB, wmt) | 148.2 | 157.2 | -5.7% | 161.2", "Iron ore fines (CFR/FOB, wmt) | 90.6 | 98.2 | -7.7% | 105.1"),
 "1Q25": ("2025-04-16_0001292814-25-001494", "2025Q1 2024Q1 - 2024Q4", "Iron ore pellets (CFR/FOB, wmt) | 140.8 | 171.9 | -18.1% | 143.0", "Iron ore fines (CFR/FOB, wmt) | 90.8 | 100.7 | -9.8% | 93.0"),
 "2Q25": ("2025-09-15_0001292814-25-003297", "2025Q2 2024Q2 - 2025Q1", "Iron ore pellets realized price, CFR/FOB 134.1 157.2 -15 % 140.8", "Iron ore fines realized price, CFR/FOB 85.1 98.2 -13 % 90.8"),
 "3Q25": ("2025-10-22_0001292814-25-003583", "2025Q3 2024Q3 - 2025Q2", "Iron ore pellets (CFR/FOB, wmt) 130.8 148.2 -11.7% 134.1", "Iron ore fines (CFR/FOB, wmt) 94.4 90.6 4.2% 85.1"),
 "4Q25": ("2026-01-27_0001292814-26-000189", "2025Q4 2024Q4 - 2025Q3", "Iron ore pellets (CFR/FOB, wmt) | 131.4 | 143.0 | -8.1% | 130.8", "Iron ore fines (CFR/FOB, wmt) | 95.4 | 93.0 | 2.6% | 94.4"),
 "1Q26": ("2026-04-17_0001292814-26-002376", "2026Q1 2025Q1 - 2025Q4", "Iron ore pellets (CFR/FOB, wmt) 133.8 140.8 -5.0 % 131.4", "Iron ore fines (CFR/FOB, wmt) 95.8 90.8 5.5 % 95.4"),
 "2Q26": ("2026-07-22_0001292814-26-003838", "2026Q2 2025Q2 - 2026Q1", "Iron ore pellets (CFR/FOB, wmt) 137.0 134.1 2.2 % 133.8", "Iron ore fines (CFR/FOB, wmt) 95.0 85.1 11.6 % 95.8"),
 "3Q26": ("2026-10-30_0001292814-26-005058", "2026Q3 2025Q3 - 2026Q2", "Iron ore pellets realized price, CFR/FOB 134.0 130.8 2% 137.0", "Iron ore fines realized price, CFR/FOB 85.1 94.4 -10% 95.0"),
}
# two releases whose price tables are pictures: the prices stand in sentences instead
T17 = "2017-07-27_0001104659-17-047202"
T18 = "2018-07-26_0001104659-18-047195"
T21 = "2021-07-29_0001104659-21-097233"
SENT = [
 (T17, "(US$ 24.4/t) from US$ 75.8/t in 1Q17 to US$ 51.3/t in 2Q17"),
 (T17, "from an average of US$ 116.0 per ton in 1Q17 to US$ 106.7 per ton in 2Q17"),
 (T18, "from an average CFR/FOB of US$ 120.8/t in 1Q18 to US$ 114.7/t in 2Q18"),
 (T18, "decreased only 5.6% (US$ 3.7/t)"),
 (T21, "realized price CFR/FOB totaled US$ 182.8/t, an increase of US$ 27.3/t compared with 1Q21"),
 (T21, "Realized prices in 2Q21 averaged US$ 254.7/t"),
 (T21, "Net revenues / Realized price1,947254.71,208192.6"),
]
R, P = "results", "production"
# quarter: (document key, column to use: 0 = the document's own quarter, doc type, first printed, date given?, note)
PLAN = {
 "2017Q1": ("1Q17", R, "yes", ""),
 "2017Q3": ("3Q17", R, "yes", ""),
 "2017Q4": ("4Q17", R, "yes", ""),
 "2018Q1": ("1Q18", R, "yes", ""),
 "2018Q3": ("3Q18", R, "yes", ""),
 "2018Q4": ("4Q18", R, "yes", "Release filed late, 87 days after quarter end."),
 "2019Q1": ("1Q19", R, "yes", ""), "2019Q2": ("2Q19", R, "yes", ""), "2019Q3": ("3Q19", R, "yes", ""),
 "2019Q4": ("4Q19", R, "yes", ""),
 "2020Q1": ("1Q20", R, "no", "DATE BLANK. 1Q20 results release not on disk. Values from a later 1Q20 financial review filed 2020-07-06 (116.55 and 83.80), same as the 2Q20 release's comparative (116.6 and 83.8). Quarter's financial statements were filed 2020-04-29."),
 "2020Q2": ("2Q20", R, "yes", ""), "2020Q3": ("3Q20", R, "yes", ""), "2020Q4": ("4Q20", R, "yes", ""),
 "2021Q1": ("1Q21", R, "yes", "Annex of the same release misprints the 4Q20 pellet price as 206.0; its main table and the 4Q20 release say 152.6. Fines restated to 157.2 in the 1Q22 release (apparently because the Midwestern System, being sold, was taken out)."),
 "2021Q3": ("3Q21", R, "yes", "Fines restated to 127.2 in the 3Q22 release (apparently because the Midwestern System, being sold, was taken out)."),
 "2021Q4": ("1Q22", R, "no", "DATE BLANK. 4Q21 results release not on disk; the 4Q21 production report has no prices. Values are the comparative in the 1Q22 release filed 2022-05-02, apparently without the Midwestern System, so fines may differ slightly from first print. Year's financial statements were filed 2022-02-25."),
 "2022Q1": ("1Q22", R, "yes", "From here fines apparently exclude the Midwestern System (being sold); previous quarter printed on the same basis."),
 "2022Q2": ("3Q22", R, "no", "DATE BLANK. 2Q22 results release not on disk. Values are the comparative in the 3Q22 release filed 2022-10-28. Quarter's financial statements were filed 2022-07-28."),
 "2022Q3": ("3Q22", R, "yes", ""),
 "2022Q4": ("4Q23", P, "no", "DATE BLANK. 4Q22 results release not on disk; the 4Q22 production report has no prices. Values are the year-ago column of the 4Q23 production report filed 2024-01-29. Year's financial statements were filed 2023-02-16."),
 "2023Q1": ("1Q23", R, "no", "DATE BLANK. 1Q23 production report and results release not on disk. Values from a 1Q23 financial review filed 2023-06-07, same as the comparative in the 2Q23 production report. Quarter's financial statements were filed 2023-04-27."),
 "2023Q2": ("2Q23", P, "yes", "First production report on disk that prints prices."),
 "2023Q3": ("3Q23", R, "no", "3Q23 production report (filed 2023-10-18 as page images, not on disk) probably printed these first; the date given is the results release, so it is on the late side."),
 "2023Q4": ("4Q23", P, "yes", ""), "2024Q1": ("1Q24", P, "yes", ""), "2024Q2": ("2Q24", P, "yes", ""),
 "2024Q3": ("3Q24", P, "yes", ""),
 "2024Q4": ("1Q25", P, "no", "DATE BLANK. 4Q24 production report (filed 2025-01-28 as page images) and results release not on disk. Values are the comparative in the 1Q25 production report filed 2025-04-16. Year's financial statements were filed 2025-02-20."),
 "2025Q1": ("1Q25", P, "yes", ""),
 "2025Q2": ("2Q25", R, "no", "DATE BLANK. 2Q25 production report (filed 2025-07-23 as page images) not on disk. Values from the 2Q25 results release in a text copy filed 2025-09-15. Quarter's financial statements were filed 2025-08-01."),
 "2025Q3": ("3Q25", P, "yes", ""), "2025Q4": ("4Q25", P, "yes", ""), "2026Q1": ("1Q26", P, "yes", ""),
 "2026Q2": ("2Q26", P, "yes", ""),
 "2026Q3": ("3Q26", R, "yes", "No separate production report this quarter: it was merged into the results release."),
}


def prev(q):
    y, n = int(q[:4]), int(q[5])
    return f"{y}Q{n-1}" if n > 1 else f"{y-1}Q4"


def qend(q):
    y, n = int(q[:4]), int(q[5])
    return dt.date(y + (n == 4), n * 3 % 12 + 1, 1) - dt.timedelta(1)


cache = {}
def squash(s):
    return re.sub(r"[\s|]+", "", s)
def has(f, snip):
    if f not in cache:
        cache[f] = squash(to_text((SRC / (f + ".htm")).read_bytes().decode("utf-8", "replace")))
    if squash(snip) not in cache[f]:
        sys.exit(f"NOT FOUND in {f}: {snip}")


def values(snip, n):
    """Prices in printed order. Run-together cells split because all have the same number of decimals (2, else 1)."""
    s = re.sub(r"^[^\d]*", "", re.sub(r"-?[\d.]+\s*%", " ", snip))
    v = re.findall(r"\d{2,3}\.\d\d", s)
    return v if len(v) == n and "".join(v) == re.sub(r"[^\d.]", "", s) else re.findall(r"\d{2,3}\.\d", s)


seen = {}   # quarter -> list of (doc file, pellet, fines)
doc = {}
for k, (f, cols, ps, fs) in D.items():
    has(f, ps); has(f, fs)
    cols = [c for c in cols.split() if c != "-"]
    pv, fv = values(ps, len(cols)), values(fs, len(cols))
    assert len(pv) == len(fv) == len(cols), (k, pv, fv, cols)
    doc[k] = {c: (p, x) for c, p, x in zip(cols, pv, fv)}
    for c in cols:
        seen.setdefault(c, []).append((f, *doc[k][c]))
for f, s in SENT:
    has(f, s)

rows = []
def add(q, date, pel, fin, pp, fp, typ, src, first, note):
    rows.append(dict(quarter=q, price_date=date, pellet_usd=pel, fines_usd=fin, pellet_usd_prev=pp, fines_usd_prev=fp,
                     doc_type=typ, source_file=src, first_printed=first, note=note))
for q, (k, typ, first, note) in PLAN.items():
    f = D[k][0]
    pel, fin = doc[k][q]
    pp, fp = doc[k].get(prev(q), ("", ""))
    add(q, "" if note.startswith("DATE BLANK") else f[:10], pel, fin, pp, fp, typ, f + ".htm", first, note)
add("2017Q2", T17[:10], "106.7", "51.3", "116.0", "75.8", R, T17 + ".htm", "yes",
    "Price table is a picture; values from the text. The 3Q17 release prints 106.68 and 51.35.")
add("2018Q2", D["3Q18"][0][:10], *doc["3Q18"]["2018Q2"], "120.8", "", R, D["3Q18"][0] + ".htm", "yes",
    f"Pellets 114.7 (previous 120.8) were in the 2Q18 release of {T18[:10]} ({T18}.htm). Its fines price is only in a picture: the text gives "
    "a fall of US$ 3.7/t, i.e. 66.4 - 3.7 = 62.7. Fines are first printed as text in the 3Q18 release, so that later date is used.")
add("2021Q2", T21[:10], "254.7", "182.8", "192.6", "", R, T21 + ".htm", "yes",
    "Values from the text. Previous fines price not printed, only the rise of US$ 27.3/t (182.8 - 27.3 = 155.5, as first printed for 1Q21).")
rows.sort(key=lambda r: r["quarter"])
assert len(rows) == 39

out = HERE / "extraction" / "vale_prices.csv"
with open(out, "w", newline="", encoding="utf-8") as h:
    w = csv.DictWriter(h, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)

print("quarter   date        days  pellet  fines   prev-p  prev-f  first  type")
for r in rows:
    d = (dt.date.fromisoformat(r["price_date"]) - qend(r["quarter"])).days if r["price_date"] else ""
    print(f"{r['quarter']}  {r['price_date']:10}  {d!s:>4}  {r['pellet_usd']:>6}  {r['fines_usd']:>6}  {r['pellet_usd_prev']:>6}  {r['fines_usd_prev']:>6}  {r['first_printed']:5}  {r['doc_type']}")
print("\nDifferences from other documents (more than rounding):")
n = 0
for r in rows:
    for f, p, x in seen[r["quarter"]]:
        n += 1
        for name, a, b in (("pellets", r["pellet_usd"], p), ("fines", r["fines_usd"], x)):
            if abs(float(a) - float(b)) > 0.0501:
                print(f"  {r['quarter']} {name}: used {a}, {f} prints {b}")
print(f"{n} comparisons of a quarter's pair")
print("quarters seen in only one document:", [q for q in PLAN if len(seen[q]) < 2])
print("\nPrevious quarter as printed v previous quarter as used:")
by = {r["quarter"]: r for r in rows}
for r in rows:
    b = by.get(prev(r["quarter"]))
    for c in ("pellet_usd", "fines_usd"):
        if b and r[c + "_prev"] and abs(float(r[c + "_prev"]) - float(b[c])) > 0.0501:
            print(f"  {r['quarter']} {c}: prints {r[c+'_prev']}, used {b[c]}")
