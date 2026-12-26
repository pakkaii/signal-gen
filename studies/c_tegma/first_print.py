"""Looks for the workbook's division net revenue in that quarter's own release. Writes data/first_print.csv (local); prints only match or not, with digits masked."""
import csv, pathlib, re, subprocess, sys, openpyxl
sys.stdout.reconfigure(encoding="utf-8"); H = pathlib.Path(__file__).resolve().parent; D = H / "data"
s = openpyxl.load_workbook(D / "serie.xlsx", data_only=True)["Auto"]
W = {}
for c in range(3, 62):
    h = str(s.cell(5, c).value); W[f"20{h[2:4]}Q{h[0]}"] = float(s.cell(11, c).value)
def br(x): return f"{x:,.0f}".replace(",", ".")
out = []
for q, v in W.items():
    f = D / "releases" / f"{q}.pdf"
    t = subprocess.run(["pdftotext", "-layout", "-enc", "UTF-8", str(f), "-"], capture_output=True).stdout.decode("utf8", "replace") if f.exists() else ""
    th = {br(v + d) for d in range(-4, 5)} | {f"{v + d:,.0f}" for d in range(-4, 5)}; mi = {f"{v / 1000:.1f}".replace(".", ","), f"{v / 1000:.1f}"}
    hit = [k for k, S in (("thousand", th), ("million", mi)) if any(re.search(r"(?<![\d.,])" + re.escape(x) + r"(?![\d]|[.,]\d)", t) for x in S)]
    ln = [l for l in t.splitlines() if hit and any(re.search(r"(?<![\d.,])" + re.escape(x) + r"(?![\d]|[.,]\d)", l) for x in th | mi)]
    out.append([q, v, "|".join(hit), len(t)]); print(q, "MATCH " + "+".join(hit) if hit else "no match", len(t), "|", re.sub(r"\s+", " ", re.sub(r"\d", "#", ln[0]))[:110] if ln else "")
with open(D / "first_print.csv", "w", newline="", encoding="utf-8") as g: w = csv.writer(g); w.writerow(["quarter", "workbook", "match", "chars"]); w.writerows(out)
print(sum(bool(o[2]) for o in out), "of", len(out))
