"""parse_weeks.py: reads the saved weekly comments (data/t8) -> data/weeks.csv, one row per ranked film:
page, posted, week_end (last day of the weekend), rank, title, distributor (as printed in that comment), weekend_yen, total_yen.
With --check: counts only, no amounts."""
import csv, datetime as dt, pathlib, re, sys, unicodedata
from strip import text
H = pathlib.Path(__file__).resolve().parent
sys.stdout.reconfigure(encoding="utf-8")
def key(t):
    t = unicodedata.normalize("NFKC", t).lower()
    return re.sub(r"[^0-9a-zぁ-んァ-ヶー一-龥々]", "", t.replace("−", "").replace("-", "")).replace("ー", "")
QUOTE = re.compile(r"(?:『([^『』]{1,90})』|「([^「」]{1,90})」)\s*(?:[(（]([^()（）]{1,60})[)）])?")
def protect(par): return re.sub(r"『[^『』]*』|「[^「」]*」", lambda m: m[0].replace("。", "\0"), par)      # full stops inside titles
YEN = re.compile(r"(?:(\d+(?:\.\d+)?)\s*[億憶])?\s*(?:(\d+(?:\.\d+)?)\s*万)?\s*(\d+)?\s*円")
def yen(m):
    if not (m[1] or m[2]): return None
    return round(float(m[1] or 0) * 1e8 + float(m[2] or 0) * 1e4 + float(m[3] or 0))
WEEKEND = re.compile(r"土日|週末|\d+日間|オープニング|金土日|連休")
def match(q, films):
    k = key(q)
    if len(k) < 2: return None
    for r, (t, kt) in films.items():
        if k == kt: return r
    c = [r for r, (t, kt) in films.items() if len(k) >= 3 and (k in kt or kt in k and len(kt) >= 3)]
    return c[0] if len(c) == 1 else None
def page(p):
    s = unicodedata.normalize("NFKC", text(p.read_bytes()))
    s = s.split("月を選択")[0]
    ym = p.parent.name; y = int(ym[:4])
    posted = f"{ym[:4]}-{ym[4:]}-{p.name[:2]}"
    L = s.split("\n")
    m = re.findall(r"(?:(\d{4})年)?(\d{1,2})月(\d{1,2})日(?:\([^)]*\))?\s*[-~〜–ー−]\s*(?:(\d{4})年)?(?:(\d{1,2})月)?(\d{1,2})日", s[:900])
    end = None
    if m:
        mo, d = int(m[0][4] or m[0][1]), int(m[0][5])
        for yy in (y, y - 1, y + 1):
            try: e = dt.date(yy, mo, d)
            except ValueError: continue
            if 0 <= (dt.date.fromisoformat(posted) - e).days <= 10: end = e.isoformat()
    films, last = {}, -1
    for i, l in enumerate(L):
        r = re.match(r"(\d{1,2})位\s*(\S.*)$", l)
        if r and 1 <= int(r[1]) <= 10 and int(r[1]) not in films and len(films) == int(r[1]) - 1:
            films[int(r[1])] = (r[2].strip(), key(r[2])); last = i
    out = {r: {"title": t, "dist": "", "we": None, "tot": None} for r, (t, k) in films.items()}
    for par in L[last + 1:]:
        cur = None
        for sen in protect(par).split("。"):
            ev = [(q.start(), "q", q) for q in QUOTE.finditer(sen)] + [(z.start(), "y", z) for z in YEN.finditer(sen) if yen(z)]
            prev, mode = 0, ""
            ev.sort(key=lambda e: e[0])
            for n, (pos, k, o) in enumerate(ev):
                if k == "q":
                    r = match(o[1] or o[2], films); d = (o[3] or "").strip()
                    if r:
                        if cur is None or d: cur = r
                        if d and not out[r]["dist"] and not re.search(r"^\d|監督|主演|\d年", d): out[r]["dist"] = d
                    continue
                ctx = sen[prev:pos]; v = yen(o); prev = o.end()
                f = cur
                if n + 1 < len(ev) and ev[n + 1][1] == "q" and re.match(r"(を|という|と|の)?[^、『「]{0,14}$", sen[o.end():ev[n + 1][0]]) and re.search(r"た$|る$|の$", sen[o.end():ev[n + 1][0]]):
                    f = match(ev[n + 1][2][1] or ev[n + 1][2][2], films) or cur        # "earned X yen『title』"
                at = lambda rx: max([-1] + [m.start() for m in re.finditer(rx, ctx)])
                a, b = at(r"累計|累積|通算|合計"), at(WEEKEND.pattern)
                if a > b: mode = "t"
                elif b >= 0: mode = "w"
                elif "突破" in ctx: mode = "t"
                near = ctx[max([0] + [m.start() for m in WEEKEND.finditer(ctx)]):]      # from the last "weekend / N days" on
                if not f or re.search(r"前作|ドル|(前週|先週)(の|は|末)|歴代", near): continue
                if mode == "t" and out[f]["tot"] is None: out[f]["tot"] = v
                elif mode == "w" and out[f]["we"] is None: out[f]["we"] = v
    return posted, end, out
def main():
    rows, info = [], []
    for p in sorted((H / "data" / "t8").glob("??????/*.html")):
        posted, end, o = page(p)
        info.append((p, posted, end, o))
        for r, f in sorted(o.items()):
            rows.append([p.parent.name + "/" + p.stem, posted, end or "", r, f["title"], f["dist"], f["we"] or "", f["tot"] or ""])
    csv.writer(open(H / "data" / "weeks.csv", "w", newline="", encoding="utf-8")).writerows([["page", "posted", "week_end", "rank", "title", "dist", "we", "tot"]] + rows)
    return info
if __name__ == "__main__":
    for p, posted, end, o in main():
        if "--check" in sys.argv:
            print(p.parent.name, p.stem, end, "films", len(o), "| yen at ranks", [r for r in o if o[r]["we"]], "| totals", [r for r in o if o[r]["tot"]])
            print("   ", "; ".join(f"{r} {f['title'][:16]} [{f['dist']}]{'Y' if f['we'] else ''}{'T' if f['tot'] else ''}" for r, f in o.items()))
