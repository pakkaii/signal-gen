"""Adds up all codes beginning with 2601 by month from the yearly customs files to data/customs.csv. Checks: twelve month
headings in order; the months add to the file's own total column; prints counts and a fingerprint, never a value."""
import csv, hashlib, pathlib, re, openpyxl
D = pathlib.Path(__file__).resolve().parent / "data"
ES = "enero febrero marzo abril mayo junio julio agosto septiembre octubre noviembre diciembre".split()
out = []
for y in range(2014, 2027):
    R = list(openpyxl.load_workbook(D / f"customs/{y}.xlsx", read_only=True, data_only=True).worksheets[0].iter_rows(values_only=True))
    h = next(r for r in R if any(str(c).strip().startswith("Código Arancelario") for c in r))
    k = next(j for j, c in enumerate(h) if str(c).strip().startswith("Código Arancelario"))
    col = {}
    for j, c in enumerate(h):
        m = re.fullmatch(r"\s*([A-Za-z]+)\s*-\s*(\d{4})\s*", str(c))
        if m: assert int(m[2]) == y; col[ES.index(m[1].lower()) + 1] = j
    assert sorted(col) == list(range(1, len(col) + 1)) and len(col) == (11 if y == 2026 else 12), y
    S = [r for r in R if re.fullmatch(r"2601\d{4}", str(r[k]).strip())]
    v = {m: sum(float(r[j] or 0) for r in S) for m, j in col.items()}
    tot = sum(float(r[max(col.values()) + 1] or 0) for r in S)
    assert abs(sum(v.values()) - tot) < 1 and all(x > 0 for x in v.values()), (y, "total")
    print(y, "codes", [str(r[k]) for r in S], "months", len(col), "adds up")
    out += [[f"{y}-{m:02d}", round(v[m], 2)] for m in sorted(v)]
with open(D / "customs.csv", "w", newline="") as f: w = csv.writer(f); w.writerow(["month", "usd"]); w.writerows(out)
print(len(out), "months; fingerprint", hashlib.sha256((D / "customs.csv").read_bytes().replace(b"\r\n", b"\n")).hexdigest()[:16])
