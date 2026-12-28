"""Builds the local input tables from papers saved by the two revenue studies (read only) and two more press pages. Prints totals only.
Gross profit = revenue less cost of sales in the quarterly table of biznesradar.pl."""
import csv, hashlib, json, pathlib, re
H = pathlib.Path(__file__).resolve().parent; P, A = H.parent / "c_polish_flats/data", H.parent / "c_archicom/data"
rd = lambda p: list(csv.DictReader(open(p, encoding="utf8")))
def wr(name, head, rows):
    with open(H / "data" / name, "w", newline="", encoding="utf8") as f: w = csv.writer(f); w.writerow(head.split(",")); w.writerows(rows)
    print(name, len(rows), "rows, sha256", hashlib.sha256((H / "data" / name).read_bytes()).hexdigest())
TAB = {"lokum": P / "fin_br/raporty-finansowe-rachunek-zyskow-i-strat_lkd_q_0.html", "atal": P / "fin_br/raporty-finansowe-rachunek-zyskow-i-strat_atal_q_0.html", "archicom": A / "fin/fin_arh_q.html"}
old = {("archicom", r["quarter"]): r for r in rd(A / "revenue.csv")} | {(r["company"], r["quarter"]): r for r in rd(P / "revenue.csv")}
M = []
for c, p in TAB.items():
    t = p.read_text(encoding="utf8"); t = t[t.find('class="report-table"'):]
    q = [x.replace("/", "") for x in re.findall(r"20\d\d/Q\d", t.split("</tr>")[0])]
    def row(f):
        r = re.search(rf'data-field="{f}".*?</tr>', t, re.S).group(0)
        v = [re.sub(r"\s+", " ", re.sub("<[^>]+>", " ", x)).strip() for x in re.findall(r'<td class="h[^"]*"[^>]*>(.*?)</td>', r, re.S)]
        assert len(v) == len(q); return [int(re.match(r"-?[\d ]+", x).group(0).replace(" ", "")) for x in v]
    d = re.findall(r"20\d\d-\d\d-\d\d", re.search(r"Data publikacji.*?</tr>", t, re.S).group(0)); assert len(d) == len(q)
    r, k, n = row("IncomeRevenues"), row("IncomeCostOfSales"), row("IncomeShareholderNetProfit")
    for i, x in enumerate(q):
        o = old[(c, x)]; assert abs(float(o["revenue"]) - r[i] / 1000) < .0015, (c, x)
        M.append([c, x, r[i] / 1000, round((r[i] - k[i]) / 1000, 3), n[i] / 1000, o["results_date"]])   # dates as proved in the revenue studies
wr("money.csv", "company,quarter,revenue,gross,net,results_date", M)
wr("counts.csv", "company,quarter,flats,all_flats,printed,kind",
   [[r["company"], r["quarter"], r["flats"], r["flats"], r["printed"], r["kind"]] for r in rd(P / "counts.csv") if r["company"] in ("lokum", "atal")]
   + [["archicom", r["quarter"], float(r["total"]) - float(r["echo"]), r["total"], r["printed"], r["kind"]] for r in rd(A / "counts.csv")])
X = json.load(open(A / "review_inputs.json", encoding="utf8")); y, sc, sh, tot, day = X["target_fix"]
T = [[r["company"], r["year"], r["kind"], r["low"], r["high"], r["printed"]] for r in rd(P / "targets.csv") if r["company"] in ("lokum", "atal")]
T += [["archicom", r["year"], "flats_all" if r["scope"] == "all" else "flats", r["low"], r["high"], r["printed"]] for r in rd(A / "targets.csv") if not (int(r["year"]) == int(y) and r["printed"] == day)]
T += [["archicom", y, "flats" if sc == "own" else "flats_all", sh * tot, sh * tot, day]]
T += json.load(open(H / "data/new_targets.json", encoding="utf8"))        # local: added targets and the companies' yearly profit forecasts, as printed
wr("targets.csv", "company,year,kind,low,high,printed", sorted(T, key=lambda r: (r[0], str(r[5]))))
wr("plans.csv", "company,quarter,low,high,printed", [["archicom", r["quarter"], r["low"], r["high"], r["printed"]] for r in rd(A / "quarter_plans.csv")])
wr("goals.csv", "company,low,high,printed", json.load(open(H / "data/new_goals.json", encoding="utf8")))
wr("sold.csv", "company,quarter,flats", [["archicom", k, v] for k, v in X["sales"].items()])
