"""make_inputs.py: writes traffic.csv (read by script from the saved notices, typed for the quarters before notices began)
and revenue.csv (typed from the releases, then each value is looked for again in the document's Shuttle line)."""
import csv, json, re, subprocess, sys
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
D = json.load(open("data/checked.json")); MON = "january february march april may june july august september october november december".split()
def url(f): d = f.split("_")[1]; return f"https://echanges.dila.gouv.fr/OPENDATA/AMF/BWR/{d[:4]}/{d[4:6]}/{f}"
def lines(f):
    t = subprocess.run(["pdftotext", "-table", "data/pdf/" + f, "-"], capture_output=True).stdout.decode("utf-8", "replace")
    return [re.sub(r"\s{2,}", "  ", x.strip()) for x in t.splitlines() if x.strip()]
def nums(l): return [int(x.replace(",", "")) for x in re.findall(r"(?<![\d,.])\d{1,3}(?:,\d{3})+(?!\d)", l)]
def printed(L):
    m = re.search(r"\b(\d{1,2})(?:st|nd|rd|th)? (" + "|".join(MON) + r") (20\d\d)", " ".join(L[:14]), re.I)
    return f"{m[3]}-{MON.index(m[2].lower()) + 1:02d}-{int(m[1]):02d}"

# January-to-date counts printed in revenue releases, for quarters without a notice (cars + coaches where they are apart)
H15, H16 = "FCBWR086789_20150722.pdf", "FCBWR094389_20160720.pdf"
T = [  # period, printed, trucks, cars, trucks last year, cars last year, document
 ("2015Q1", "2015-04-22", 373635, 464305 + 11962, 347021, 448481 + 11963, url("FCBWR084769_20150422.pdf")),
 ("2015Q2", "2015-07-22", 752290, 1159863 + 31769, 698531, 1120487 + 33188, url(H15)),
 ("2015Q3", "2015-10-22", 1102139, 2024022 + 44603, 1052000, 1120487 + 869945 + 47294,   # last year's cars: half-year + third quarter
  url("FCBWR088670_20151022.pdf")),
 ("2015Q4", "2016-01-21", 1483741, 2556585 + 58387, 1440214, 2572263 + 63059, url("FCBWR090489_20160121.pdf")),
 ("2016Q1", "2016-04-21", 410729, 501871 + 10976, 373635, 464305 + 11962, url("FCBWR092338_20160421.pdf")),
 ("2016Q2", "2016-07-20", 829606, 1162740 + 28036, 752290, 1159863 + 31769, url(H16)),
 ("2018Q2", "2018-07-25", 845132, 1163054 + 27274, 823147, 1138087 + 27714, "https://web.quartr.com/m/sources/s80731697728"),
 ("2018Q3", "2018-10-23", 1259716, 2070351 + 38105, 1225943, 2033457 + 38958, "https://web.quartr.com/m/sources/s73862789141"),
 ("2020Q2", "2020-07-23", 665348, 545215 + 9362, 809621, 1139149 + 26954, url("FCBWR135399_20210722.pdf")),   # 2020 to 2023 is for information only;
 ("2020Q3", "2020-10-19", 1031539, 1171148 + 12166, 1188750, 2033519 + 37831, url("FCBWR137305_20211021.pdf")),   # counts as repeated a year later
 ("2021Q3", "2021-10-21", 985547, 627036 + 4979, 1031539, 1171148 + 12166, url("FCBWR137305_20211021.pdf")),
 ("2020Q1", "2020-04-23", 387248, 412634 + 7538, 440012, 478494 + 10770, "https://web.quartr.com/m/sources/s55748574186"),
]
if __name__ == "__main__":
    rows = []
    for f, k in D.items():
        if k != "notice en": continue
        L = lines(f); a = [(l, nums(l)) for l in L if len(nums(l)) == 4]
        tr = next(v for l, v in a if re.match(r"\W*truck", l, re.I)); ca = [v for l, v in a if not re.match(r"\W*truck", l, re.I)]
        pr = printed(L); y, m = int(pr[:4]), int(pr[5:7]); per = f"{y - 1}Q4" if m == 1 else f"{y}Q{(m - 1) // 3}"
        rows.append([per, "notice", pr, tr[2], sum(v[2] for v in ca), tr[3], sum(v[3] for v in ca), url(f)])
        assert pr.replace("-", "") == f.split("_")[1][:8], (f, pr)
    # the store holds this notice in French only
    rows.append(["2022Q3", "notice", "2022-10-11", 1102374, 1661019, 985547, 632015, url("FCBWR145178_20221011.pdf")])
    have = {r[0] for r in rows}
    for p, d, t, c, t0, c0, u in T:
        if p not in have: rows.append([p, "revenue release", d, t, c, t0, c0, u])
    rows.sort()
    with open("traffic.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh); w.writerow(["period", "kind", "printed", "trucks_ytd", "cars_ytd", "trucks_ytd_last_year", "cars_ytd_last_year", "document"]); w.writerows(rows)
    for r in rows: print(*r[:7])

# ---- Shuttle revenue, EUR million, first printed. basis: printed = the quarter itself is printed in the release of the day;
# quoted = the release of the day is not in the store, figure is the 'published' column one year later;
# difference = full year (results document, whole millions) less nine months
R = [
 ("2014Q1", 106.5, "2014-04-22", "quoted, day assumed", "FCBWR084769_20150422.pdf"), ("2014Q2", 130.4, "2014-07-22", "quoted, day assumed", H15),
 ("2014Q3", 160.3, "2014-10-22", "printed", "FCBWR081335_20141022.pdf"), ("2014Q4", 129.5, "2015-01-22", "printed", "FCBWR082813_20150122.pdf"),
 ("2015Q1", 124.6, "2015-04-22", "printed", "FCBWR084769_20150422.pdf"), ("2015Q2", 150.9, "2015-07-22", "printed", H15),
 ("2015Q3", 172.0, "2015-10-22", "printed", "FCBWR088670_20151022.pdf"), ("2015Q4", 132.4, "2016-01-21", "printed", "FCBWR090489_20160121.pdf"),
 ("2016Q1", 135.5, "2016-04-21", "printed", "FCBWR092338_20160421.pdf"), ("2016Q2", 153.2, "2016-07-20", "printed", H16),
 ("2016Q3", 178.6, "2016-10-19", "printed", "FCBWR096288_20161019.pdf"),
 ("2016Q4", 135.7, "2017-01-24", "difference", "https://web.quartr.com/m/sources/s76710779006"),       # 603 - 467.3
 ("2017Q1", 130.8, "2017-04-20", "printed", "FCBWR100196_20170420.pdf"), ("2017Q2", 153.9, "2017-07-25", "quoted", "https://web.quartr.com/m/sources/s67106684744"),
 ("2017Q3", 179.3, "2017-10-19", "printed", "FCBWR104803_20171019.pdf"),
 ("2017Q4", 140.0, "2018-01-25", "difference", "https://web.quartr.com/m/sources/s50569498879"),       # 604 - 464.0
 ("2018Q1", 138.3, "2018-04-18", "printed", "FCBWR108879_20180418.pdf"), ("2018Q2", 157.5, "2018-07-25", "printed", "https://web.quartr.com/m/sources/s67106684744"),
 ("2018Q3", 190.7, "2018-10-23", "printed", "https://web.quartr.com/m/sources/s45495678709"), ("2018Q4", 149.9, "2019-01-22", "quoted", "FCBWR123129_20200123.pdf"),
 ("2019Q1", 146.9, "2019-04-18", "printed", "FCBWR117168_20190418.pdf"), ("2019Q2", 149.9, "2019-07-23", "printed", "FCBWR119456_20190723.pdf"),
 ("2019Q3", 185.8, "2019-10-23", "printed", "FCBWR121410_20191023.pdf"), ("2019Q4", 147.3, "2020-01-23", "printed", "FCBWR123129_20200123.pdf"),
 ("2020Q1", 133.6, "2020-04-23", "printed", "https://web.quartr.com/m/sources/s55748574186"),
 ("2020Q2", 78.5, "2020-07-23", "quoted", "FCBWR135399_20210722.pdf"), ("2020Q3", 181.2, "2020-10-19", "difference", "FCBWR131218_20210121.pdf"),   # 521.4 less the other three
 ("2020Q4", 128.1, "2021-01-21", "printed", "FCBWR131218_20210121.pdf"),
 ("2021Q1", 87.8, "2021-04-22", "printed", "FCBWR133279_20210422.pdf"), ("2021Q2", 101.0, "2021-07-22", "printed", "FCBWR135399_20210722.pdf"),
 ("2021Q3", 148.7, "2021-10-21", "printed", "FCBWR137305_20211021.pdf"), ("2021Q4", 138.9, "2022-01-20", "printed", "FCBWR139187_20220120.pdf"),
 ("2022Q1", 137.6, "2022-04-21", "quoted", "FCBWR149064_20230420.pdf"), ("2022Q2", 197.4, "2022-07-21", "printed", "FCBWR143547_20220721.pdf"),
 ("2022Q3", 235.1, "2022-10-20", "printed", "FCBWR145381_20221020.pdf"), ("2022Q4", 162, "2023-01-26", "quoted", "FCBWR154762_20240125.pdf"),
 ("2023Q1", 154.2, "2023-04-20", "printed", "FCBWR149064_20230420.pdf"), ("2023Q2", 184.7, "2023-07-20", "printed", "FCBWR151241_20230720.pdf"),
 ("2023Q3", 231.5, "2023-10-19", "printed", "FCBWR152988_20231019.pdf"), ("2023Q4", 156, "2024-01-25", "printed", "FCBWR154762_20240125.pdf"),
 ("2024Q1", 148, "2024-04-25", "printed", "FCBWR156508_20240425.pdf"), ("2024Q2", 180, "2024-07-25", "printed", "FCBWR158322_20240725.pdf"),
 ("2024Q3", 237, "2024-10-17", "printed", "FCBWR159607_20241017.pdf"), ("2024Q4", 162, "2025-01-28", "printed", "FCBWR161239_20250128.pdf"),
 ("2025Q1", 150, "2025-04-24", "printed", "FCBWR162569_20250424.pdf"), ("2025Q2", 191, "2025-07-24", "printed", "FCBWR164003_20250724.pdf"),
 ("2025Q3", 242, "2025-10-21", "printed", "FCBWR165113_20251021.pdf"), ("2025Q4", 155, "2026-01-22", "printed", "FCBWR166265_20260122.pdf"),
 ("2026Q1", 152, "2026-04-23", "printed", "FCBWR167467_20260423.pdf"), ("2026Q2", 191, "2026-07-23", "printed", "FCBWR168793_20260723.pdf"),
 ("2026Q3", 254, "2026-10-22", "printed", "FCBWR169901_20261022.pdf"),
]
if __name__ == "__main__":
    print(); bad = 0
    with open("revenue.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh); w.writerow(["period", "quarter_eur_m", "release_date", "basis", "document"])
        for p, v, d, b, f in R:
            w.writerow([p, v, d, b, url(f) if f.startswith("FC") else f])
            if f.startswith("FC") and b != "difference":
                S = [l for l in lines(f) if re.match(r"\W*(eurotunnel )?shuttles?( ser\w+)?\s", l, re.I)]
                pos = [re.findall(r"(?<![\d.,])\d{2,3}(?:[.,]\d)?(?![\d%])", l) for l in S]
                first = any(x and float(x[0].replace(",", ".")) == v for x in pos); last = any(x and float(x[-1].replace(",", ".")) == v for x in pos)
                ok = (first if b == "printed" else last) and (b != "printed" or printed(lines(f)) == d)
                bad += not ok; print(p, v, b, "found" if ok else f"CHECK {S[:4]} {printed(lines(f))}")
            else: print(p, v, b, "read by hand")
    print("to check:", bad)
