"""Text of the saved papers, then the coal table, notices, Yancoal's price. Writes data/tables.csv, notices.csv, yancoal.csv.
Prints checks only, no amounts (SHOW=1 prints the raw rows of what failed)."""
import csv, glob, os, pathlib, re, sys
import logging
import pdfplumber
logging.disable(logging.CRITICAL)
H = pathlib.Path(__file__).resolve().parent
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
TOK = re.compile(r"(?<![\w.,/])[-−–—]?\d[\d,]*(?:\.\d+)?(?![\w%])")
num = lambda s: float(re.sub(r"[−–—]", "-", s).replace(",", ""))


def text(p):
    t = pathlib.Path(str(p) + ".txt")
    if not t.exists():
        out = []
        with pdfplumber.open(p) as d:
            for g in d.pages:
                x = g.extract_text() or ""
                out.append(x); g.close()
                # the yearly papers are long: the coal table stands in the first 60 pages
                if len(out) >= 60:
                    break
        t.write_text("\n".join(out), encoding="utf-8")
    return t.read_text(encoding="utf-8")


V = r"(?:[-−–—]?\d[\d,]*(?:\.\d+)?|[-−–—])"


def vals(l):
    """numbers or dashes at the end of a line"""
    k = re.search(r"(?:(?<=\s)|^)(" + V + r"(?:\s+" + V + r")+)\s*$", l)
    return [0.0 if x in "-−–—" else num(x) for x in k[1].split()] if k else []


def rows(t):
    L = t.split("\n")
    W = [vals(l) for l in L]
    for i, v in enumerate(W):
        for n in (3, 2):
            v2 = v[-(2 * n + 2):]
            if len(v2) == 2 * n + 2 and v2[0] == 0 and v2[n + 1] == 0 and all(v2[1:n + 1]) and all(v2[n + 2:]) and re.search(r"(?i)traded|externally|purchased", " ".join(L[max(0, i - 2):i + 2])):
                tr = v2[1:n + 1] + v2[n + 2:]
                break
        else:
            # the two dashes on the label's line, the numbers on the next
            if re.search(r"(?i)traded\s*coal|purchased\s*coal|externally", L[i]) and re.search(r"[-−–—]\s+[-−–—]\s*$", L[i]) and i + 1 < len(L) and len(W[i + 1]) in (4, 6):
                tr = W[i + 1]; n = len(tr) // 2
            else:
                continue
        to = next((w[-(2 * n + 2):] for w in W[i + 1:i + 8] if len(w) >= 2 * n + 2 and all(w[-(2 * n + 2):])), None)
        if not to:
            continue
        aus = []
        for j in range(max(0, i - 75), i):
            if re.search(r"Yancoal(?!.*(Limited|refers|means))", L[j]):
                aus.append(next((w[-(2 * n + 2):] for w in W[j:j + 4] if len(w) >= 2 * n + 2), None))
        aus = [x for x in aus if x][-2:]
        return tr, to, aus, n
    return None


def main():
    T, bad = [], []
    for p in sorted(glob.glob(str(H / "data/docs/report_*.pdf"))):
        y, q = map(int, re.search(r"_(\d+)Q(\d)", p).groups())
        t = text(p)
        if (y, q) == (2015, 3):      # this file prints production on one line and the other columns on the next: join them
            t = re.sub(r"(?m)^(.*?)((?:[\d,]{3,}|—) (?:[\d,]{3,}|—))\n([\d,]+ [\d.,]+) ([\d,]+ [\d.,]+)$", lambda m: m[1] + m[2].split()[0] + " " + m[3] + " " + m[2].split()[1] + " " + m[4], t)
            t = re.sub(r"Externally —\n([\d,]+ [\d.,]+) ([\d,]+ [\d.,]+)\n", r"Externally - \1 - \2\n", t)
        r = rows(t)
        if not r:
            bad.append((y, q, "no table")); continue
        tr, to, aus, n = r
        for c, col in enumerate(("cur", "prev")):
            a, b = tr[n * c:n * c + n], to[(n + 1) * c:(n + 1) * (c + 1)][1:]
            inc = lambda x: (x[0] * x[1] / 1000 if n == 2 else x[2] / (1000 if x[2] > x[0] * x[1] / 30 else 1))
            for nm, x in (("traded", a), ("total", b)):
                if n == 3 and x[0] and abs(inc(x) / (x[0] * x[1] / 1000) - 1) > .005:
                    bad.append((y, q, col, nm, "income is not tonnes x price", round(inc(x) / (x[0] * x[1] / 1000), 3)))
            A = 0
            if len(aus) != 2: bad.append((y, q, col, "rows named Yancoal:", len(aus)))
            for lab, v in zip(("Australia", "International"), aus):
                if v is None:
                    bad.append((y, q, col, "no row Yancoal " + lab)) ; continue
                A += inc(v[(n + 1) * c:(n + 1) * (c + 1)][1:])
            T.append([y, q, col, b[0] - a[0], a[0], inc(b) - inc(a), inc(a), A, n == 3, to[(n + 1) * c]])
    with open(H / "data/tables.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f); w.writerow("year quarter column own_t tr_t own_inc tr_inc aus_inc income_printed made_t".split())
        w.writerows([[*r[:3], *[round(x, 3) for x in r[3:8]], *r[8:]] for r in T])
    N = []
    fix = {(int(r["year"]), int(r["quarter"])): r for r in csv.DictReader(open(H / "data/notice_fix.csv", encoding="utf-8"))}
    for p in sorted(glob.glob(str(H / "data/docs/notice_*.pdf"))):
        y, q = map(int, re.search(r"_(\d+)Q(\d)", p).groups())
        if (y, q) in fix:      # broken lines in the text of two notices, read by eye (data/notice_fix.csv)
            r = fix[(y, q)]; N.append([y, q, [float(r[k]) for k in ("total", "total_prev")], [float(r[k]) for k in ("own", "own_prev")]]); continue
        t = text(p).replace("%", " ")
        t = re.split(r"(?i)chemicals?\s*business\n|\n.*methanol|\n.{0,8}above\s*data|\n.{0,8}as\s*the\s*operational", re.split(r"(?i)unit\s*[:：]", t, maxsplit=1)[-1])[0]
        R = [v for v in map(vals, t.split("\n")) if len(v) in (3, 6) and not all(1990 < abs(x) < 2040 for x in v[:2])]
        if len(R) == 2 and re.search(r"(?i)volume\s*of\s*self", t) and not re.search(r"(?i)among", t):      # only own coal printed
            bad.append((y, q, "notice prints own coal only: traded tonnes taken from the notice before"))
            b = N[-1]; d = b[2][0] - b[3][0]
            N.append([y, q, [R[1][0] + d, R[1][1] + d], R[1][:2]]); continue
        if len(R) not in (3, 4):
            bad.append((y, q, "notice rows", [len(v) for v in R])); continue
        if len(R) == 4 and abs(R[1][0] - R[2][0] - R[3][0]) > 1.01:
            bad.append((y, q, "notice: own and traded do not add up"))
        N.append([y, q, R[1], R[2]])
    with open(H / "data/notices.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f); w.writerow("year quarter own total own_prev total_prev own_ytd total_ytd".split())
        for y, q, x, z in N:
            for v, l in ((x, "total"), (z, "own")):
                if len(v) > 2 and abs((v[0] / v[1] - 1) * 100 - v[2]) > .12: bad.append((y, q, "notice percent", l, round((v[0] / v[1] - 1) * 100 - v[2], 2)))
            w.writerow([y, q, z[0] * 10, x[0] * 10, z[1] * 10, x[1] * 10, z[3] * 10 if len(z) == 6 else "", x[3] * 10 if len(x) == 6 else ""])
    Y = []
    for p in sorted(glob.glob(str(H / "data/docs/yancoal_*.pdf"))):
        y, q = map(int, re.search(r"_(\d+)Q(\d)", p).groups())
        t = text(p); k = re.search(r"(?i)average\s*(?:realised|realized|selling|sales)", t)
        v = [num(x) for x in re.findall(r"(?<![\d.])\d{2,3}(?![\d%])", t[k.end():k.end() + 160])] if k else []
        c = re.search(r"(?<![\d.])(\d{2,3})\s+(\d{2,3})\s+[-−–—]?\s*(\d+)\s*%", t[k.end():k.end() + 160]) if k else None
        if not c or abs(abs(int(c[1]) / int(c[2]) - 1) * 100 - int(c[3])) > 1.01:
            bad.append((y, q, "Yancoal price not read", bool(k), bool(c))); continue
        Y.append([y, q, c[1], c[2]])
    for a in Y:
        for b in Y:
            if b[0] == a[0] + 1 and b[1] == a[1] and b[3] != a[2]: bad.append((a[0], a[1], "Yancoal price changed a year later"))
    with open(H / "data/yancoal.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f); w.writerow("year quarter price_aud year_before".split()); w.writerows(Y)
    print(len(Y), "Yancoal prices")
    print(len(T) // 2, "tables,", len(N), "notices; to check:", *bad, sep="\n  ")


def checks():
    """do the tables agree with each other and with the notices? shares only, no amounts"""
    rd = lambda f: list(csv.DictReader(open(H / "data" / f, encoding="utf-8")))
    T = {(int(r["year"]), int(r["quarter"]), r["column"]): r for r in rd("tables.csv")}
    F = lambda r, *k: sum(float(r[x]) for x in k)
    print("first print v year-ago column a year later (tonnes, income, own price), where over 1%:")
    for (y, q, c), r in sorted(T.items()):
        o = T.get((y + 1, q, "prev"))
        if c == "cur" and o:
            d = [F(o, *k) / F(r, *k) - 1 for k in (("own_t", "tr_t"), ("own_inc", "tr_inc"))]
            if max(map(abs, d)) > .01: print("  ", y, q, *[f"{100 * x:+.1f}%" for x in d])
    print("Australian share of own coal income:", *sorted({round(float(r["aus_inc"]) / float(r["own_inc"]), 2) for r in T.values()}))
    print("traded price / own price:", *sorted(round(F(r, "tr_inc") / F(r, "tr_t") / (F(r, "own_inc") / F(r, "own_t")), 2) for r in T.values()))
    print("quarter in the notice v papers, total and own tonnes, where over 1%:")
    for r in rd("notices.csv"):
        y, q = int(r["year"]), int(r["quarter"]); a = T.get((y, q, "cur")); b = T.get((y, q - 1, "cur"))
        g = [F(r, "total") / (F(a, "own_t", "tr_t") - (F(b, "own_t", "tr_t") if q > 1 else 0)) - 1, F(r, "own") / (F(a, "own_t") - (F(b, "own_t") if q > 1 else 0)) - 1]
        if max(map(abs, g)) > .01: print("  ", y, q, *[f"{100 * x:+.1f}%" for x in g])


if __name__ == "__main__":
    main(); checks()
