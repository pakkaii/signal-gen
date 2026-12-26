"""Company reports (for the reported days and the rigs-running line). One process per company site, 10 s apart."""
import re
import sys
from net import fetch, DATA
co = sys.argv[1]
page = {"wes": "wes_inv.html", "esi": "reports/esi_reports.html", "tot": "reports/tot_reports.html"}[co]
t = (DATA / page).read_text(encoding="utf-8")
links = list(dict.fromkeys(re.findall(r'href="([^"]+\.pdf)"', t)))
want = []
Y = (2017, 2018, 2019, 2023, 2024, 2025, 2026)
if co == "wes":
    mon = {"march": 1, "june": 2, "september": 3, "december": 4}
    for u in links:
        n = u.rsplit("/", 1)[1].lower()
        if "mda" not in n:
            continue
        y = re.search(r"20(1[6-9]|2[3-6])", n)
        k = re.search(r"q([1-4])|(march|june|september|december)", n)
        if y and k and int(y[0]) in Y:
            want.append((f"{y[0]}Q{k[1] or mon[k[2]]}", u))
elif co == "esi":
    ks = {"FIRST": 1, "SECOND": 2, "THIRD": 3, "ANNUAL": 4}
    for u in links:
        m = re.search(r"/(20\d\d)-EESI-(FIRST|SECOND|THIRD|ANNUAL)", u)
        if m and int(m[1]) in Y:
            want.append((f"{m[1]}Q{ks[m[2]]}", u))
else:
    fixed = """2017Q3 2017/11/Q32017 2017Q4 2018/03/Q42017 2017Q2 2016/04/Q22017 2018Q1 2018/05/TotalQ12018 2018Q2 2018/08/TotalQ22018
    2019Q1 2019/05/TotalQ12019 2019Q2 2019/09/TotalQ22019 2019Q3 2019/11/TotalQ32019 2023Q1 2023/05/TotalQ1-2023 2023Q2 2023/08/Total-Q2-2023
    2023Q3 2023/11/Total-Q3-2023 2023Q4 2024/03/Total2023AR 2024Q1 2024/05/Total-2024-Q1 2024Q2 2024/08/Total2024Q2 2024Q3 2024/11/Total2024Q3
    2025Q1 2025/05/Total2025Q1may8 2025Q2 2025/08/TotalQ22025 2025Q3 2025/11/TotalQ32025 2025Q4 2026/03/Total2025AR 2026Q1 2026/05/TotalQ12026
    2026Q2 2026/08/TotalQ22026""".split()
    for q, p in zip(fixed[::2], fixed[1::2]):
        u = [x for x in links if x.endswith("uploads/" + p + ".pdf")]
        assert u, p
        want.append((q, u[0]))
have = {"wes": {"2018Q3": "wes_q318_mda"}, "esi": {"2018Q3": "esi_q318", "2018Q4": "esi_ar18", "2025Q4": "esi_ar25", "2026Q3": "esi_q326"}, "tot": {}}[co]
print(sorted(want), flush=True)
for q, u in sorted(want):
    if q in have:
        continue
    s, h, b = fetch(u, DATA / "reports" / f"{co}_{q}.pdf")
    print(q, s, len(b), u, flush=True)
    if s != 200:
        sys.exit("stopped")
