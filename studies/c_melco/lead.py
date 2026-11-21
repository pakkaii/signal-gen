"""Lead check for the Melco test.

1. When is the signal complete? DICJ posts each month's GGR in the first days of the next month
   (see the Galaxy test). The quarter's market total is therefore complete about 1-2 days
   after quarter end.
2. When does Melco first publish? Its earnings release (reported.csv release_date).
3. Does anything come earlier? Scans every Melco 6-K and every Studio City International
   Holdings 6-K filed between a quarter's end and Melco's release (and in the quarter itself)
   for quarter results, preliminary figures or revenue ranges.
"""
import csv
import json
import os
import re
import sys

import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from textutil import to_text  # noqa: E402

DATA = os.path.join(HERE, "data")
rep = pd.read_csv(os.path.join(HERE, "reported_yearago.csv"), parse_dates=["period_end", "release_date"])
rel = rep.groupby("period_end").release_date.first()

EARN = re.compile(r"(?i)(unaudited|announces?)[^.]{0,60}(first|second|third|fourth) quarter[^.]{0,30}(earnings|results)")
PRELIM = re.compile(r"(?i)(preliminary (?:unaudited )?(?:first|second|third|fourth) quarter[^.]{0,200}|"
                    r"(?:operating revenues|net revenues?|gross gaming revenues?)[^.]{0,80}(?:expected to be|is expected|estimated to be|to be between|in the range of)[^.]{0,200})")


def scan(filings, folder, who):
    out = []
    for f in filings:
        d = pd.Timestamp(f["date"])
        acc = f["acc"].replace("-", "")
        for n in f["docs"]:
            p = os.path.join(folder, f"{f['date']}_{acc}_{n}")
            if not os.path.exists(p) or re.search(r"6ka?\.htm$", n):
                continue
            t = re.sub(r"\s+", " ", to_text(p))
            head = t[:1500]
            # quarter this filing falls after: the latest quarter end before the filing date
            qe = (d - pd.offsets.QuarterEnd(1)) if not d.is_quarter_end else d
            r = rel.get(qe)
            earn = bool(EARN.search(head))
            pre = [m.group(0)[:200] for m in PRELIM.finditer(t)]
            pre = [x for x in pre if re.search(r"US\$|HK\$|MOP|%", x)]
            if r is not None and d <= r and (earn or pre):
                out.append((who, f["date"], n, qe.date(), r.date(), "earnings release" if earn else "preliminary figures", (pre[:1] or [head[60:200]])[0]))
    return out


mel = json.load(open(os.path.join(DATA, "filings.json")))
sc = json.load(open(os.path.join(DATA, "filings_studio_city.json")))
hits = scan(mel, os.path.join(DATA, "6k"), "Melco") + scan(sc, os.path.join(DATA, "6k_studio_city"), "Studio City Intl")
same, before = 0, []
for h in hits:
    if h[0] == "Melco" and h[5] == "earnings release" and pd.Timestamp(h[1]) >= pd.Timestamp(h[4]):
        continue  # Melco's own release (filed the day after its dateline)
    if h[0] == "Studio City Intl" and h[5] == "earnings release" and pd.Timestamp(h[1]) >= pd.Timestamp(h[4]):
        same += 1
        continue
    before.append(h)
print(f"Studio City International earnings releases filed on or after Melco's release date: {same}")
print(f"Filings before Melco's release that carry quarter results or preliminary figures: {len(before)}")
for h in before:
    print("  ", *h)

# Studio City International's own release dates against Melco's
sc_rel = []
for f in sc:
    acc = f["acc"].replace("-", "")
    for n in f["docs"]:
        p = os.path.join(DATA, "6k_studio_city", f"{f['date']}_{acc}_{n}")
        if os.path.exists(p) and not re.search(r"6ka?\.htm$", n):
            head = re.sub(r"\s+", " ", to_text(p))[:1500]
            m = EARN.search(head)
            mq = re.search(r"(?i)(first|second|third|fourth) quarter (?:of )?(20\d\d)", head)
            if m and mq:
                q = {"first": 3, "second": 6, "third": 9, "fourth": 12}[mq.group(1).lower()]
                pe = pd.Timestamp(int(mq.group(2)), q, 1) + pd.offsets.MonthEnd(0)
                sc_rel.append((pe, pd.Timestamp(f["date"])))
scr = pd.DataFrame(sc_rel, columns=["pe", "sc_filed"]).groupby("pe").sc_filed.min()
cmp_ = pd.DataFrame({"melco_release": rel, "studio_city_filed": scr}).dropna()
diff = (cmp_.studio_city_filed - cmp_.melco_release).dt.days
print(f"\nStudio City International results 6-K vs Melco release, quarters compared: {len(cmp_)}; "
      f"days after Melco: min {diff.min()}, median {diff.median():.0f}, max {diff.max()}")

lead = (rel - rel.index).dt.days - 2
print(f"Lead (Melco release minus DICJ quarter total, taken as 2 days after quarter end): median {lead.median():.0f} days, "
      f"min {lead.min()}, max {lead.max()}")
