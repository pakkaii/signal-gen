"""Lists every price page found, without opening a price. Writes price_pages.csv (month, decade, address, kind)."""
import csv, glob, re, pathlib
H = pathlib.Path(__file__).resolve().parent
out = {}
B = "https://www.stats.gov.cn/"
for f in sorted(glob.glob(str(H / "data/lists/cn_*.html"))):
    t = open(f, encoding="utf-8", errors="replace").read()
    for h, x in re.findall(r'href="\./(20[^"]+)"[^>]*>\s*([^<]*)', t):
        m = re.search(r"(20\d\d)年(\d+)月([上中下])旬流通领域重要生产资料", x)
        if m:
            out[(m[1] + m[2].zfill(2), "上中下".index(m[3]) + 1)] = (B + "sj/zxfb/" + h, "bureau list")
S = """201601 3 english/PressRelease/201602/t20160204_1315730.html
201608 3 english/PressRelease/201609/t20160905_1396798.html
201610 1 english/PressRelease/201610/t20161014_1409561.html
201611 2 english/PressRelease/201611/t20161125_1433856.html
201612 2 english/PressRelease//201612/t20161226_1445804.html
201702 3 english/PressRelease/201703/t20170306_1469893.html
201704 3 english/PressRelease/201705/t20170505_1491338.html
201709 3 english/PressRelease/201710/t20171010_1540847.html
201712 1 english/PressRelease/201712/t20171214_1562768.html
201712 3 sj/zxfb/202302/t20230203_1899804.html
201801 1 english/PressRelease/201801/t20180115_1573524.html
201803 3 english/PressRelease/201804/t20180404_1592079.html
201807 3 sj/zxfb/202302/t20230203_1900017.html
201808 2 english/PressRelease/201808/t20180824_1618815.html
201809 2 english/PressRelease/201809/t20180925_1624571.html
201810 1 sj/zxfb/202302/t20230203_1900099.html
201810 3 sj/zxfb/202302/t20230203_1900131.html
201811 1 sj/zxfb/202302/t20230203_1900140.html
201811 3 sj/zxfb/202302/t20230203_1900161.html
201812 1 sj/zxfb/202302/t20230203_1900166.html
201812 3 sj/zxfb/202302/t20230203_1900192.html
201901 3 sj/zxfb/202302/t20230203_1900233.html
201902 2 english/PressRelease/201902/t20190226_1650744.html
201903 1 sj/zxfb/202302/t20230203_1900249.html
201903 3 sj/zxfb/202302/t20230203_1900269.html
201904 1 sj/zxfb/202302/t20230203_1900273.html
201905 2 sj/zxfb/202302/t20230203_1900328.html
201906 1 sj/zxfb/202302/t20230203_1900337.html
201907 3 sj/zxfb/202302/t20230203_1900406.html
201908 3 sj/zxfb/202302/t20230203_1900442.html
201909 3 english/PressRelease/201910/t20191010_1701563.html
201910 1 xxgk/sjfb/zxfb2020/201910/t20191014_1768118.html
201910 2 sj/zxfb/202302/t20230203_1900494.html
201911 1 english/PressRelease/201911/t20191115_1709624.html
201912 3 sj/zxfb/202302/t20230203_1900583.html
202001 1 sj/zxfb/202302/t20230203_1900591.html
202005 3 english/PressRelease/202006/t20200605_1754411.html
202008 3 sj/zxfb/202302/t20230203_1900840.html
202009 2 english/PressRelease/202009/t20200925_1791487.html
202012 1 english/PressRelease/202012/t20201214_1809078.html
202012 2 english/PressRelease/202012/t20201225_1811758.html
202012 3 sj/zxfb/202302/t20230203_1900956.html
202106 3 english/PressRelease/202107/t20210706_1818971.html
202107 1 english/PressRelease/202107/t20210715_1819426.html
202111 2 english/PressRelease/202111/t20211125_1824809.html
202112 3 sj/zxfb/202302/t20230203_1901327.html"""
for l in S.split("\n"):
    m, d, u = l.split()
    out.setdefault((m, int(d)), (B + u, "bureau page, found by search"))
for f in sorted(glob.glob(str(H / "data/prices/app_*.html"))):
    t = open(f, encoding="utf-8", errors="replace").read()
    k = re.search(r'class="articletit">[^<]*?(20\d\d)年(\d+)月(\d+)', t)
    if k:
        key = (k[1] + k[2].zfill(2), {1: 1, 11: 2, 21: 3}[int(k[3])])
        d, n = re.search(r"app_(\d+)_(\d+)", f).groups()
        out.setdefault(key, (f"http://app.www.gov.cn/govdata/gov/{d[:6]}/{d[6:]}/{n}/article.html", "State Council app reprint, table as picture"))
with open(H / "price_pages.csv", "w", newline="", encoding="utf-8") as g:
    w = csv.writer(g)
    w.writerow(["month", "ten_days", "address", "kind"])
    for (m, d), (u, k) in sorted(out.items()):
        w.writerow([m, d, u, k])
cover = set()
for (m, d) in out:            # each page also prints the price ten days before, through the change
    cover.add((m, d))
    y, mo = int(m[:4]), int(m[4:])
    cover.add((m, d - 1) if d > 1 else (f"{y if mo > 1 else y - 1}{mo - 1 if mo > 1 else 12:02d}", 3))
need = [f"{y}{m:02d}" for y in (2016, 2017, 2018, 2019, 2023, 2024, 2025, 2026) for m in range(1, 13) if not (y == 2023 and m < 7)]
need = [m for m in need if m <= "202606"]
direct = {m for m, d in out}
print(len(out), "pages; months needed (2016 to 2019, July 2023 to June 2026):", len(need))
print("no page of their own:", [m for m in need if m not in direct]); print("no price at all:", [m for m in need if m not in {x[0] for x in cover}])
import collections
c = collections.Counter(m for m, d in cover)
print("ten-day prices per needed month:", collections.Counter(c[m] for m in need))
print("others:", {m: c[m] for m in [f"{y}{k:02d}" for y in (2020, 2021, 2022, 2023) for k in range(1, 13)]})
