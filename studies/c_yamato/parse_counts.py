"""Reads the saved monthly notices into data/counts.csv (local only) and checks every year-to-date figure they print."""
import csv, datetime as dt, glob, html, json, re, sys
from pathlib import Path
sys.stdout.reconfigure(encoding="utf-8")
def read(f):
    b = open(f, "rb").read()
    for e in ("utf-8", "cp932", "euc-jp"):
        try: t = b.decode(e); break
        except UnicodeDecodeError: pass
    t = re.sub(r"(?s)<!--.*?-->", " ", t)          # 2013 pages carry an old template in a comment
    t = re.sub(r"(?s)<(script|style).*?</\1>", " ", t)
    t = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", t)))
    return t.translate(str.maketrans("０１２３４５６７８９，", "0123456789,"))
dates = {}
site = open("data/site/monthly.html", encoding="utf-8").read()
nd = {i["link_url"]: i["date"] for y in json.load(open("data/site/news.json", encoding="utf-8-sig")) for i in y["items"]}
for block in re.split(r"(?=\d{4}年3月期（)", site)[1:]:
    fy = int(block[:4])
    for h, m in re.findall(r'href="([^"]+)"[^>]*>\s*(\d+)月度', block):
        dates[f"{fy if int(m) <= 3 else fy - 1}-{int(m):02d}"] = nd.get(h)
rows, cum, bad = {}, {}, []
for f in sorted(glob.glob("data/counts/*.html")):
    mth = Path(f).stem; t = read(f); y, m = map(int, mth.split("-"))
    if m <= 0: continue
    i = t.find("小口貨物取扱実績は"); i = i if i > 0 else t.find("取扱実績"); s = t[i:i + 1500]
    n = [float(re.sub("[, ]", "", x)) for x in re.findall(r"([\d,]{6,}(?: \d)?) ?個", s)]
    tot = "合計" in s
    if len(n) == 6 and tot: d, c = {"total": n[0], "family": n[1], "mailbox": n[2]}, {"total": n[3], "family": n[4], "mailbox": n[5]}
    elif len(n) == 4 and "内、ネコポス" in s: d, c = {"total": n[0], "family": n[0] - n[1], "mailbox": n[1]}, {"total": n[2], "family": n[2] - n[3], "mailbox": n[3]}
    elif len(n) == 4: d, c = {"family": n[0], "mailbox": n[2]}, {"family": n[1], "mailbox": n[3]}
    elif len(n) == 2: d, c = {"total": n[0]}, {"total": n[1]}
    else: bad.append((mth, n, s[:300])); continue
    md = re.search(r"(平成|20)(\d+)年 ?(\d+)月 ?(\d+)日", t)
    page = dt.date((int(md[2]) + 1988) if md[1] == "平成" else 2000 + int(md[2]), int(md[3]), int(md[4])).isoformat() if md else ""
    rows[mth] = (d, dates.get(mth) or page, page); cum[mth] = c
print("not read:", bad)
with open("data/counts.csv", "w", newline="", encoding="utf-8") as fh:
    w = csv.writer(fh); w.writerow(["month", "product", "count", "notice_date"])
    for mth, (d, a, p) in sorted(rows.items()):
        if a != p: print("date on page and in the news list differ:", mth, p, a)
        for g, v in d.items():
            w.writerow([mth, g, int(v), p or a])
off = 0
for mth, c in sorted(cum.items()):
    y, m = map(int, mth.split("-")); s0 = (y if m >= 4 else y - 1)
    ms = [f"{s0 + (k > 12)}-{(k - 1) % 12 + 1:02d}" for k in range(4, (m if m >= 4 else m + 12) + 1)]
    for g, v in c.items():
        if all(x in rows and g in rows[x][0] for x in ms):
            z = sum(rows[x][0][g] for x in ms)
            if abs(z / v - 1) > 1e-6: off += 1; print("year to date differs", mth, g, f"{(z / v - 1) * 100:+.3f}%")
print("months read:", len(rows), " year-to-date checks that differ:", off)
