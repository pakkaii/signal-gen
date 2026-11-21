"""Parse JMTBA preliminary reports (受注速報) into data/jmtba_prelim.csv.

Sources: the current preliminary on jmtba.or.jp (data/jmtba/sokuhou*.pdf) and the Internet Archive copies of
older ones (data/wayback_sokuhou/). Each gives the month's total (受注総額), domestic (内需) and foreign (外需)
orders in million yen, and the date the NEXT preliminary will be posted (次回の掲示は...).
The posting date of each preliminary is taken from the previous month's preliminary when we have it; otherwise
the Internet Archive capture time is an upper bound (it was online by then).
"""
import os, re, sys, glob, subprocess, csv

sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
EXE = r"C:\Program Files\Git\mingw64\bin\pdftotext.exe"
ZEN = str.maketrans("０１２３４５６７８９，", "0123456789,")

cdx = {}
cdxp = os.path.join(HERE, "data", "wayback_sokuhou", "cdx.txt")
if os.path.exists(cdxp):
    for line in open(cdxp, encoding="utf-8"):
        p = line.split()
        if len(p) == 2:
            name = re.sub(r"[^A-Za-z0-9_.-]", "_", p[1].split("jmtba.or.jp", 1)[1].strip("/"))
            cdx[name] = p[0]

FINAL = {}
for r in csv.DictReader(open(os.path.join(HERE, "data", "jmtba_monthly.csv"), encoding="utf-8")):
    FINAL[r["month"]] = int(r["total"])

files = sorted(glob.glob(os.path.join(HERE, "data", "wayback_sokuhou", "*.pdf"))) + \
        sorted(glob.glob(os.path.join(HERE, "data", "jmtba", "sokuhou*.pdf")))
recs = {}
for pdf in files:
    out = pdf[:-4] + ".raw.txt"
    if not os.path.exists(out):
        r = subprocess.run([EXE, "-raw", "-enc", "UTF-8", "-l", "2", pdf, out], capture_output=True)
        if r.returncode != 0 or not os.path.exists(out):
            print("unreadable", os.path.basename(pdf))
            continue
    t = open(out, encoding="utf-8", errors="replace").read().translate(ZEN).replace("\u3000", " ")
    h = re.search(r"(\d{4})年\s*(\d{1,2})月分\s*受注速報", t)
    if not h:
        h2 = re.search(r"(\d{2})/(\d{1,2})月", t)
        print("no header", os.path.basename(pdf), t[:80].replace("\n", " "))
        continue
    nxt = re.search(r"次回の掲示は\s*(\d{4})年\s*(\d{1,2})月\s*(\d{1,2})日", t)
    vals = {}
    for key, lab in (("domestic", r"うち内需"), ("foreign", r"うち外需")):
        m = re.search(lab + r"\s+([\d,]+)", t)
        if m:
            vals[key] = int(m.group(1).replace(",", ""))
    # the total's label is often printed away from its numbers; the total is the number line just above うち内需
    # (in -raw text) or right after 受注総額 (in older files). Keep whichever equals domestic + foreign.
    cands = re.findall(r"(?:^|\n)\s*(?:受注総額\s+)?([\d,]{5,})\s+[\d.]+\s+[\d.]+[^\n]*\n\s*うち内需", t)
    cands += re.findall(r"受注総額\s+([\d,]{5,})", t)
    if "domestic" in vals and "foreign" in vals:
        s = vals["domestic"] + vals["foreign"]
        for c in cands:
            if abs(int(c.replace(",", "")) - s) <= 2:
                vals["total"] = int(c.replace(",", ""))
                break
        else:
            if cands:
                print("total differs from domestic + foreign", os.path.basename(pdf), cands, s)
    if len(vals) < 3:
        print("values missing", os.path.basename(pdf), vals)
        continue
    month = f"{int(h.group(1))}-{int(h.group(2)):02d}"
    # JMTBA sometimes forgot to update either the title or the table head ("19/3月"). When they disagree, keep
    # the month whose final total is within 3% of this preliminary total (used only to label the file).
    col = re.search(r"(\d{2})/\s*(\d{1,2})月", t)
    if col and "total" in vals:
        cm = f"{2000 + int(col.group(1))}-{int(col.group(2)):02d}"
        if cm != month:
            fits = [c for c in (month, cm) if c in FINAL and abs(vals["total"] / FINAL[c] - 1) < 0.03]
            print("title says", month, "but table says", cm, "-", os.path.basename(pdf), "-> kept:", fits or "neither")
            if len(fits) != 1:
                continue
            month = fits[0]
    name = os.path.basename(pdf)
    ts = cdx.get(name, "")
    rec = {"month": month, **vals,
           "next_prelim_post_date": f"{int(nxt.group(1))}-{int(nxt.group(2)):02d}-{int(nxt.group(3)):02d}" if nxt else "",
           "archive_capture": f"{ts[:4]}-{ts[4:6]}-{ts[6:8]}" if ts else "", "file": name}
    if month in recs and recs[month]["total"] != rec["total"]:
        print("two different preliminaries for", month, recs[month]["total"], rec["total"])
    recs.setdefault(month, rec)

rows = [recs[k] for k in sorted(recs)]
nextd = {}
for r in rows:
    y, m = map(int, r["month"].split("-"))
    nm = f"{y + (m == 12)}-{(m % 12) + 1:02d}"
    if r["next_prelim_post_date"]:
        nextd[nm] = r["next_prelim_post_date"]
for r in rows:
    r["prelim_post_date"] = nextd.get(r["month"], "")
with open(os.path.join(HERE, "data", "jmtba_prelim.csv"), "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=["month", "total", "domestic", "foreign", "prelim_post_date",
                                      "archive_capture", "next_prelim_post_date", "file"])
    w.writeheader()
    w.writerows(rows)
print(len(rows), "preliminary months:", ", ".join(r["month"] for r in rows))
