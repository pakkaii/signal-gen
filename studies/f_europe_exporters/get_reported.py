"""Reads each company's reported figure from its own filings (SEC EDGAR 6-K documents) and writes
<company>_reported.csv: period_end, value, yearago_same_filing, release_date, source_url, note.

Run:  .venv/Scripts/python -I studies/f_europe_exporters/get_reported.py asml|ferrari|novo|all
Nothing is typed by hand; a value that cannot be read is left out.
"""
import csv
import datetime as dt
import json
import pathlib
import re
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import common as C  # noqa: E402
import secutil as S  # noqa: E402

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
HERE = C.HERE
NUM = r"\(?-?[\d][\d,\.]*\)?"


def nums(s, n=12):
    out = []
    for x in re.findall(NUM, s):
        y = x.strip("()").replace(",", "")
        try:
            out.append(float(y))
        except ValueError:
            pass
    return out[:n]


def prev_quarter_end(d):
    d = dt.date.fromisoformat(d)
    m = ((d.month - 1) // 3) * 3 + 1
    return dt.date(d.year, m, 1) - dt.timedelta(days=1)


def write(name, rows):
    rows = sorted(rows, key=lambda r: r["period_end"])
    with open(HERE / f"{name}_reported.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["period_end", "value", "yearago_same_filing", "release_date", "source_url", "note"])
        w.writeheader()
        w.writerows(rows)
    print(name, len(rows), "quarters", rows[0]["period_end"], "to", rows[-1]["period_end"])


def in_window(d, windows):
    md = d[5:]
    return any(a <= md <= b for a, b in windows)


def asml():
    cik, rows, seen = 937966, [], set()
    for d, acc, prim in S.filings(cik):
        if d < "2012-01-01" or not in_window(d, [("01-13", "01-31"), ("04-10", "04-25"), ("07-10", "07-25"), ("10-10", "10-25")]):
            continue
        pe = prev_quarter_end(d).isoformat()
        if pe in seen:
            continue
        for name, url in S.docs(cik, acc):
            if "interim" in name.lower() or "presentation" in name.lower():
                continue
            t = S.text(cik, acc, name, url)
            got = None
            for m in re.finditer(r"Net system sales", t):
                ctx = t[max(0, m.start() - 320):m.start()]
                raw = re.findall(r"\d[\d,]*\.\d", t[m.end():m.end() + 90].split("Net service")[0])
                h = [float(x.replace(",", "")) for x in raw]
                yrs = [int(y) for y in re.findall(r"(20[012]\d)", ctx)]
                if len(h) < 2 or min(h[:2]) < 300 or len(h) >= 5 or "six-month" in ctx or len(yrs) < 2 or yrs[-1] == yrs[-2]                         or not re.search(r"(Jan|Feb|Mar|Apr|Jun|Jul|Sep|Oct|Dec)[a-z]* \d{1,2},", ctx):
                    continue
                cur, ya = (h[0], h[1]) if yrs[-2] > yrs[-1] else (h[1], h[0])
                got = (cur, ya)
                break
            if not got:
                continue
            rows.append({"period_end": pe, "value": got[0], "yearago_same_filing": got[1], "release_date": d, "source_url": url,
                         "note": "net system sales, EUR million; three-month column of the summary income statement"})
            seen.add(pe)
            break
    by = {r["period_end"]: r for r in rows}
    for r in rows:
        ya = by.get(str(int(r["period_end"][:4]) - 1) + r["period_end"][4:])
        if ya and abs(ya["value"] - r["yearago_same_filing"]) > 0.02 * ya["value"]:
            print("  check: year-ago in", r["period_end"], "filing is", r["yearago_same_filing"], "but first print was", ya["value"])
    write("asml", rows)


def ferrari():
    cik, rows, seen = 1648416, [], set()
    for d, acc, prim in S.filings(cik):
        if not in_window(d, [("01-28", "02-12"), ("04-28", "05-12"), ("07-25", "08-08"), ("10-28", "11-12")]):
            continue
        pe = prev_quarter_end(d).isoformat()
        if pe in seen:
            continue
        for name, url in S.docs(cik, acc):
            t = S.text(cik, acc, name, url)
            got = None
            for m in re.finditer(r"(?i)(total shipments|shipments \(?(?:in )?units\)?|shipments\s*\|)", t):
                a, b = t.rfind("\n", 0, m.start()), t.find("\n", m.end())
                line = t[a + 1:b if b > 0 else None]
                def qnums(txt):                                  # a quarter's shipments; year-to-date figures are larger
                    v = [float(x.replace(",", "").replace(".", "")) for x in re.findall(r"(?<![\d,.])\d{1,2}[,.]\d{3}(?![\d,.])", txt)]
                    return [x for x in v if 1000 <= x < 4000]
                before, after = qnums(line[:m.start() - a - 1]), qnums(line[m.end() - a - 1:])
                v = before[-2:] if len(before) >= 2 else after[:2]   # the row's own figures sit next to its label
                for i in range(len(before) - 2):                     # current, year-ago, change (when the change is 1,000 or more)
                    if abs(before[i] - before[i + 1]) == before[i + 2]:
                        v = before[i:i + 2]
                if len(v) >= 2:
                    got = (v, line)
                    break
            if got:
                rows.append({"period_end": pe, "value": got[0][0], "yearago_same_filing": got[0][1], "release_date": d, "source_url": url,
                             "note": "total shipments, units; line: " + re.sub(r"\s+", " ", got[1])[:110]})
                seen.add(pe)
                break
    write("ferrari", rows)


def novo():
    cik = 353278
    sub = json.loads(C.get(f"https://data.sec.gov/submissions/CIK{cik:010d}.json", cache=f"sec/sub_{cik}.json"))
    recs = [sub["filings"]["recent"]] + [json.loads(C.get("https://data.sec.gov/submissions/" + f["name"], cache="sec/" + f["name"])) for f in sub["filings"]["files"]]
    fl = sorted((r["filingDate"][i], r["accessionNumber"][i], r["size"][i]) for r in recs for i in range(len(r["form"])) if r["form"][i] == "6-K")
    rel, vals = {}, {}
    wins = [("01-25", "02-12"), ("04-24", "05-12"), ("08-01", "08-14"), ("10-24", "11-10")]
    for y in range(2015, 2027):
        for a, b in wins:
            cand = sorted([f for f in fl if f[0][:4] == str(y) and a <= f[0][5:] <= b], key=lambda f: -f[2])[:3]
            done = False
            for d, acc, size in sorted(cand):
                for name, url in S.docs(cik, acc):
                    t = S.text(cik, acc, name, url)
                    if len(t) < 50000 or not re.search(r"(?i)financial report for the period", t[:8000]):
                        continue
                    pe = prev_quarter_end(d).isoformat()
                    rel.setdefault(pe, (d, url))
                    done = True
                    m = re.search(r"(?is)quarterly numbers in DKK.{0,400}?\(Amounts in DKK million", t)
                    if m:
                        seg = t[m.start():m.start() + 14000]
                        g = re.search(r"(?i)sales by geographic", seg)
                        seg = seg[g.start():] if g else seg
                        for lab in (r"- ?The US\b", r"\bUSA\b", r"North America(?! Operations)", r"North America Operations"):
                            r_ = re.search(lab + r"([^\n]*)", seg)
                            if r_:
                                v = [x for x in nums(r_.group(1)) if x >= 1000][:8]
                                if len(v) == 8:
                                    yr = int(pe[:4])
                                    for k, x in enumerate(v):
                                        q_end = dt.date(yr - k // 4, [12, 9, 6, 3][k % 4], [31, 30, 30, 31][k % 4]).isoformat()
                                        vals.setdefault(q_end, []).append((d, x, re.sub(r"\W", "", lab)[:14], url))
                                    break
                    else:
                        hits = [nums(x.group(1)) for x in re.finditer(r"US Operations\s*\|([^\n]*(?:\n[^\n]*){0,3})", t)]
                        hits = [h for h in hits if h and h[0] > 10000]
                        if hits:
                            vals.setdefault(pe, []).append((d, hits[min(1, len(hits) - 1)][0], "USOperations_quarter_table", url))
                    break
                if done:
                    break
            if not done:
                print("  no report found in window", y, a, b, [(c[0], c[2]) for c in cand])
    rows = []
    for pe in sorted(vals):
        first = min(vals[pe])          # earliest filing giving this quarter
        ya_pe = dt.date(int(pe[:4]) - 1, int(pe[5:7]), int(pe[8:])).isoformat()
        same = [x for x in vals.get(ya_pe, []) if x[0] == first[0]]
        if pe not in rel:
            continue
        rows.append({"period_end": pe, "value": first[1], "yearago_same_filing": same[0][1] if same else "", "release_date": rel[pe][0],
                     "source_url": first[3], "note": f"US (or North America) sales, DKK million; row '{first[2]}' in the report filed {first[0]}"})
    write("novo", rows)
    print("release dates found:", len(rel), "| quarters with a value:", len(vals))


if __name__ == "__main__":
    which = sys.argv[1] if len(sys.argv) > 1 else "all"
    for f in (asml, ferrari, novo):
        if which in (f.__name__, "all"):
            f()
