"""Public prices by quarter -> data/prices_q.csv. Official ten-day prices of China's statistics bureau (coking coal; Shanxi 5,500 kcal power coal),
value added tax taken out; World Bank Australian coal; yuan per US dollar and per Australian dollar (ECB). Nothing after September 2026 is read.
Pages saved by studies/c_mongolian_mining are reused; two more pages for 2015 are in data/prices. data/pictures_power.csv: read by eye from pictures."""
import csv, glob, html, io, json, pathlib, re, zipfile
import openpyxl
H = pathlib.Path(__file__).resolve().parent
M = H.parent / "c_mongolian_mining/data"
NUM = r"[-−–]?\s?\d[\d,]*\.?\d*"
n = lambda s: float(re.sub(r"[−–]", "-", s).replace(",", "").replace(" ", ""))
LAST = "202609"


def prev(m, d):
    if d > 1:
        return m, d - 1
    y, k = int(m[:4]), int(m[4:])
    return (f"{y}{k - 1:02d}" if k > 1 else f"{y - 1}12"), 3


def vat(m):
    return 1.17 if m < "201805" else 1.16 if m < "201904" else 1.13


coke, power, bad = {}, {}, []
for f in sorted(glob.glob(str(M / "prices/p_*.html")) + glob.glob(str(H / "data/prices/p_*.html"))):
    m, d = re.search(r"p_(\d+)_(\d)", f).groups(); d = int(d)
    if m > LAST:
        continue
    t = open(f, encoding="utf-8", errors="replace").read()
    t = re.sub(r"<(script|style)\b.*?</\1>", "", t, flags=re.S)
    t = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", t)).replace("\u3000", " ").replace("\xa0", " "))
    a = re.search(r"焦煤\s*[（(]\s*(.{2,12}?)\s*[）)]\s*(?:注\s*\d\s*)?吨\s*(%s)\s+(%s)\s+(%s)" % (NUM, NUM, NUM), t) or \
        re.search(r"(?i)coking coal\s*[（(]\s*(.{4,40}?)\s*[）)]\s*(?:ton|tonne)s?\s*(%s)\s+(%s)\s+(%s)" % (NUM, NUM, NUM), t)
    b = re.search(r"山西优混\s*[（(]\s*(5500).{0,6}?[）)]\s*吨\s*(%s)\s+(%s)\s+(%s)" % (NUM, NUM, NUM), t) or \
        re.search(r"(?i)Shanxi Superior[^(（]{0,20}[（(]\s*(5,?500)[^)）]{0,20}[）)]\s*(?:ton|tonne)s?\s*(%s)\s+(%s)\s+(%s)" % (NUM, NUM, NUM), t)
    for k, D, nm in ((a, coke, "coke"), (b, power, "power")):
        if not k:
            bad.append((m, d, nm)); continue
        p, c, pc = n(k[2]), n(k[3]), n(k[4])
        if abs(c / (p - c) * 100 - pc) > .16:
            bad.append((m, d, nm, "percent", p, c, pc))
        g = ("one-third" if re.search(r"1\s?[/／]\s?3|(?i:one.third)", k[1]) else "main") if nm == "coke" else "5500"
        D[(m, d)] = (p, c, g)
for r in csv.DictReader(open(M / "pictures.csv", encoding="utf-8")):
    coke.setdefault((r["month"], int(r["ten_days"])), (float(r["price"]), float(r["change"]), r["grade"]))
for r in csv.DictReader(open(H / "data/pictures_power.csv", encoding="utf-8")):
    power.setdefault((r["month"], int(r["ten_days"])), (float(r["price"]), float(r["change"]), "5500"))
JOIN = float(next(csv.DictReader(open(M / "prices.csv", encoding="utf-8")))["join_factor"])


def months(D, grade_join):
    v = {}
    for q, (p, c, g) in D.items():
        v[q] = p * (JOIN if grade_join and g == "one-third" else 1)
    for q, (p, c, g) in D.items():
        v.setdefault(prev(*q), (p - c) * (JOIN if grade_join and g == "one-third" else 1))
    out = {}
    for (m, d), p in v.items():
        out.setdefault(m, []).append(p / vat(m))
    return {m: sum(x) / len(x) for m, x in out.items()}


cm, pm = months(coke, True), months(power, False)
wb = openpyxl.load_workbook(H.parent / "c_cathay_associates/data/CMO-Historical-Data-Monthly.xlsx", read_only=True, data_only=True)["Monthly Prices"]
R = list(wb.iter_rows(values_only=True))
i = next(k for k, r in enumerate(R) if r and any(isinstance(x, str) and "Coal, Australian" in x for x in r))
j = next(k for k, x in enumerate(R[i]) if isinstance(x, str) and "Coal, Australian" in x)
wm = {r[0].replace("M", ""): float(r[j]) for r in R[i + 1:] if r[0] and re.match(r"\d{4}M\d\d", str(r[0])) and isinstance(r[j], (int, float)) and r[0].replace("M", "") <= LAST}
z = zipfile.ZipFile(H.parent / "c_cathay_associates/data/eurofxref-hist.zip")
fx = {}
for r in csv.DictReader(io.TextIOWrapper(z.open(z.namelist()[0]), encoding="utf-8")):
    m = r["Date"][:7].replace("-", "")
    if "201312" < m <= LAST:
        try:
            fx.setdefault(m, []).append((float(r["CNY"]) / float(r["USD"]), float(r["CNY"]) / float(r["AUD"])))
        except ValueError:
            pass
with open(H / "data/prices_q.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow("quarter coke coke_months power power_months wb_usd usdcny audcny".split())
    for y in range(2014, 2027):
        for q in range(1, 5):
            if (y, q) > (2026, 3):
                break
            ms = [f"{y}{k:02d}" for k in range(3 * q - 2, 3 * q + 1)]
            av = lambda D: (lambda x: (round(sum(x) / len(x), 3) if x else "", len(x)))([D[m] for m in ms if m in D])
            d = [v for m in ms for v in fx[m]]
            w.writerow([f"{y}Q{q}", *av(cm), *av(pm), av(wm)[0], round(sum(x[0] for x in d) / len(d), 5), round(sum(x[1] for x in d) / len(d), 5)])
print(len(coke), len(power), "bad:", bad)
