"""reported.csv: profit for the owners as first printed and the year-ago figure printed beside it. The groups' own public results.
Every typed number is looked up again in the document by two different readers."""
import csv, glob, logging, pathlib, re; logging.disable(logging.CRITICAL)
import pdfplumber, pypdfium2
H = pathlib.Path(__file__).resolve().parent
T = {  # thousand, current and year-ago, by results announcement (date -> pair). China Taiping: Hong Kong dollars, others yuan
"tai": {"20150326": (4041682, 1652934), "20150825": (5857694, 1938929), "20160323": (6341236, 4041682), "20160825": (3099308, 5857694), "20170323": (4774248, 6341236), "20170824": (2370383, 3099308), "20180323": (6136187, 4831649), "20180823": (5209106, 2364508), "20190329": (6883569, 6136187), "20190828": (6744218, 5209106), "20200327": (9008522, 6883569), "20200825": (2876503, 6744218), "20210322": (6548980, 9008522), "20210824": (5112655, 2876503), "20220323": (7513701, 6548980), "20220829": (2708660, 5112660), "20230328": (2796610, 7513700), "20230824": (5220365, 4332441), "20240325": (6189764, 4296898), "20240827": (6026680, 5220365), "20250324": (8431613, 6189764), "20250828": (6764406, 6026680), "20260325": (27059280, 8431610), "20260825": (12872659, 6764406)},
"re": {"20160330": (7579000, 5404000), "20160830": (2698597, 6577796), "20170330": (5146052, 7578810), "20170828": (2953830, 2698597), "20180328": (5256296, 5146052), "20180829": (2330540, 2953830), "20190328": (3729891, 5256296), "20190828": (3319727, 2330540), "20200330": (6049345, 3729891), "20200828": (2467421, 3319727), "20210329": (5710531, 6049345), "20210830": (4010807, 2467421), "20220328": (6362777, 5710531), "20220829": (1680938, 4010807), "20230328": (1871319, 5954062), "20230829": (2011676, 466246), "20240328": (5652446, -324645), "20240830": (5726787, 2011676), "20250328": (10556993, 5652446), "20250829": (6243749, 5726787), "20260330": (9771143, 10556993), "20260828": (7186997, 6243749)},
"za": {"20180320": (-997250, 9372), "20180827": (-655832, -286777), "20190325": (-1743895, -997250), "20190826": (94538, -655832), "20200323": (-454101, -1743895), "20200826": (490493, 94538), "20210323": (553786, -454101), "20210826": (755347, 490493), "20220323": (1164590, 553786), "20220825": (-621943, 755347), "20230321": (-1356095, 1164590), "20230828": (221471, -636044), "20240326": (4077855, -1112414), "20240827": (55467, 221471), "20250319": (603456, 4077855), "20250820": (667568, 55467), "20260319": (1101605, 603456), "20260825": (1549964, 667568)}}
def forms(v):
    a = abs(v); m = f"{a / 1000:,.2f}"; return {f"{a:,}", m, f"{a / 1000:,.0f}" if a % 1000 == 0 else m}
out, bad = [], []
for c, d in T.items():
    for day, (v, w) in d.items():
        f = glob.glob(str(H / "data" / "results" / f"{c}_{day}_*.pdf"))[0]
        with pdfplumber.open(f) as p:
            one = ""
            for q in p.pages: one += (q.extract_text() or "") + "\n"; q.close()
        two = "\n".join(q.get_textpage().get_text_range() for q in pypdfium2.PdfDocument(f))
        for x in (v, w):
            for k, t in (("first", one), ("second", two)):
                L = [l for l in t.replace(" ,", ",").splitlines() if re.search(r"owners|shareholders|holders", l, re.I) and any(s in re.sub(r"(?<=\d) (?=,)|(?<=\D\d) (?=\d)", "", l) for s in forms(x))]
                if not L: bad.append((c, day, k))
        y, half = int(day[:4]), day[4:6] in ("08", "09")
        out.append([c, "H" if half else "Y", y if half else y - 1, v / 1000, w / 1000, f"{day[:4]}-{day[4:6]}-{day[6:]}", "HKD" if c == "tai" else "CNY", pathlib.Path(f).stem.split("_")[2]])
with open(H / "reported.csv", "w", newline="", encoding="utf8") as f:
    w = csv.writer(f, lineterminator="\n"); w.writerow(["company", "kind", "year", "owners_profit", "year_ago_beside_it", "printed", "currency", "hkex_document"]); w.writerows(sorted(out))
print(len(out), "results; not found again in the document:", bad)
