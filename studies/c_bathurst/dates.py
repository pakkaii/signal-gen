"""dates.py: writes customs_release_dates.csv (Stats NZ release pages saved for the Tauranga study) and dates.csv (report day, day the quarter's third month came out).
Report day = date on Bathurst's own list, or the earlier filing day shown by Quartr where they differ."""
import re, glob, csv, calendar, datetime as dt
C={}
for f in sorted(glob.glob("../c_port_of_tauranga/data/statsnz_releases/*.html")):
    m,y=re.search(r"trade-(\w+)-(\d{4})",f).groups(); k=list(calendar.month_name).index(m.capitalize()); e=dt.date(int(y),k,calendar.monthrange(int(y),k)[1])
    d=[dt.date.fromisoformat(x) for x in re.findall(r'PublicationDate&quot;:&quot;(\d{4}-\d\d-\d\d)',open(f,encoding="utf8").read())]; d=[x for x in d if 0<(x-e).days<70]
    if d: C[f"{y}{k:02d}"]=(d[0],(d[0]-e).days)
w=csv.writer(open("customs_release_dates.csv","w",newline="")); w.writerow(["month","released","days_after_month_end"]); [w.writerow([m,*C[m]]) for m in sorted(C)]
REP={"2018Q4":"2019-01-24","2019Q1":"2019-04-17","2019Q2":"2019-07-24","2019Q3":"2019-10-30","2019Q4":"2020-01-30","2024Q1":"2024-04-29","2024Q2":"2024-07-31","2024Q3":"2024-10-30","2024Q4":"2025-01-28",
     "2025Q1":"2025-04-30","2025Q2":"2025-07-29","2025Q3":"2025-10-28","2025Q4":"2026-01-30","2026Q1":"2026-04-30","2026Q2":"2026-07-30","2026Q3":"2026-10-29"}
w=csv.writer(open("dates.csv","w",newline="")); w.writerow(["quarter","report_date","third_month_released","days","months_used"])
for q,r in REP.items(): m=f"{q[:4]}{int(q[5])*3:02d}"; n=(dt.date.fromisoformat(r)-C[m][0]).days; w.writerow([q,r,C[m][0],n,3 if n>=5 else 2])
