"""Build reported.csv for Galaxy from the HKEX announcement PDFs (Q1 2018 onward).

Each Q1 and Q3 announcement carries a group table with three columns:
year-ago quarter, previous quarter, current quarter, for Total Net Revenue and Total GGR Win (HK$ m).
So Q1/Q3 values come from their own announcement, and Q2/Q4 values from the middle column of the
next Q3/Q1 announcement. Q2 and Q4 were first published in the interim / annual results, so their
release date is that results date.

A group GGR row is only accepted if it sits between the group's "Total Net Revenue" row and the
next property's (Galaxy Macau) "Total Net Revenue" row, so a property figure is never taken by mistake.
A few rows lose digits to footnote markers in the PDF text; those are listed in FIX with the reason.
"""
import csv, json, os, re, subprocess
from datetime import datetime

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data")
PDF = os.path.join(DATA, "pdf")
EXE = r"C:\Program Files\Git\mingw64\bin\pdftotext.exe"
ann = json.load(open(os.path.join(DATA, "announcements.json"), encoding="utf-8"))

def qend(q, y):
    return {1: f"{y}-03-31", 2: f"{y}-06-30", 3: f"{y}-09-30", 4: f"{y}-12-31"}[q]

def num(s):
    return float(s.replace(",", ""))

# Values hand-read from the -layout text where footnote markers merge with digits in -raw text.
# key: (file, field) -> [year-ago, previous, current]
FIX = {
    # Q3 2022: raw text "3,6858 1,3949 9189" = 3,685 / 1,394 / 918 with footnote markers 8, 9, 9
    ("2022111000071", "ggr"): [3685, 1394, 918],
}

records = {}   # (y, q) -> dict(nr, ggr, release, url, note)
results_dates = {}  # (y, q) for Q2 / Q4 -> (date, url)

for a in ann:
    t = a["title"]
    d = datetime.strptime(a["date"], "%d/%m/%Y %H:%M").date().isoformat()
    url = "https://www1.hkexnews.hk" + a["link"]
    if re.search(r"interim results", t, re.I):
        y = int(re.search(r"30 June (\d{4})", t).group(1))
        results_dates[(y, 2)] = (d, url)
    elif re.search(r"annual results", t, re.I):
        y = int(re.search(r"31 December (\d{4})", t).group(1))
        results_dates[(y, 4)] = (d, url)

for a in ann:
    t = a["title"]
    m = re.search(r"(first|third) quarter ended \d+ \w+ (\d{4})", t, re.I)
    if not m:
        continue
    q = 1 if m.group(1).lower() == "first" else 3
    y = int(m.group(2))
    if y < 2018:
        continue
    name = a["link"].rsplit("/", 1)[1][:-4]
    raw = os.path.join(PDF, name + ".raw.txt")
    if not os.path.exists(raw):
        subprocess.run([EXE, "-raw", "-l", "15", os.path.join(PDF, name + ".pdf"), raw])
    lines = open(raw, encoding="utf-8", errors="replace").read().splitlines()
    nr_idx = [i for i, l in enumerate(lines) if re.match(r"Total Net Revenue\d?\s+[\d,]+\s+[\d,]+\s+[\d,]+\s*$", l)]
    nr = ggr = None
    rounded = False
    if nr_idx:
        nr = [num(x) for x in lines[nr_idx[0]].split()[-3:]]
        end = nr_idx[1] if len(nr_idx) > 1 else len(lines)
        block = lines[nr_idx[0]:end]
        for i, l in enumerate(block):
            if not l.startswith("Total GGR Win"):
                continue
            # the numbers are on the same line or within the next 3 lines
            # (footnote markers sometimes push them down a line or two)
            for cand in [l[len("Total GGR Win"):]] + block[i + 1:i + 4]:
                mm = re.search(r"([\d,.]+)\s+([\d,.]+)\s+([\d,.]+)\s*$", cand)
                if mm:
                    v = [num(x) for x in mm.groups()]
                    if max(v) < 100:  # Q3 2018 table gives GGR in HK$ billion
                        v = [x * 1000 for x in v]
                        rounded = True
                    ggr = v
                    break
            break
    if (name, "ggr") in FIX:
        ggr = FIX[(name, "ggr")]
    d = datetime.strptime(a["date"], "%d/%m/%Y %H:%M").date().isoformat()
    url = "https://www1.hkexnews.hk" + a["link"]
    prev = (y, q - 1) if q == 3 else (y - 1, 4)
    yago = (y - 1, q)
    cols = [(yago, 0), (prev, 1), ((y, q), 2)]
    for key, j in cols:
        r = records.setdefault(key, {})
        for field, vals in (("nr", nr), ("ggr", ggr)):
            if vals is None:
                continue
            # keep the value from the latest table that shows the quarter (restated if needed),
            # but remember where the first one came from
            prec = 0 if (field == "ggr" and rounded) else 1
            r.setdefault(field + "_all", []).append((-prec, d, vals[j], url))
        if key == (y, q):
            r["release"], r["url"] = d, url

rows = []
for (y, q), r in sorted(records.items()):
    if "release" not in r:
        if (y, q) in results_dates:
            r["release"], r["url"] = results_dates[(y, q)]
        else:
            continue  # e.g. Q1 2017 only seen as a comparison column; not used
    for field, label in (("nr", "net_revenue"), ("ggr", "ggr")):
        allv = r.get(field + "_all", [])
        if not allv:
            continue
        vals = sorted(set(v for _, _, v, _ in allv))
        # use the earliest table in HK$ million that shows the quarter (rounded HK$ bn only if nothing else)
        allv.sort()
        v = allv[0][2]
        note = f"{label}, HK$ million, group"
        if len(vals) > 1:
            note += f"; other tables show {vals}"
        if q in (2, 4):
            note += "; value read from next quarter's KPI table, first published in results on release_date"
        if (y, q) == (2018, 1):
            note += ("; value read from the Q1 2019 table (net basis). Q1 2018's own release gave revenue on the"
                     " older gross basis, so this value is used only as the base for Q1 2019 growth")
        if (y, q) == (2018, 2) and field == "ggr":
            note += "; only shown rounded to HK$0.1 bn (17.2 bn)"
        if field == "ggr" and y >= 2022:
            note += "; City Clubs (satellite casinos) included only up to 26 Jun 2022"
        rows.append({"period_end": qend(q, y), "series": label, "reported_value": v,
                     "release_date": r["release"], "source_url": r["url"], "note": note})

# reported.csv with the brief's columns; series is put in note's first word and in a second file
with open(os.path.join(HERE, "reported.csv"), "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=["period_end", "reported_value", "release_date", "source_url", "note"])
    w.writeheader()
    for r in rows:
        w.writerow({k: r[k] for k in w.fieldnames})
for r in rows:
    print(r["period_end"], r["series"], r["reported_value"], r["release_date"], r["note"][:90])

