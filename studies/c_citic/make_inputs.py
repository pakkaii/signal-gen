"""Reports and notices in data/docs, and reports_quartr.csv -> prints.csv and notices.csv. Turnover is not touched."""
import csv
import re
import subprocess
import sys

from net import DATA, HERE

URL = {r["name"]: r["url"] for r in csv.DictReader(open(HERE / "documents.csv", encoding="utf-8"))}
NUM = r"-?\(?\d{1,3}(?:,\d{3})+(?:\.\d+)?\)?"
MON = "January February March April May June July August September October November December".split()


def text(name):
    t = subprocess.run(["pdftotext", "-raw", "-enc", "UTF-8", str(DATA / "docs" / f"{name}.pdf"), "-"],
                       capture_output=True).stdout.decode("utf-8", "replace")
    t = re.sub("[\u00a0\ue000-\uf8ff\u2000-\u200a\t]", " ", t.replace("\r", "").replace("\ufb01", "fi"))
    return re.sub("[\u2010-\u2015\u2212](?=\\d)", "-", t)


def printed(name):
    y, md = re.search(r"/sehk/(\d{4})/(\d{4})/", URL[name]).groups()
    return f"{y}-{md[:2]}-{md[2:]}"


def val(s):
    v = float(re.sub(r"[(),-]", "", s))
    return -v if s[0] in "(-" else v


def table(t, k):
    """the k-th income statement: {net, rev, np: values in print order}"""
    starts = [m for m in re.finditer(r"\n ?[1I]\. ?(?:Total )?[Oo]perating revenue((?:\s+" + NUM + r"){2,4})", t)]
    a = starts[k].start()
    body = t[a:a + 6000]
    out = {"rev": [val(x) for x in re.findall(NUM, starts[k].group(1))]}
    m = re.search(r"[Bb]rokerage((?:\s+" + NUM + r"){2,4})", body)
    out["net"] = [val(x) for x in re.findall(NUM, m.group(1))]
    m = re.search(r"(?:Attributable to:?\s*(?:\(1\) )?[Oo]wners\s+of\s+the\s+parent|(?:P|p)rofit\s+attributable\s+to\s+(?:owners|shareholders)\s+of\s+the\s+parent)"
                  r"(?:\s*\(net loss denoted\s+by “-”\))?((?:\s+(?:" + NUM + r"|[–—-])){2,4})", body)
    if m and "omprehensive income for" in body[:m.start()]:            # that would be the line after profit, not profit
        m = None
    out["np"] = [val(x) for x in re.findall(NUM, m.group(1))] if m else None
    return out


# order of the columns: a = this year, b = the year before; g = group, c = parent company
SPEC = {}                                             # filled below: name -> list of (table number, positions of (now, ago), period)
for y in range(2011, 2027):
    SPEC[f"q_{y}Q1"] = [(0, (0, 1), "Q1")]
    SPEC[f"q_{y}Q3"] = [(0, (0, 1), "Q3"), (0, (2, 3), "M9")]
SPEC["q_2012Q1"] = [(0, (0, 2), "Q1")]                # columns: group now, parent now, group ago, parent ago
SPEC["q_2013Q1"] = SPEC["q_2014Q1"] = SPEC["q_2012Q1"]
SPEC["q_2012Q3"] = SPEC["q_2013Q3"] = [(0, (0, 1), "M9"), (1, (0, 1), "Q3")]
for y in range(2023, 2027):
    SPEC[f"q_{y}Q3"] = [(0, (0, 1), "M9")]            # nine months only

# the report of October 2011 loses the digit 1 in some numbers when read as text, so its lines were typed by eye (yuan).
# 2010 still holds China Securities, sold in November 2010. Revenue and profit of nine months of 2010 are not clear: left out
OCT11 = {("net", "M9"): (2904618560.05, 5576599970.87), ("net", "Q3"): (862525047.85, 1836696334.18),
         ("rev", "M9"): (9449919982.79, None), ("rev", "Q3"): (1941723521.03, 4515735543.26),
         ("np", "M9"): (3333392815.18, None), ("np", "Q3"): (359979723.70, 1394696235.85)}


def reports():
    rows = []
    for (kind, per), v in OCT11.items():
        for yy, x, how in ((2011, v[0], "line, typed"), (2010, v[1], "year-ago column, typed")):
            if x:
                rows.append([kind, f"{yy}{per}", round(x / 1e6, 3), printed("q_2011Q3"), URL["q_2011Q3"], how])
    for n in sorted(x for x in URL if x[0] == "q" and x != "q_2011Q3"):
        if not (DATA / "docs" / f"{n}.pdf").exists():
            print("missing", n)
            continue
        t, y = text(n), int(n[2:6])
        for k, (i, j), per in SPEC[n]:
            T = table(t, k)
            if n[2:] in ("2012Q1", "2013Q1", "2014Q1"):      # the parent company has a dash here, so only two numbers are left
                T["np"] = [T["np"][0], None, T["np"][1]]
            for kind, v in T.items():
                if v is None or len(v) <= max(i, j):
                    print("CHECK", n, per, kind, v)
                    continue
                for yy, x, how in ((y, v[i], "line"), (y - 1, v[j], "year-ago column")):
                    rows.append([kind, f"{yy}{per}", round(x / 1e6, 3), printed(n), URL[n], how])
    return rows


PROFIT_ONLY = {"p_2025Q1": 6545.0, "p_2026H1": 23343.0}          # "approximately RMB6.545 billion", "RMB23.343 billion"


def flash():
    """early whole-period notices: revenue and profit in million yuan, or a profit range"""
    rows = []
    for n in sorted(x for x in URL if x[0] == "p"):
        if not (DATA / "docs" / f"{n}.pdf").exists():
            print("missing", n)
            continue
        t, per = text(n), n[2:]
        f = [re.search(p + r"((?:\s+" + NUM + r")+)", t) for p in (r"(?:Operating revenue|Revenue)",
             r"[Pp]rofits? attribut(?:able|ed)\s+to\s+(?:the\s+)?(?:owners|shareholders|equity holders)\s+of\s+(?:the\s+)?(?:parent|Company|listed company)(?: company)?")]
        got = [[val(x) for x in re.findall(NUM, m.group(1))] if m else None for m in f]
        if "-show" in sys.argv:
            print(n, printed(n), got)
        if n in PROFIT_ONLY:
            got = [None, [PROFIT_ONLY[n]]]
        for kind, v in zip(("rev", "np"), got):
            if n in PROFIT_ONLY and kind == "rev":
                continue
            if v:
                rows.append([kind, per, v[0], printed(n), URL[n], "early notice"])
            else:
                print("CHECK", n, kind)
    return rows


def notices():
    rows = []
    for n in sorted(x for x in URL if x[0] == "n"):
        if not (DATA / "docs" / f"{n}.pdf").exists():
            continue
        t = re.sub(" +", " ", text(n))
        t = t[t.lower().index("table of key") if "table of key" in t.lower() else 0:]
        t = t[:re.search(r"By order", t).start()] if re.search(r"By order", t) else t
        u = 100 if re.search(r"ten thousand|0,000", t) else 1 if re.search(r"million", t, re.I) else None
        cell = r"(-?[\d,]*\d|\([\d,]*\d\)|[-\u2013\u2014])"            # a dash alone is nil, brackets are a loss
        t = t[re.search(r"Net Assets", t).end():]
        L = [(a, *(0.0 if x in "-\u2013\u2014" else val(x) for x in v))
             for a, *v in re.findall(r"\n([^\n]*[A-Za-z)\uff09]) " + " ".join([cell] * 3) + r"(?=\s)", t)]
        head = re.match(r"\s*The Company \(as (?:the )?parent company\)", t)    # the first line is the parent company's own
        if not head or u is None or not 3 <= len(L) <= 4 or min(x[3] for x in L) <= 0:
            print("CHECK", n, u, L)
            continue
        par = L[:1]
        rows.append([n[2:], printed(n), round(par[0][1] / u, 3), round(par[0][2] / u, 3), round(sum(x[1] for x in L) / u, 3), len(L), URL[n]])
    return rows


def out(name, head, rows):
    with open(HERE / name, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(head)
        w.writerows(rows)
    print(name, len(rows))


RES = {"Q1": ("-04-28", 0), "H1": ("-08-28", 0), "Q3": ("-10-28", 0), "M9": ("-10-28", 0), "FY": ("-03-28", 1)}


def main():
    from score import RESULTS
    rows = reports() + flash()
    with open(HERE / "reports_quartr.csv", encoding="utf-8", newline="") as f:
        rows += [[r["kind"], r["period"], float(r["value"]), r["printed"], r["document"], r["how"]] for r in csv.DictReader(f)]
    have = {(r[0], r[1]): [x for x in rows if x[:2] == r[:2]] for r in rows}
    # first halves of 2012 to 2019: nine months less third quarter, both from the third-quarter report; dated to the half-year results
    for y in range(2010, 2020):
        for kind in ("net", "rev", "np"):
            m9, q3 = (have.get((kind, f"{y}{p}")) for p in ("M9", "Q3"))
            if m9 and q3 and m9[0][3] == q3[0][3]:
                d = RESULTS.get(f"{y}Q2", f"{y}-08-28")
                rows.append([kind, f"{y}H1", round(m9[0][2] - q3[0][2], 3), d, m9[0][4], f"nine months less third quarter ({m9[0][5]}, printed {m9[0][3]})"])
    # periods seen only in a later year-ago column, whose own report came out earlier: dated to the usual results day
    have = {}
    for r in rows:
        have.setdefault((r[0], r[1]), []).append(r)
    for (kind, p), v in have.items():
        if all("year-ago" in r[5] for r in v):
            r = min(v, key=lambda r: r[3])
            tail, plus = RES[p[4:]]
            q = {"Q1": "Q1", "H1": "Q2", "Q3": "Q3", "M9": "Q3", "FY": "Q4"}[p[4:]]
            own = RESULTS.get(p[:4] + q, f"{int(p[:4]) + plus}{tail}")
            if own < r[3]:
                rows.append([*r[:3], own, r[4], r[5] + "; dated to the usual results day"])
    rows.sort(key=lambda r: (r[0], r[1], r[3]))
    out("prints.csv", ["kind", "period", "value", "printed", "document", "how"], rows)
    out("notices.csv", ["month", "printed", "revenue", "net_profit", "revenue_all", "companies", "document"], notices())


if __name__ == "__main__":
    main()
