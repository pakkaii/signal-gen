"""Parse JMTBA monthly final reports (受注確報, kakuhouYYMM.pdf) into data/jmtba_monthly.csv.

For each month: total orders (受注総額), domestic (内需計), foreign (外需), in million yen, the month's value
and the calendar-year cumulative, plus the date the report says the NEXT month's final report will be posted
(次回の掲示は...). That gives the posting date of every final report from the one before it.
"""
import os, re, sys, glob, subprocess, csv

sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
JM = os.path.join(HERE, "data", "jmtba")
EXE = r"C:\Program Files\Git\mingw64\bin\pdftotext.exe"
NUM = r"(-?[\d,]+)"


def text(pdf):
    out = pdf[:-4] + ".raw.txt"
    if not os.path.exists(out):
        subprocess.run([EXE, "-raw", "-enc", "UTF-8", "-l", "1", pdf, out], check=True)
    return open(out, encoding="utf-8", errors="replace").read()


def num(s):
    return int(s.replace(",", ""))


rows = []
for pdf in sorted(glob.glob(os.path.join(JM, "kakuhou*.pdf"))):
    yymm = re.search(r"kakuhou(\d{4})", pdf).group(1)
    t = text(pdf)
    t = t.replace("\u3000", " ")
    h = re.search(r"(\d{4})年\s*(\d{1,2})月分\s*受注確報", t)
    nxt = re.search(r"次回の掲示は\s*(\d{4})年\s*(\d{1,2})月\s*(\d{1,2})日", t)
    vals = {}
    for key, pat in (("domestic", r"1\s*-\s*11\s*[．.]\s+"), ("foreign", r"\n\s*12\s*[．.]\s+"), ("total", r"1\s*-\s*12\s*[．.]\s+")):
        m = re.search(pat + NUM + r"\s+([\d.,\-]+|-)\s+([\d.,\-]+|-)\s+" + NUM, t)
        if m:
            vals[key] = (num(m.group(1)), num(m.group(4)))
    if not h or len(vals) < 3:
        print("PARSE PROBLEM", os.path.basename(pdf), bool(h), list(vals))
        continue
    y, mth = int(h.group(1)), int(h.group(2))
    assert (y % 100, mth) == (int(yymm[:2]), int(yymm[2:])), pdf
    row = {"month": f"{y}-{mth:02d}",
           "total": vals["total"][0], "domestic": vals["domestic"][0], "foreign": vals["foreign"][0],
           "total_cum": vals["total"][1], "domestic_cum": vals["domestic"][1], "foreign_cum": vals["foreign"][1],
           "next_final_post_date": f"{int(nxt.group(1))}-{int(nxt.group(2)):02d}-{int(nxt.group(3)):02d}" if nxt else ""}
    if row["domestic"] + row["foreign"] != row["total"]:
        print("sum check off", row["month"], row["domestic"] + row["foreign"] - row["total"])
    rows.append(row)

# posting date of each final report = the "next posting" date printed in the previous month's report
for i, r in enumerate(rows):
    r["final_post_date"] = rows[i - 1]["next_final_post_date"] if i > 0 else ""
out = os.path.join(HERE, "data", "jmtba_monthly.csv")
with open(out, "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
    w.writeheader()
    w.writerows(rows)
print(len(rows), "months", rows[0]["month"], "to", rows[-1]["month"], "->", out)
