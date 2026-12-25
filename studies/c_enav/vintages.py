"""Were a year's first-posted months changed in later issues? Compares each older follow-up file with the newest."""
import xlrd
from checks_follow import follow
new, dec = follow("data/mon_2026_11.xls"), follow("data/mon_2025_12.xls")
for n, y, ref in (("mon_2026_02", 2026, new), ("mon_2026_08", 2026, new), ("mon_2025_08", 2025, dec)):
    d = follow(f"data/{n}.xls"); b = xlrd.open_workbook(f"data/{n}.xls")
    issue = [x for x in b.sheet_by_name("italy_li").row_values(0) if isinstance(x, float)][0]
    k = [x for x in d if x[0] == y]
    print(n, "issued", xlrd.xldate_as_datetime(issue, b.datemode).date(), "months of the year:", len(k), "largest later change:", f"{max(abs(ref[x] / d[x] - 1) for x in k) * 100:.4f}%")
