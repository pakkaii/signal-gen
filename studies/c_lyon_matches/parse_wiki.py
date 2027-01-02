"""Reads the fixture boxes of the saved season pages into matches.csv (date, competition, round, venue, result)."""
import csv, html, json, re, datetime as dt, collections
def strip(x): return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", x))).strip()
def wt(x): return re.sub(r"\s+", " ", re.sub(r"\[\[(?:[^|\]]*\|)?([^\]]*)\]\]", r"\1", re.sub(r"<[^>]+>|'''", " ", x or ""))).strip()
MON = {m: i for i, m in enumerate("January February March April May June July August September October November December".split(), 1)}
def date(x):
    m = re.search(r"start date\w*\|(?:df=\w+\|)?(\d{4})\|(\d+)\|(\d+)", x, re.I)
    if m: return dt.date(*map(int, m.groups()))
    m = re.search(r"(\d{1,2}) (\w+) (\d{4})", wt(x))
    return dt.date(int(m[3]), MON[m[2]], int(m[1])) if m else None
def boxes(y):
    t = open(f"data/wiki/season_{y}.html", encoding="utf8").read(); ev = []
    for m in re.finditer(r"(?s)<h([2345])[^>]*>(.*?)</h\1>", t): ev.append((m.start(), int(m[1]), strip(m[2])))
    for m in re.finditer(r"data-mw='([^']*)'", t):
        if re.search(r"foot ?ball ?box", m[1], re.I) and '"parts"' in m[1]: ev.append((m.start(), 0, html.unescape(m[1])))
    head = {}
    for p, lev, x in sorted(ev, key=lambda e: e[0]):
        if lev: head = {l: h for l, h in head.items() if l < lev} | {lev: x}; continue
        try: j = json.loads(x)
        except Exception: print("bad json", y, x[:80]); continue
        for a in j["parts"]:
            if isinstance(a, dict) and "template" in a and re.search(r"foot ?ball ?box", a["template"]["target"]["wt"], re.I) and "style" not in a["template"]["target"]["wt"]:
                yield [head[l] for l in sorted(head)], {k.lower(): v["wt"] for k, v in a["template"]["params"].items()}
def comp(h):
    s = " / ".join(h)
    if "riendl" in s or "Champions Cup" in s: return None
    for a, b in (("Champions League", "CL"), ("Europa League", "EL"), ("Conference League", "ECL"), ("Ligue 1", "L1")):
        if a in s: return b
    return "CUP"
def rnd(h, p):
    s = (h[-1] + " " + wt(p.get("round", ""))).lower()
    for a, b in (("group stage", "GROUP"), ("league phase", "GROUP"), ("league stage", "GROUP"), ("knockout phase play", "KPO"), ("knockout play-off", "KPO"), ("round of 32", "R32"), ("round of 16", "R16"), ("quarter", "QF"), ("semi", "SF"), ("third qual", "Q3R"), ("play-off", "PO"), ("group", "GROUP"), ("final", "F")):
        if a in s: return b
    return s.strip()
if __name__ == "__main__":
    out = []
    for y in range(2012, 2027):
        c = collections.Counter(); rs = []
        for h, p in boxes(y):
            k = comp(h)
            if k is None: continue
            d = date(p.get("date", "")); home = "Lyon" in wt(p.get("team1", "")) and "Olympique Lyon" not in wt(p.get("team2", ""))
            sc = re.search(r"(\d+)\s*[–-]\s*(\d+)", wt(p.get("score", "")))
            r = ""
            if sc: a, b = (int(sc[1]), int(sc[2])) if home else (int(sc[2]), int(sc[1])); r = "W" if a > b else "D" if a == b else "L"
            row = [d, k, rnd(h, p) if k in ("CL", "EL", "ECL") else wt(p.get("round", "")), "H" if home else "A", r, (re.match(r"[\d,]+", wt(p.get("attendance", ""))) or [""])[0], wt(p.get("score", ""))]
            if "bandoned" in p.get("score", ""): continue
            if d and d > dt.date(2026, 9, 30): continue
            if d is None or not r: print("  check", y, h, row, wt(p.get("team1", "")), wt(p.get("team2", "")))
            c[k, row[3]] += 1; rs.append(row)
        ds = collections.Counter((r[0], r[1]) for r in rs); dup = [k for k, v in ds.items() if v > 1]
        print(y, {f"{a}{b}": n for (a, b), n in sorted(c.items())}, "rounds", dict(collections.Counter(r[2] for r in rs if r[1] in ("CL", "EL", "ECL"))), "dup", dup)
        out += rs
    w = csv.writer(open("matches.csv", "w", newline="", encoding="utf8")); w.writerow("date comp round venue result attendance score".split()); w.writerows(sorted(out, key=lambda r: str(r[0])))
