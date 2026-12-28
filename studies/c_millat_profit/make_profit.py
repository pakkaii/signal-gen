"""Reads gross profit from Millat's own reports on disk (../c_millat/data/txt). For each report the sales figure was already read
twice by the older study; here the cost of sales C and gross profit G in the same statement must satisfy sales - C = G (within 5).
Writes data/readings.csv; data/by_eye.csv (file, col, cost, gross, page) supplies readings the script cannot make. Prints no amount."""
import csv, pathlib, re, sys
H = pathlib.Path(__file__).resolve().parent; T = H / "../c_millat/data/txt"
num = lambda x: int(re.sub(r"\D", "", x))
R = list(csv.DictReader(open(H / "../c_millat/extraction/reports_A.csv", encoding="utf8")))
eye = {}
if (H / "data/by_eye.csv").exists():
    for r in csv.DictReader(open(H / "data/by_eye.csv", encoding="utf8")): eye[r["file"], r["col"]] = (float(r["cost"]), float(r["gross"]))
def find(L, S):
    """first statement (in page order) that holds S and a pair cost, gross below it"""
    for i, l in enumerate(L):
        if not re.search(r"(?i)cost of (sales|goods)", l): continue
        W = L[max(0, i - 8):i + 9]
        N = [num(x) for w in W for x in re.findall(r"\d{1,3}(?:,\s?\d{3})+", w)]
        if not any(abs(n - S) <= 1 for n in N): continue
        gp = [n for w in L[max(0, i - 2):i + 9] for n in map(num, re.findall(r"\d{1,3}(?:,\s?\d{3})+", w))]
        hits = {(c, g) for c in N for g in gp if abs(S - c - g) <= 5 and c > g > 0 and abs(c - S) > 1}
        if hits: return i, hits
    return None, set()
out = []
for r in R:
    p = T / (r["file"][:-4] + ".txt"); L = p.read_text("utf8", "replace").splitlines() if p.exists() else []
    for col, key in (("cum", "net_sales_cum_pkr_000"), ("quarter", "net_sales_quarter_pkr_000"), ("prior", "prior_cum_pkr_000")):
        if not r[key].strip(): continue
        S = float(r[key]); i, h = find(L, S); how = "script"
        if (r["file"], col) in eye: h = {eye[r["file"], col]}; how = "by eye"
        ok = len(h) == 1 and abs(S - sum(next(iter(h)))) <= 5
        out.append(dict(file=r["file"], period=r["period"], fy=r["fy"], published=r["published"], col=col, sales=S, cost=next(iter(h))[0] if ok else "", gross=next(iter(h))[1] if ok else "", line=i, how=how if ok else f"{len(h)} readings"))
w = csv.DictWriter(open(H / "data/readings.csv", "w", newline="", encoding="utf8"), out[0].keys()); w.writeheader(); w.writerows(out)
print(len(out), "columns,", sum(o["gross"] != "" for o in out), "read")
for o in out:
    if o["gross"] == "": print("  not read:", o["file"], o["period"], o["fy"], o["col"], o["how"], "line", o["line"])
