"""Reads the coking coal line from every saved price page. data/pictures.csv holds what was read by eye from the State Council pictures
(month, ten_days, grade, price, change). Joins the two grades and writes data/prices.csv and data/price_pages_read.csv."""
import csv, glob, html, re, pathlib
H = pathlib.Path(__file__).resolve().parent
NUM = r"[-−–]?\s?\d[\d,]*\.?\d*"


def prev(m, d):
    if d > 1:
        return m, d - 1
    y, k = int(m[:4]), int(m[4:])
    return (f"{y}{k - 1:02d}" if k > 1 else f"{y - 1}12"), 3


page, bad = {}, []
for f in sorted(glob.glob(str(H / "data/prices/p_*.html"))):
    m, d = re.search(r"p_(\d+)_(\d)", f).groups()
    t = open(f, encoding="utf-8", errors="replace").read()
    t = re.sub(r"<(script|style)\b.*?</\1>", "", t, flags=re.S)
    t = html.unescape(re.sub(r"<[^>]+>", " ", t)).replace("\u3000", " ").replace("\xa0", " ")
    t = re.sub(r"\s+", " ", t)
    head = None
    k = re.search(r"焦煤\s*[（(]\s*(.{2,12}?)\s*[）)]\s*(?:注\s*\d\s*)?吨\s*(%s)\s+(%s)\s+(%s)" % (NUM, NUM, NUM), t) or \
        re.search(r"(?i)coking coal\s*[（(]\s*(.{4,40}?)\s*[）)]\s*(?:ton|tonne)s?\s*(%s)\s+(%s)\s+(%s)" % (NUM, NUM, NUM), t)
    if not k:
        bad.append((m, d)); continue
    g = "one-third" if "1/3" in k[1] or "1／3" in k[1] else "main" if re.search(r"主|(?i:main|prime|primary)", k[1]) else k[1]
    n = lambda s: float(re.sub(r"[−–]", "-", s).replace(",", "").replace(" ", ""))
    p, c, pc = n(k[2]), n(k[3]), n(k[4])
    # the period named in the page itself must be the one in the file name
    z = re.search(r"(20\d\d)年(\d+)月([上中下])旬，?与|(20\d\d)年(\d+)月([上中下])旬", t)
    if z:
        a = [x for x in z.groups() if x]
        if (a[0] + a[1].zfill(2), "上中下".index(a[2]) + 1) != (m, int(d)):
            bad.append((m, d, "page says", *a))
    if abs(c / (p - c) * 100 - pc) > .16:
        bad.append((m, d, "price, change and percent disagree", p, c, pc))
    page[(m, int(d))] = (g, p, c, "bureau")
pic = H / "data/pictures.csv"
if pic.exists():
    for r in csv.DictReader(open(pic, encoding="utf-8")):
        q = (r["month"], int(r["ten_days"]))
        p, c = float(r["price"]), float(r["change"])
        if q in page:
            if page[q][1:3] != (p, c):
                bad.append((*q, "picture differs from bureau page", p, c, page[q]))
            continue
        page[q] = (r["grade"], p, c, "reprint picture")
val = {}
for q, (g, p, c, s) in page.items():
    val[q] = (g, p, s, "printed")
for q, (g, p, c, s) in sorted(page.items()):
    b = prev(*q)
    if b not in val:
        val[b] = (g, round(p - c, 1), s, "worked out from the change printed next")
    elif val[b][0] == g and abs(val[b][1] - (p - c)) > .11 and val[b][3] == "printed":
        bad.append((*q, "previous price differs", p - c, val[b][1]))
# join the grades
order = sorted(page)
first = next((q for q in order if page[q][0] == "main"), None)
join = 1.0
if first:
    g, p, c, s = page[first]
    b = prev(*first)
    if b in page and page[b][0] == "one-third":
        join = (p - c) / page[b][1]
        note = "joined"
    else:
        note = "NO overlap"
    print("first page with the new grade:", first, note, "factor", round(join, 4))
with open(H / "data/prices.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow("month ten_days grade price join_factor source how".split())
    for q in sorted(val):
        g, p, s, how = val[q]
        w.writerow([*q, g, p, join if g == "one-third" else 1.0, s, how])
print(len(page), "pages read,", len(val), "ten-day prices")
gr = {}
for q in order:
    gr.setdefault(page[q][0], []).append(q)
print({g: (v[0], v[-1], len(v)) for g, v in gr.items()})
print("to check:", *bad, sep="\n  ")
