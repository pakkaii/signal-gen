"""Reads the saved notices. --plans: writes only the plan column (plans.csv) and checks the layouts, printing no output figure.
--all: also writes output.csv and plants.csv (first-printed output of the month each notice reports)."""
import csv, pathlib, re, sys, logging, pdfplumber
logging.disable(50); sys.stdout.reconfigure(encoding="utf-8")
H = pathlib.Path(__file__).resolve().parent
num = lambda s: int(s.replace(",", ""))
N = [r for r in csv.DictReader(open(H / "notices.csv", encoding="utf-8")) if r["month"][0] != "?"]
plan, own, plants, seenplan, bad = {}, {}, [], {}, []
for r in N:
    f = H / "data/pdf" / (r["date_in_file_name"] + ".pdf")
    if not f.exists(): continue
    with pdfplumber.open(f) as p: pages = [x.extract_text() or "" for x in p.pages]
    t = "\n".join(pages); m = r["month"]; mm = int(m[5:]); fund = int(m[:4]) + (mm >= 7)
    rows = {}
    for l in t.split("\n"):
        k = re.match(r"^(\d{1,2})月 (\S+) (\S+) (.+)$", l)
        if k and re.fullmatch(r"\d{1,2}|[-–―－ー]", k[2]):
            c = k[4].split(); rows[int(k[1])] = (k[2], k[3], c)
    if mm not in rows: bad.append((m, "no row")); continue
    n, mw, c = rows[mm]; c = [x for x in c if re.fullmatch(r"[+＋▲△\-－−]?[\d,]+", x)]
    haspl = "予測発電量" in t.split("月の発")[0]
    vals = [num(x) for x in c if x[0].isdigit()]
    if haspl and len(vals) < 2: bad.append((m, "short row"))
    own[m] = (r["notice_date"], n, mw, vals[0] if haspl else "", vals[1] if haspl else vals[0], r["link"])
    if haspl:
        diff = [int(re.sub(r"[+＋,]", "", re.sub(r"[▲△－−]", "-", x))) for x in c if not x[0].isdigit()]
        if not diff or abs(vals[1] - vals[0] - diff[0]) > 2: bad.append((m, "difference column does not add up"))
        for q, (a, b, d) in rows.items():
            y = fund - 1 if q >= 7 else fund; v = [num(x) for x in d if re.fullmatch(r"[\d,]+", x)]
            if not v: bad.append((m, "no plan for", q)); continue
            key = f"{y}-{q:02d}"
            if key not in plan: plan[key] = (v[0], r["notice_date"])
            elif plan[key][0] != v[0]: seenplan.setdefault(key, []).append((r["notice_date"], v[0]))
        tot = re.search(r"^通期 \S+ \S+ ([\d,]+)", t, re.M)
        if tot and abs(num(tot[1]) - sum(num([x for x in d if re.fullmatch(r"[\d,]+", x)][0]) for a, b, d in rows.values())) > 15: bad.append((m, "year plan does not add up"))
        pl = re.findall(r"^(?:いちご)?(\S+?) ([\d.]+) ([\d,]+) ([\d,]+) \S+", t[t.find("発電所別"):].split("\n合計")[0], re.M)
        pl = [(re.sub(r"[（(]※.*?[）)]", "", x[0]), *x[1:]) for x in pl if x[0] != "合計"]   # a foot-note mark is not part of the name
        if len(pl) != int(n) or abs(sum(num(x[2]) for x in pl) - vals[0]) > 15 or abs(sum(num(x[3]) for x in pl) - vals[1]) > 15:   # each plant is rounded down
            bad.append((m, "plants", len(pl), "plan gap", sum(num(x[2]) for x in pl) - vals[0], "output gap" , "small" if abs(sum(num(x[3]) for x in pl) - vals[1]) <= 15 else "large"))
        plants += [(m, *x) for x in pl]
w = csv.writer(open(H / "data/plans.csv", "w", newline="", encoding="utf-8")); w.writerow(["month", "plan_kwh", "in_print"]); w.writerows([k, *plan[k]] for k in sorted(plan))
print("notices read", len(own), "| months with a plan", len(plan)); print("oddities:", *bad, sep="\n  "); print("plans changed later:", seenplan)
print("names", sorted({x[1] for x in plants})); print("sizes", sorted({(x[1], x[2]) for x in plants})); print("fleet", sorted({(v[1], v[2]) for v in own.values()}))
for y in range(2017, 2028): print("fund year", y, "plan", sum(plan[k][0] for k in plan if int(k[:4]) + (int(k[5:]) >= 7) == y), sum(1 for k in plan if int(k[:4]) + (int(k[5:]) >= 7) == y))
if "--all" in sys.argv:
    w = csv.writer(open(H / "data/output.csv", "w", newline="", encoding="utf-8")); w.writerow(["month", "notice_date", "plants", "mw", "plan_in_own_notice", "output_kwh", "link"]); w.writerows([m, *own[m]] for m in sorted(own))
    w = csv.writer(open(H / "data/plants.csv", "w", newline="", encoding="utf-8")); w.writerow(["month", "plant", "mw", "plan_kwh", "output_kwh"]); w.writerows((m, a, b, num(c), num(d)) for m, a, b, c, d in plants)
