"""Builds extraction/uss_reported.csv, uss_monthly.csv and uss_plan.csv from the files saved in data/.
.venv/Scripts/python -I -X utf8 studies/c_uss/build_extraction.py
Company year FY3/Y runs April Y-1 to March Y; output quarters are calendar quarters."""
import csv
import pathlib
import re
import shutil
import subprocess
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from parse_monthly import load  # noqa: E402
from parse_news import items  # noqa: E402

D, OUT = HERE / "data", HERE / "extraction"
B = "https://www.ussnet.co.jp"
EXE = shutil.which("pdftotext") or r"C:\Program Files\Git\mingw64\bin\pdftotext.exe"
URL = {}
for lst in ("filelist.txt", "list1.txt", "list2.txt", "list3.txt"):
    if (D / lst).exists():
        for ln in (D / lst).read_text(encoding="utf-8").splitlines():
            if ln.strip():
                u, n = ln.split()
                URL[n] = u if u.startswith("http") else B + u
MONTHS = "January February March April May June July August September October November December".split()


def text(name, raw=True):
    c = D / (name + (".raw.txt" if raw else ".lay.txt"))
    if not c.exists():
        subprocess.run([EXE, "-enc", "UTF-8", "-raw" if raw else "-layout", str(D / name), str(c)], check=True)
    return c.read_text(encoding="utf-8", errors="replace")


def nums(s):
    return [int(x.replace(",", "")) for x in re.findall(r"\d{1,3}(?:,\d{3})+", s)]


def cq(fy, q):
    """company quarter -> calendar quarter label"""
    return f"{fy}Q1" if q == 4 else f"{fy - 1}Q{q + 1}"


def results_date(fy, q):
    t = text(f"report_fy{fy}_q{q}.pdf")[:1500]
    m = [x for x in re.findall(r"((?:%s) \d{1,2}, 20\d\d)" % "|".join(MONTHS), t)]
    # the first page carries the quarter-end date in the title and the announcement date just below
    for x in m:
        mo, d, y = re.match(r"(\w+) (\d+), (\d+)", x).groups()
        mo = MONTHS.index(mo) + 1
        want = {1: ((7, 8), fy - 1), 2: ((10, 11), fy - 1), 3: ((1, 2), fy), 4: ((4, 5), fy)}[q]
        if mo in want[0] and int(y) == want[1]:
            return f"{y}-{mo:02d}-{int(d):02d}"
    return {(2015, 2): "2014-11-11"}.get((fy, q), "")   # scanned page, read by eye


KEYS = ("Net sales", "Consignment fees", "Contract completion fees", "Successful bid fees")

# Running fee totals printed in the bar charts of the older slides (rightmost bar), read by position of the
# printed number and checked against the same figure printed as the year-ago bar one year later.
OLD_FEES = {(2013, 3): (8786, 7827, 11222), (2013, 4): (11817, 10873, 15626),
            (2014, 1): (3030, 2888, 4136), (2014, 2): (5868, 5659, 8121), (2014, 3): (9000, 8624, 12395), (2014, 4): (12241, 11958, 17190),
            (2015, 1): (3144, 2839, 4043), (2015, 2): (6114, 5661, 8067), (2015, 3): (9325, 8674, 12310), (2015, 4): (12636, 12083, 17096),
            (2016, 1): (3218, 3059, 4292), (2016, 2): (6129, 5944, 8623), (2016, 3): (9343, 8974, 13138), (2016, 4): (12780, 12335, 18168)}


# Single quarters printed in the slides' bar charts, read by eye from the page images of the May 2018 and May 2019
# slides (sales, consignment, completion, buyer); each is checked below to be printed in its own quarter's slides too.
CHART = {2017: ((13104, 12273, 12797, 14635), (3120, 2821, 3049, 3441), (2973, 2806, 2898, 3393), (4442, 4174, 4283, 5086)),
         2018: ((13898, 13288, 15322, 17011), (3308, 3036, 3748, 4060), (3159, 3077, 3596, 4025), (4658, 4505, 5107, 5921)),
         2019: ((16356, 15193, 15727, 17406), (3923, 3537, 3749, 4060), (3792, 3501, 3584, 4019), (5565, 5231, 5417, 6099))}


def appendix(fy, q):
    """Quarter-by-quarter table at the back of the slides (first printed Nov 2022, from April 2019 on)."""
    src = (fy, q) if (fy, q) >= (2023, 2) else (2023, 2)
    t = text(f"slides_fy{src[0]}_q{src[1]}.pdf")
    i = t.rfind("Appendix", 0, max(m.start() for m in re.finditer(r"^Consignment fees ?\(", t, re.M)))
    block = t[max(0, i - 2500):i + 5000]
    out = []
    for k in KEYS:
        got = None
        for m in re.finditer(r"^" + k + r"[^\d]{0,40}?((?:\d{1,3},\d{3} ?)+)", block, re.M):
            v = nums(m[1])
            if 13 <= len(v) <= 16:
                got = v
                break
        out.append(got)
    n = {len(v) for v in out if v}
    assert None not in out and len(n) == 1, (fy, q, out)
    n = n.pop()
    pos = n - 1 - ((src[0] - fy) * 4 + src[1] - q)
    return tuple(v[pos] for v in out)


def printed_quarter(fy, q):
    if fy <= 2016:
        return None
    return tuple(v[q - 1] for v in CHART[fy]) if fy <= 2019 else appendix(fy, q)


def ja_segment(fy, q):
    """External auto-auction sales, year to date, from the Japanese results report's segment table."""
    import json
    f = HERE / "segment_external_2013_2016.json"
    if f.exists():
        return json.loads(f.read_text(encoding="utf-8")).get(f"fy{fy}_q{q}")
    return None


def cumulative(fy, q):
    if fy <= 2016:
        s = ja_segment(fy, q)
        return (s["value"] if s else None,) + OLD_FEES[(fy, q)]
    t = text(f"slides_fy{fy}_q{q}.pdf")
    i = min(m.start() for m in re.finditer(r"^Consignment fees \d", t, re.M))
    block = t[max(0, i - 400):i + 600]
    out = []
    for k in KEYS:
        line = [ln for ln in block.splitlines() if re.match(k + r" \d", ln)]
        v = nums(line[0])
        assert len(v) == 3, (fy, q, line)
        out.append(v[2])
    return tuple(out)


def reported():
    rows, cum = [], {}
    for fy in range(2013, 2028):
        for q in (1, 2, 3, 4):
            if (fy == 2013 and q < 3) or (fy == 2027 and q > 2):
                continue
            cum[(fy, q)] = cumulative(fy, q)
    for (fy, q), c in cum.items():
        if (fy, q) == (2013, 3):
            continue
        if q == 1:
            cur = list(c)
        else:
            p = cum[(fy, q - 1)]
            cur = [a - b if a is not None and b is not None else None for a, b in zip(c, p)]
        note, derived = [], "no" if q == 1 else "yes"
        slide = f"slides_fy{fy}_q{q}.pdf"
        if q > 1 and fy >= 2017:
            # the slides also print the single quarter (chart, from Nov 2022 a table); it is cut, not rounded,
            # so it is equal to or 1 below the difference of running totals
            pr = list(printed_quarter(fy, q))
            own = set(nums(text(slide)))
            assert all(x in own for x in pr), ("not printed in own slides", fy, q, pr)
            assert all(y - x in (0, 1) for x, y in zip(pr, cur)), ("running totals disagree", fy, q, pr, cur)
            if None not in pr:
                off = [k for k, a, b in zip(("sales", "consignment", "completion", "buyer"), pr, cur) if a != b]
                cur, derived = pr, "no"
                if off:
                    note.append("quarter as printed; 1 below difference of running totals for " + ", ".join(off))
        src = URL[slide]
        if fy <= 2016:
            s = ja_segment(fy, q)
            if s:
                src += " ; " + s["url"]
            note.append("sales from the segment table (external customers) of the Japanese results report; fees from the slides' running-total charts")
        if (fy, q) == (2016, 4):
            note.append("first quarter with the motorcycle auctions (JBA) in segment sales; not in car counts")
        if (fy, q) == (2018, 3):
            note.append("JAA and HAA Kobe consolidated from this quarter")
        if (fy, q) == (2018, 2):
            note.append("JAA and HAA Kobe bought 24 Aug 2017 but in neither sales nor car counts this quarter")
        rows.append([cq(fy, q), results_date(fy, q)] + ["" if x is None else x for x in cur] + [derived, src, "; ".join(note)])
    return rows, cum


def plan():
    rows, dates = [], {}
    for fy in range(2013, 2028):
        for q in (1, 2, 3, 4):
            if (fy == 2013 and q < 3) or (fy == 2027 and q > 2):
                continue
            slide = f"slides_fy{fy}_q{q}.pdf"
            t = text(slide)
            py = fy + 1 if q == 4 else fy
            when = results_date(fy, q)
            v = None
            if fy <= 2016:
                ln = [x for x in t.splitlines() if x.startswith("Auto Auction Business Total")]
                v = nums(ln[0])
                assert len(v) == 6, (fy, q, ln)
                v = v[-1]
                where = "last column (Forecast) of the slides' five-year table"
            else:
                i = t.find("Forecast by Business Segment", t.find("Forecast by Business Segment") + 1 if "Contents" in t else 0)
                cand = [x for x in t.splitlines() if re.match(r"Auto auction( business)? \d", x) and "(" not in x]
                # forecast row: the last such row in the deck
                n = nums(cand[-1])
                where = "slide 'Forecast by Business Segment'"
                if (fy, q) == (2020, 4):
                    n = []
                if n:
                    v = n[-1]
            rows.append([when, f"{py}-03-31", "year", "" if v is None else v, URL[slide],
                         where if v is not None else "no plan given (Covid); first plan came with the Aug 2020 results"])
            if v is not None and fy > 2016:
                dates[(fy, q)] = cand[-1]
    return rows, dates


def monthly():
    own, prior, tot, ptot = load()
    pub = {}
    for f, d, u, t in items("en_*news*"):
        m = re.search(r"Preliminary auction data for (\w+) (20\d\d)", t)
        if m:
            k = f"{m[2]}-{MONTHS.index(m[1]) + 1:02d}"
            pub.setdefault(k, (d.replace("/", "-"), "IR news page: preliminary auction data for the month"))
    for f, d, u, t in items("en_*news*"):
        if "Group Used Car Auction Data" in t and "Correction" not in t:
            y, mo, _ = map(int, d.split("/"))
            k = f"{y - 1}-12" if mo == 1 else f"{y}-{mo - 1:02d}"
            pub.setdefault(k, (d.replace("/", "-"), "IR news page: quarterly notice of group auction data"))
    pub.setdefault("2015-06", ("2015-07-06", "date in the exchange filing's number, seen in a web search only"))
    pub.setdefault("2015-09", ("2015-10-05", "date in the exchange filing's number, seen in a web search only"))
    rows = []
    for k in sorted(own):
        if not ("2013-01" <= k <= "2026-09"):
            continue
        c, s, fy = own[k]
        d, why = pub.get(k, ("", ""))
        n = [("date from " + why) if why else "publication date not found"]
        if k >= "2017-10":
            if k == "2017-10":
                n.append("JAA and HAA Kobe counted from this month")
        if k in prior and None not in prior[k] and prior[k] != (c, s):
            n.append(f"next year's page shows {prior[k]}")
        page = "monthly/index.html" if fy == 2027 else f"monthly/{fy}/index.html"
        rows.append([k, c, s, d, f"{B}/en/ir/library/{page}", "; ".join(n)])
    return rows


def write(name, head, rows):
    with open(OUT / name, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(head)
        w.writerows(rows)
    print(name, len(rows))


if __name__ == "__main__":
    r, cum = reported()
    write("uss_reported.csv", ["quarter", "results_date", "segment_sales_m", "consign_fee_m", "completion_fee_m", "buyer_fee_m",
                               "derived_from_cumulative", "source_url", "note"], r)
    p, pl = plan()
    write("uss_plan.csv", ["given_on", "period_end", "period_type", "segment_plan_m", "source_url", "note"], p)
    for k, v in pl.items():
        print("  plan row", k, v)
    write("uss_monthly.csv", ["month", "consigned", "sold", "published_date", "source_url", "note"], monthly())
