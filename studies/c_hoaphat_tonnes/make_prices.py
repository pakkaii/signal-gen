"""Free public prices by quarter -> data/prices_q.csv, from files other studies saved (no request here).
Steel: National Bureau of Statistics of China, ten-day market prices (each page also gives the ten days before), tax out, US dollars (ECB).
Iron ore: World Bank. 'early' leaves out what is printed after the quarter's end. Nothing after September 2026 is used."""
import csv, glob, html, io, pathlib, re, sys, zipfile
import openpyxl
sys.stdout.reconfigure(encoding="utf-8")
H = pathlib.Path(__file__).resolve().parent; S = H.parent
n = lambda s: float(re.sub(r"[−–—]", "-", s).replace(",", "").replace(" ", ""))
NUM = r"[-−–—]?\s?\d[\d,]*\.?\d*"
prev = lambda m, d: (m, d - 1) if d > 1 else ((f"{m[:4]}{int(m[4:]) - 1:02d}" if m[4:] != "01" else f"{int(m[:4]) - 1}12"), 3)
vat = lambda m: 1.17 if m < "201805" else 1.16 if m < "201904" else 1.13
fx = {}
with zipfile.ZipFile(S / "c_mongolian_mining/data/eurofxref-hist.zip") as z:
    for r in csv.DictReader(io.TextIOWrapper(z.open(z.namelist()[0]))):
        try: fx.setdefault(r["Date"][:4] + r["Date"][5:7], []).append(float(r["CNY"]) / float(r["USD"]))
        except ValueError: pass
fx = {k: sum(v) / len(v) for k, v in fx.items() if v}
P = {"rebar": {}, "coil": {}}; bad = []
PAT = {"rebar": r"(?:螺纹钢\s*(?:[（(][^）)]{2,40}[）)])?\s*吨|Rebar\s*(?:[（(][^）)]{2,40}[）)])?\s*(?:ton|tonne)s?)",
       "coil": r"(?:热轧普通(?:薄板|板卷)\s*(?:[（(][^）)]{2,40}[）)])?\s*吨|Ordinary Hot-Rolled[^\d(（]{2,20}(?:[（(][^）)]{2,40}[）)])?\s*(?:ton|tonne)s?)"}
for f in sorted(glob.glob(str(S / "c_mongolian_mining/data/prices/p_*.html"))):
    m, d = re.search(r"p_(\d+)_(\d)", f).groups(); d = int(d)
    if m > "202609": continue
    t = re.sub(r"(?s)<(script|style)\b.*?</\1>", "", open(f, encoding="utf-8", errors="replace").read())
    t = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", t)).replace("\u3000", " ").replace("\xa0", " "))
    for k, pat in PAT.items():
        g = re.search(pat + r"\s*(%s)\s+(%s)\s+(%s)" % (NUM, NUM, NUM), t)
        if not g: bad.append((m, d, k)); continue
        p, c, pc = map(n, g.groups())
        if abs(c / (p - c) * 100 - pc) > .16: bad.append((m, d, k, "sum")); continue
        P[k][m, d] = p; P[k].setdefault(prev(m, d), p - c)
for r in csv.DictReader(open(H / "data/pictures_rebar.csv")):      # read by eye from pictures on disk
    m, d, p, c = r["month"], int(r["part"]), float(r["price"]), float(r["change"])
    P["rebar"][m, d] = p; P["rebar"].setdefault(prev(m, d), p - c)
print("pages not read:", bad); print("readings:", {k: len(v) for k, v in P.items()})
usd = {k: {x: v / vat(x[0]) / fx[x[0]] for x, v in s.items()} for k, s in P.items()}
ws = openpyxl.load_workbook(S / "c_cathay_associates/data/CMO-Historical-Data-Monthly.xlsx", read_only=True)["Monthly Prices"]
R = list(ws.iter_rows(values_only=True)); col = next(i for r in R[:7] for i, x in enumerate(r) if x and "Iron ore" in str(x))
iron = {r[0].replace("M", ""): float(r[col]) for r in R if r[0] and re.fullmatch(r"\d{4}M\d\d", str(r[0])) and isinstance(r[col], (int, float))}
mean = lambda x: sum(x) / len(x) if x else None
with open(H / "data/prices_q.csv", "w", newline="") as fo:
    w = csv.writer(fo); w.writerow(["q", "steel", "steel_early", "iron", "iron_early"]); cov = {}
    for y in range(2015, 2027):
        for k in range(1, 5):
            if (y, k) > (2026, 3): break
            ms = [f"{y}{i:02d}" for i in range(3 * k - 2, 3 * k + 1)]
            ks = ("rebar",) if y < 2020 else ("rebar", "coil")
            full = [mean([v for (m, d), v in usd[s].items() if m in ms]) for s in ks]
            early = [mean([v for (m, d), v in usd[s].items() if m in ms and (m, d) != (ms[2], 3)]) for s in ks]
            cov[f"{y}Q{k}"] = sum(m in ms for m, d in usd["rebar"])
            g = lambda x: "" if None in x else round(mean(x), 2)
            w.writerow([f"{y}Q{k}", g(full), g(early), round(mean([iron[m] for m in ms]), 2), round(mean([iron[m] for m in ms[:2]]), 2)])
print("rebar readings per quarter:", cov)
