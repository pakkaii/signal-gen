"""Workbook lines -> data/revenue.csv (local). Then compares them with the first-printed notes of the periodic reports.
Prints only equal / different, plus differences in percent."""
import csv
import pathlib
import re
import subprocess

import openpyxl
import pypdfium2

H = pathlib.Path(__file__).resolve().parent
ROW = {"shares": 8, "power_spot": 23, "power_fwd": 24, "power_fut": 25, "gas_spot": 27, "gas_fwd": 28, "gas_fut": 29, "certs": 30, "farm": 31,
       "other": 32, "trading": 21, "settlement": 36, "power": 22, "gas": 26}
ws = openpyxl.load_workbook(H / "data" / "workbook.xlsx", data_only=True)["Rachunek wyników"]
W = {}
for c in range(22, 200):
    h = ws.cell(4, c).value
    if h is None:
        break
    m = re.match(r"\d\d\.(\d\d)\.(20\d\d)", h) if isinstance(h, str) else None
    y, mo = (int(m[2]), int(m[1])) if m else (h.year, h.month)
    W[f"{y}Q{mo // 3}"] = {k: float(ws.cell(r, c).value or 0) if not isinstance(ws.cell(r, c).value, str) else 0.0 for k, r in ROW.items()}


def fmt(x):
    return f"{int(round(x)):,}".replace(",", " ")


LABEL = {"shares": r"akcjeiinneinstrumenty\D{0,60}", "settlement": r"rozliczeniatransakcji\D{0,10}", "trading": r"obs\D{1,5}obrotu\D{0,5}",
         "power": r"obr\D{1,2}tenergi\D{1,3}elektryczn\D{1,3}", "gas": r"obr\D{1,2}tgazem\D{0,3}", "certs": r"obr\D{1,2}tprawamimaj\D{0,60}"}


def squeeze(t):
    return re.sub(r"\s+", "", t).lower()


def pages(pdf):
    """page texts without white space, small letters: pdftotext first (reads more fonts), pypdfium2 as well"""
    out = []
    d = pypdfium2.PdfDocument(str(pdf))
    out += [(i + 1, squeeze(d[i].get_textpage().get_text_bounded())) for i in range(len(d))]
    r = subprocess.run(["pdftotext", "-layout", str(pdf), "-"], capture_output=True).stdout.decode("utf-8", "replace")
    out += [(i + 1, squeeze(t)) for i, t in enumerate(r.split("\f"))]
    return out


if __name__ == "__main__":
    bad = [q for q, r in W.items() if abs(r["power_spot"] + r["power_fwd"] + r["power_fut"] + r["gas_spot"] + r["gas_fwd"] + r["gas_fut"] + r["certs"] + r["farm"] + r["other"] - r["trading"]) > 2]
    print("quarters where the product lines do not add up to trading:", bad)
    cols = ["shares", "power_spot", "power_fwd", "gas_spot", "gas_fwd", "certs", "farm", "other", "trading", "settlement"]
    with open(H / "data" / "revenue.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["quarter"] + cols)
        for q, r in W.items():
            r = dict(r, power_fwd=r["power_fwd"] + r["power_fut"], gas_fwd=r["gas_fwd"] + r["gas_fut"])
            w.writerow([q] + [round(r[k], 3) for k in cols])
    print(len(W), "quarters", min(W), max(W))
    for pdf in sorted((H / "data" / "reports").glob("*.pdf")):
        q = pdf.stem[:6]
        y, k = q[:4], int(q[5])
        ps, res = pages(pdf), {}
        for name, lab in LABEL.items():
            quarter = fmt(W[q][name]).replace(" ", "")
            ytd = {fmt(sum(W[f"{y}Q{j}"][name] for j in range(1, k + 1)) + e).replace(" ", "") for e in (-1, 0, 1)}
            got, where = set(), set()
            for n, t in ps:
                for m in re.finditer(lab + r"(\d+)", t):
                    if m[1].startswith(quarter):
                        got.add("quarter"), where.add(n)
                    if k > 1 and any(m[1].startswith(x) for x in ytd):
                        got.add("ytd"), where.add(n)
            res[name] = ("+".join(sorted(got)) or "NO") + (f" p{sorted(where)[0]}" if where else "")
        print(q, "  ".join(f"{a}: {b}" for a, b in res.items()))
