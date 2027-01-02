"""Reads page 17 of INAC's weekly PDF (cattle by month and company, 2026) up to September and saves quarters locally.
Prints checks only, no head count."""
import json, pathlib, re, sys
import pdfplumber
from inputs import cattle
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
D = pathlib.Path(__file__).resolve().parent / "data"
num = lambda s: float(s.replace(".", "")) if re.fullmatch(r"\d{1,3}(\.\d{3})*", s) else None
MON = "enero febrero marzo abril mayo junio julio agosto septiembre octubre noviembre diciembre".split()


def table(pdf):
    """numbers are set flush right; the total row shows the right edge of each month. A month without a number is zero.
    Each row's months must add up to its own total"""
    w = pdf.pages[16].extract_words(); top = min(x["top"] for x in w if x["text"] == "febrero")
    line = lambda y: sorted([x for x in w if abs(x["top"] - y) < 2.5 and num(x["text"]) is not None], key=lambda x: x["x1"])
    tot = next(x for x in w if x["text"] == "Total" and x["top"] > top + 50)
    edge = [x["x1"] for x in line(tot["top"])]; assert len(edge) == 13
    out = {}
    for p, k in (("PULSA", "pulsa"), ("CANELONES", "canelones"), ("BREEDERS", "bpu"), ("COLONI", "last shown"), ("Total", "total")):
        y = next(x["top"] for x in w if x["text"].startswith(p) and x["top"] > top + 5)
        r = {}
        for x in line(y):
            i = min(range(13), key=lambda j: abs(edge[j] - x["x1"])); assert abs(edge[i] - x["x1"]) < 5
            r[i + 1] = num(x["text"])
        assert abs(sum(v for m, v in r.items() if m < 13) - r[13]) < 1, k
        out[k] = {m: v for m, v in r.items() if m < 13}
    return out


if __name__ == "__main__":
    pdf = pdfplumber.open(D / "inac/informe_faena.pdf"); T = table(pdf)
    print("rows read:", {k: len(v) for k, v in T.items()})
    # the same PDF prints national months on page 12: two readings must agree
    P = {}
    for l in (pdf.pages[11].extract_text() or "").split("\n"):
        p = l.split()
        if p and p[0] in MON:
            n = [num(x) for x in p[1:] if num(x) is not None]; P[MON.index(p[0]) + 1] = n
    print("national months of 2026 on page 12 equal page 17:", sum(P[m][-1] == T["total"][m] for m in range(1, 10)), "of 9")
    C = {}
    for y, m, n, h in cattle():
        if y in (2024, 2025): C[y, m] = C.get((y, m), 0) + h
    d = [abs(P[m][y - 2024] / C[y, m] - 1) * 100 for y in (2024, 2025) for m in range(1, 13)]
    print(f"national months of 2024 and 2025, PDF against monthly file: average gap {sum(d)/24:.2f}%, largest {max(d):.2f}%")
    Q = {f"2026Q{q}": {"own": sum(T[k].get(m, 0) for k in ("pulsa", "canelones", "bpu") for m in range(3 * q - 2, 3 * q + 1)),
                       "nat": sum(T["total"][m] for m in range(3 * q - 2, 3 * q + 1))} for q in (1, 2, 3)}
    print("months present for our three companies, January to September:", [sum(m in T[k] for m in range(1, 10)) for k in ("pulsa", "canelones", "bpu")])
    own = sum(v["own"] for v in Q.values()); cap = sum(v for m, v in T["last shown"].items())
    print(f"ceiling for the hidden Carrasco row: {100*cap/own:.0f}% of our three companies' January to September sum (upper limit, not an estimate)")
    json.dump(Q, open(D / "inac2026.json", "w")); print("saved locally")
