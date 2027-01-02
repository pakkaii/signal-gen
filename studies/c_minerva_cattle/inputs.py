"""Builds the local input tables from the saved files. Prints coverage only, never a head count.
Run: inputs.py"""
import csv, json, pathlib, re, sys, warnings
import openpyxl, xlrd
warnings.filterwarnings("ignore")
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
H = pathlib.Path(__file__).resolve().parent; D = H / "data"; B = H.parent / "f_brazil_exporters" / "data"
OWN = [(r"\bPULSA\b", (2019, 1)), (r"CARRASCO", (2019, 1)), (r"CANELONES", (2019, 1)), (r"BREEDERS|\bBPU\b", (2023, 9))]
LAST = (2026, 9)


def cattle():
    """[(year, month, company, heads)] from INAC's monthly file"""
    s = xlrd.open_workbook(str(D / "inac/bovinos.xls")).sheets()[0]
    hd = next(r for r in range(40) if "Establecimiento" in s.row_values(r))
    col = {str(v).strip(): i for i, v in enumerate(s.row_values(hd))}
    out = []
    for r in range(hd + 1, s.nrows):
        v = s.row_values(r)
        if isinstance(v[col["Año"]], float) and v[col["Establecimiento"]]:
            y, m = int(v[col["Año"]]), int(v[col["Mes"]])
            if (y, m) <= LAST:
                out.append((y, m, str(v[col["Establecimiento"]]).strip(), float(v[col["Total"]] or 0)))
    return out


def company():
    """heads and revenue by country: {(field, country): {quarter: [(workbook, value)...]}}, oldest workbook first"""
    res = {}
    fs = ["mz_minerva_2022Q1_ab53d8d9.xlsx", "mz_minerva_2023Q4_c0f751ff.xlsx", "mz_minerva_2024Q4_b1e1a90e.xlsx",
          "mz_minerva_2025Q1_05857fb7.xlsx", "mz_minerva_2025Q2_3168434a.xlsx", "mz_minerva_2025Q3_763b1517.xlsx",
          "mz_minerva_2025Q4_95a553b9.xlsx", "minerva_fundamentos.xlsx"]
    for f in fs:
        s = openpyxl.load_workbook(B / f, data_only=True)["Operational Data"]
        rows = [[c.value for c in r] for r in s.iter_rows()]
        qs = {i: (2000 + int(v[2:]), int(v[0])) for i, v in enumerate(rows[1]) if isinstance(v, str) and re.fullmatch(r"[1-4]Q\d\d", v.strip())}
        land = None
        for r in rows:
            lab = [x for x in r if isinstance(x, str)]
            if any(x in ("Brazil", "Argentina", "Colombia", "Paraguay", "Uruguay", "Others", "Australia", "Chile") for x in lab):
                land = next(x for x in lab if x in ("Brazil", "Argentina", "Colombia", "Paraguay", "Uruguay", "Others", "Australia", "Chile"))
            key = "heads" if any("Cattle Slaughtered" in x for x in lab) else "rev" if any("Gross Revenue" in x for x in lab) else None
            if key and land:
                for i, q in qs.items():
                    if isinstance(r[i], (int, float)):
                        res.setdefault((key, land), {}).setdefault(q, []).append((f, float(r[i])))
    return res


if __name__ == "__main__":
    c = cattle(); months = sorted({(y, m) for y, m, _, _ in c})
    print("INAC cattle file: months", months[0], "to", months[-1], "| rows", len(c), "| gaps", sum(1 for i in range(len(months) - 1) if (months[i + 1][0] * 12 + months[i + 1][1]) - (months[i][0] * 12 + months[i][1]) != 1))
    for pat, start in OWN:
        for n in sorted({x[2] for x in c if re.search(pat, x[2], re.I)}):
            ms = sorted((y, m) for y, m, k, h in c if k == n and h > 0 and y >= 2019)
            print("  owned:", n, "| months with cattle since 2019:", len(ms), ms[:1], ms[-1:], "| counted from", start)
    co = company()
    for k, v in co.items():
        if k[1] in ("Uruguay", "Paraguay"):
            ch = sum(1 for q, l in v.items() if abs(l[-1][1] - l[0][1]) > 0.005 * abs(l[0][1]))
            print("  company", k, "quarters", len(v), min(v), max(v), "| first and newest workbook differ by more than 0.5% in", ch)
    full = [q for q in ((y, k) for y in range(2019, 2027) for k in range(1, 5)) if all((q[0], 3 * q[1] - i) in months for i in range(3))]
    cnt = [q for q in full if q > (2019, 1) and not 2020 <= q[0] <= 2023]
    print("COUNTED quarters from the monthly file:", len(cnt))
