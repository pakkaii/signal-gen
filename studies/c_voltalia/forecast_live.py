"""Live forecast of the electricity Voltalia makes in Brazil, October to December 2026, GWh. Rules: frozen_choices.json, score.py, review.md (points 3 and 8).

  python forecast_live.py --check     rebuilds the scored test and runs seven past quarters from the raw files through the code used here; must say "0 differ"
  python forecast_live.py 2026Q4      from 7 January 2027: gets ONS's files, checks every farm, saves the forecasts once. Needs --farms
     --dry                            the same without saving (possible from 1 January)
     --farms "TEXT"                   what the search for sold or new farms found (date, place, result). Every point the script stops at has to be named in it; the text is saved
     --sold "SITE=YYYY-MM-DD"         a site sold on this day counts to the day before, as the test did with Vila Acre (may be repeated). Sites: see SITES

MAIN = counted output x (printed / counted) over October 2025 to September 2026: the formula that was tested. PLAIN_COUNT = the count as it is, which the review prefers.
BENCHMARK = three quarters Rio Grande do Norte's wind output x the mean of three past shares (four quarters, last quarter, a year ago), one quarter the output a year ago (hardest in the
review). FIRST_RIVAL = half the state's wind x share of four quarters, half a year ago (hardest of the first score). LAST8_RIVAL = the state's wind and the north-east's sun x shares of four
quarters (smallest miss in the last 8 quarters). TWO_RATIOS = wind and sun each with its own ratio (side version of the test).

THE FILES: wind farm by farm; the hourly plant file (the solar farms, the state's total, and a second look at the wind farms, group by group); sun farm by farm (a second look at the solar
farms); ONS's table of plants. The two looks come from one operator: they show a farm lost from one file, not one lost from both. That is why every farm must have all its half-hours.
ONS corrects its newest days: on 18 December the hourly file showed one group 68% too high on 16 and 17 December and the sun 4% to 7% too low on the 14th to 17th; days five or more days old had not
changed by 28 December. So nothing is saved before 7 January, when 31 December is a week old.
THE FIGURE: row Brazil of Voltalia's own plants, without Helexia Brazil. If only the year is printed: the year less 2,446 GWh, the nine months as first printed on 22 October 2026.
Source: Operador Nacional do Sistema Eletrico (ONS), dados.ons.org.br, CC BY; added up by us."""
import argparse, contextlib, csv, datetime as dt, hashlib, io, json, pathlib, sys, tempfile, types, unicodedata
sys.stdout.reconfigure(encoding="utf-8"); H = pathlib.Path(__file__).resolve().parent; sys.path[:0] = [str(H), str(H.parent)]
import pandas as pd
import live_six as L, net, count as ct, score as z
PERIOD = "2026Q4"; T = z.I(PERIOD); LIVE = H / "data/live"; NOW, FIRST = LIVE / "now", LIVE / "first"          # first = copies of 28 December 2026
FIRST_DAY, GAPS_FROM, LAST_DAY = dt.date(2027, 1, 7), dt.date(2027, 1, 12), dt.date(2027, 1, 14)
B = "https://ons-aws-prod-opendata.s3.amazonaws.com/dataset/"
URL = dict(wind=B + "restricao_coff_eolica_detail_tm/RESTRICAO_COFF_EOLICA_DETAIL_%s.parquet", sun=B + "restricao_coff_fotovoltaica_detail_tm/RESTRICAO_COFF_FOTOVOLTAICA_DETAIL_%s.parquet",
           hourly=B + "geracao_usina_2_ho/GERACAO_USINA-2_%s.parquet", plants=B + "capacidade-geracao/CAPACIDADE_GERACAO.csv")
FARMS = {k: v for k, v in ct.FARMS.items() if k not in ct.SOLD}; CODE = {v: k for k, v in FARMS.items()}; SUNS = {f"Serra do Mel {n}" for n in "I II III IV V VI".split()}
SITES = {"Areia Branca": ["Carcara I", "Carcara II", "Terral"], "Gostoso": ["Carnaubas", "Reduto", "Santo Cristo", "Sao Joao"], "Vamcruz": ["Caicara I", "Caicara II", "Junco I", "Junco II"],
         "Vila Para": ["Vila Para I", "Vila Para II", "Vila Para III", "Vila Amazonas V"], "VSM1": [f"Ventos de Vila {a} {n}" for a in ("Paraiba", "Ceara") for n in ("I", "II")],
         "VSM3": ["Potiguar B 31", "Potiguar B 32", "Potiguar B 33"], "Canudos": ["Canudos I", "Canudos II"]}
GROUP = {"Conj. Canudos I": ["CJU_BACAN"], "Conj. Carnaúbas": ["CJU_RNCNB"], "Conj. Mossoró II": ["CJU_RN4EMSD"], "Conj. Serra do Mel A": ["CJU_RNSDMA", "CJU_RN5ESMA"], "Conj. Serra do Mel II A": ["CJU_RNSM2A"]}
MAIN = "MAIN count x ratio of the last four quarters"
fold = lambda s: unicodedata.normalize("NFKD", str(s)).encode("ascii", "ignore").decode().lower().strip()
months = lambda t: [f"{t // 4}_{t % 4 * 3 + k:02d}" for k in (1, 2, 3)]
num = lambda s: pd.to_numeric(s, errors="coerce")
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()


def wind(p): d = pd.read_parquet(p); d["c"] = d.ceg.astype(str).str.extract(r"(\d{6}-\d)")[0]; d["v"] = num(d.val_geracaoverificada); return d
def hourly(p): d = pd.read_parquet(p, columns=["din_instante", "id_estado", "nom_tipousina", "nom_usina", "id_ons", "val_geracao"]); d["v"] = num(d.val_geracao); return d
def then(t): return [H / f"data/farms/wind_{m}.parquet" for m in months(t)], [ct.R / f"{m}.parquet" for m in months(t)]
def now(root=NOW): return tuple([root / kind / f"{'' if kind == 'hourly' else kind + '_'}{m}.parquet" for m in months(T)] for kind in ("wind", "hourly", "sun"))


def tables(t, W, Ho, sold={}):
    """The study's own count.py run on the quarter's raw files alone, laid after the test's rows of earlier quarters. Returns score.load() on the result."""
    old = z.HERE; src = (H / "count.py").read_text(encoding="utf-8"); last = "'2026_09'"
    if src.count(last) != 2: sys.exit("count.py has changed; nothing saved")
    with tempfile.TemporaryDirectory() as d:
        d = pathlib.Path(d); use = []
        for p in W:
            if sold: x = wind(p); drop = pd.Series(False, index=x.index)
            for c, day in sold.items(): drop |= (x.c == c) & (x.din_instante >= day)
            if sold: p = d / p.name; x[~drop].drop(columns=["c", "v"]).to_parquet(p)
            use.append(str(p))
        m = types.ModuleType("counting"); m.__file__ = str(H / "count.py"); exec(compile(src.replace(last, repr(months(t)[-1])), "count.py", "exec"), m.__dict__)
        m.H, m.glob = d, types.SimpleNamespace(glob=lambda x: use if "wind_" in x else [str(p) for p in Ho])
        with contextlib.redirect_stdout(io.StringIO()): m.main()
        for f in ("counted.csv", "state.csv"):
            a, b = (list(csv.DictReader(open(x / f, encoding="utf-8"))) for x in (H, d)); b = [r for r in b if r["quarter"] == z.N(t)]
            if len(b) != 1: sys.exit("the quarter could not be counted; nothing saved")
            with open(d / f, "w", newline="", encoding="utf-8") as o: w = csv.DictWriter(o, list(a[0])); w.writeheader(); w.writerows([r for r in a if z.I(r["quarter"]) < t] + b)
        try: z.HERE = d; return z.load()
        finally: z.HERE = old


def row(t, x):
    """every column for quarter t from the tables x = score.load(); nothing printed for t or later is used"""
    C, S, R, M, X, P = x; R = {i: r for i, r in R.items() if i < t}; M = {**M, t: M.get(t, M[t - 1])}          # megawatts: used by none of the columns
    if t - 1 not in R: sys.exit("the quarter before is not in print; nothing saved")
    o, v = z.ours(C, R, t), z.rivals(S, R, M, X, P, t); share = sum(v[f"N RN wind x {k} share"] for k in ("four", "last", "year-ago")) / 3
    return dict(MAIN=o[MAIN], PLAIN_COUNT=o["B plain count"], BENCHMARK=.75 * share + .25 * v["year ago"], FIRST_RIVAL=v["N half RN wind x four share, half year ago"], LAST8_RIVAL=v["N RN wind + NE solar, four shares"],
                TWO_RATIOS=o["S1 wind and solar each with its own ratio"], LAST_QUARTER=v["last quarter"], YEAR_AGO=v["year ago"])


def look(t, W, Ho, Su=(), sold={}, say=print):
    """Farm by farm and against the second file. Returns (half-hours missing in the worst month of the worst farm or total, percent; points that a person has to look at). Stops at what cannot be right."""
    worst = 0.; flags, zero = [], []
    for i, m in enumerate(months(t)):
        n = pd.Period(m.replace("_", "-")).days_in_month * 48; d = wind(W[i]); d = d[d.din_instante.dt.strftime("%Y_%m") == m]; own = d[d.c.isin(FARMS)].drop_duplicates(["c", "din_instante"])
        h = hourly(Ho[i]); h = h[h.din_instante.dt.strftime("%Y_%m") == m]; day = own.din_instante.dt.normalize(); full = own.groupby("c").v.count().reindex(list(FARMS), fill_value=0)
        short = {FARMS[c]: int(n - k) for c, k in full.items() if k < n}; worst = max([worst] + [k / n for k in short.values()])
        if short: say(f"{m}: half-hours missing at {len(short)} of {len(FARMS)} wind farms, at most {max(short.values())} ({max(short, key=short.get)})")
        zero.append(own.groupby(["c", day]).v.sum().unstack(0)); fresh = set(own.nom_conjuntousina) - set(GROUP)
        if fresh: sys.exit(f"{m}: a farm of ours now sits in a group this script does not know: {sorted(fresh)}. Nothing saved; tell the owner")
        for g in sorted(own.nom_conjuntousina.unique()):
            k = h[h.id_ons.isin(GROUP[g])]; a, b = d[d.nom_conjuntousina == g].v.sum() / 2, k.v.sum(); gap = 100 * (a / b - 1) if b > 0 else -100; few = n - 2 * int(k.v.count()) if Su else 0          # in the live run only: in July 2025 two groups were merged in mid-month
            worst = max(worst, few / n)
            if few > 0: say(f"{m}: {few // 2} hours missing in the hourly file for the group {g[6:]}")
            if abs(gap) > 5: flags.append((g[6:], f"{m}: the wind file shows {gap:+.1f}% against the hourly file for the group {g[6:]}"))
        k = h[h.id_ons.isin(ct.SUN)]; gone = n - 2 * int(k.v.count()); worst = max(worst, gone / n)
        if gone > 0: say(f"{m}: {gone // 2} hours missing for the solar farms")
        s = h[(h.id_estado == "RN") & (h.nom_tipousina == "EOLIELÉTRICA") & ~h.nom_usina.str.contains("MMGD")]; r = d[d.id_estado == "RN"].v.sum() / 2 / s.v.sum()
        if (few := n - 2 * s.din_instante.nunique()) > 0: worst = max(worst, few / n); say(f"{m}: hours missing in the state's wind total")
        elif not .88 < r < 1.03: flags.append(("Rio Grande do Norte", f"{m}: all wind farms of Rio Grande do Norte in the wind file make {100 * r:.0f}% of the state's total; 90% to 100% is usual"))
        if Su:
            u = wind(Su[i]); u = u[u.nom_conjuntousina == "Conj. Serra do Mel C"]
            if set(u.nom_usina) != SUNS: sys.exit(f"{m}: the solar group Serra do Mel C no longer holds just Serra do Mel I to VI. Nothing saved; tell the owner")
            a = u.v.sum() / 2; f = u.groupby(["nom_usina", u.din_instante.dt.normalize()]).v.sum().unstack(0); zero.append(f); few = max(n - int(k) for k in u.groupby("nom_usina").v.count()); worst = max(worst, few / n)
            if few > 0: say(f"{m}: up to {few} half-hours missing at a solar farm in the second file")
            if abs(gap := 100 * (a / k.v.sum() - 1)) > 5: flags.append(("Serra do Mel C", f"{m}: the two files differ by {gap:+.1f}% for the solar farms"))
    q = pd.concat(zero).groupby(level=0).sum(min_count=1)
    for c in q:
        if c in sold: continue
        run = best = 0
        for x in q[c].dropna(): run = run + 1 if x <= 0 else 0; best = max(best, run)
        if best > 3: flags.append((FARMS.get(c, c), f"{FARMS.get(c, c)} made nothing on {best} days in a row (outage, sale, or lost from both files?)"))
    return 100 * worst, flags


def plants():
    """ONS's table of plants: what is new or different since 28 December 2026 among the plants Voltalia runs. It runs plants of other owners too, and the table does not show a sale."""
    def rd(p): d = pd.read_csv(p, sep=";", dtype=str); d["c"] = d.ceg.astype(str).str.extract(r"(\d{6}-\d)")[0]; return d[d.nom_agenteoperador.map(fold).str.contains("voltalia") | d.c.isin(FARMS)]
    def one(d): return {c: (x.nom_usina.iloc[0], (x.nom_agenteproprietario.iloc[0], x.nom_agenteoperador.iloc[0], round(float(num(x.val_potenciaefetiva).sum()), 1), int(x.dat_desativacao.notna().sum()))) for c, x in d.groupby("c")}
    a, b = one(rd(FIRST / "plants.csv")), one(rd(NOW / "plants.csv")); f = [(b[c][0], f"new among the plants Voltalia runs: {b[c][0]}, {b[c][1][2]} MW, owner {b[c][1][0]}") for c in b if c not in a]
    return f + [(a[c][0], f"{a[c][0]}: owner, operator, megawatts, closed units were {a[c][1]}, now {b[c][1] if c in b else 'not in the table'}") for c in a if c not in b or a[c][1] != b[c][1]]


def collect(today):
    """One look a day at each file; a file is taken anew when ONS has changed it. A refusal is final."""
    stop, book = LIVE / "refused.txt", LIVE / "stamps.json"
    if stop.exists(): sys.exit(f"ONS refused earlier ({stop.read_text(encoding='utf-8')}): no retry. Tell the owner. Nothing saved")
    if not (FIRST / "plants.csv").exists(): sys.exit("the copies of 28 December 2026 (data/live/first) are missing: nothing to compare with. Nothing saved")
    st = json.loads(book.read_text(encoding="utf-8")) if book.exists() else {}; stamp = lambda h: next((v for k, v in h.items() if k.lower() == "last-modified"), "")

    def ask(url, dest=None):
        s, h, b = net.fetch(url, dest, head=dest is None, refresh=True)
        if s in (401, 403, 418, 429): stop.write_text(f"{today}, status {s}", encoding="utf-8"); sys.exit(f"refused by ONS ({s}): stop for good, do not retry. Nothing saved")
        if s != 200: sys.exit(f"ONS answered {s}; nothing saved, try tomorrow with the same command (last day {LAST_DAY})")
        return stamp(h)
    W, Ho, Su = now()
    for kind, m, p in [(k, m, p) for k, x in (("hourly", Ho), ("wind", W), ("sun", Su)) for m, p in zip(months(T), x)] + [("plants", "", NOW / "plants.csv")]:
        name = p.name if kind != "hourly" else "hourly_" + p.name; have = st.get(name, {}); url = URL[kind] % m if m else URL[kind]
        if p.exists() and have.get("asked") == str(today): continue
        end = pd.Period(m.replace("_", "-")).end_time.strftime("%Y-%m-%d") if m else ""
        if p.exists() and m and have.get("to", "") >= end and ask(url) == have.get("stamp"): st[name] = have | {"asked": str(today)}; book.write_text(json.dumps(st, indent=1), encoding="utf-8"); continue
        raw = LIVE / "raw" / name; s = ask(url, raw); to = ""
        try:
            if m:
                d = pd.read_parquet(raw); to = d.din_instante.max().strftime("%Y-%m-%d"); d = d if kind == "hourly" else d[d.id_estado.isin(["RN", "BA"])][["id_estado", "nom_conjuntousina", "nom_usina", "id_ons", "ceg", "din_instante", "val_geracaoreferencia", "val_geracaoverificada", "val_disponibilidade"]]
                p.parent.mkdir(parents=True, exist_ok=True); d.to_parquet(p)
            else: pd.read_csv(raw, sep=";", dtype=str)[["ceg", "nom_usina", "nom_agenteproprietario", "nom_agenteoperador", "val_potenciaefetiva", "dat_desativacao"]]; p.write_bytes(raw.read_bytes())
        except Exception as e: sys.exit(f"{name} is not the usual table ({type(e).__name__}); look at it by eye. Nothing saved")
        raw.unlink(); st[name] = dict(stamp=s, to=to, asked=str(today)); book.write_text(json.dumps(st, indent=1), encoding="utf-8"); print(f"{name}: fetched, stamp {s}{', to ' + to if to else ''}", flush=True)
    return st


def moved():
    """change of the count on hours that were on file on 28 December 2026, percent"""
    a, b = now(FIRST), now(); s = [0., 0.]
    for x, y in zip(a[0], b[0]):
        x, y = (d[d.c.isin(FARMS)].drop_duplicates(["c", "din_instante"]).set_index(["c", "din_instante"]).v / 2 for d in (wind(x), wind(y))); j = pd.concat([x, y], axis=1, join="inner"); s = [s[k] + j.iloc[:, k].sum() for k in (0, 1)]
    for x, y in zip(a[1], b[1]):
        x, y = (d[d.id_ons.isin(ct.SUN)].set_index("din_instante").v for d in (hourly(x), hourly(y))); j = pd.concat([x, y], axis=1, join="inner"); s = [s[k] + j.iloc[:, k].sum() for k in (0, 1)]
    return 100 * (s[1] / s[0] - 1)


def sales(args):
    """--sold "SITE=DATE" -> {farm code: first day that no longer counts}"""
    o = {}
    for a in args:
        site, _, day = a.partition("="); k = next((s for s in SITES if fold(s) == fold(site)), None)
        if not k: sys.exit(f"unknown site {site!r}. Sites: {', '.join(SITES)}. A sale of the solar farms, or of single farms, is not covered: ask the owner. Nothing saved")
        try: d = dt.date.fromisoformat(day)
        except ValueError: sys.exit("give the day of the sale as YYYY-MM-DD. Nothing saved")
        if not dt.date(2026, 10, 1) <= d <= dt.date(2027, 1, 1): sys.exit("a sale outside October to December 2026 does not touch this quarter's count, or the farm list is older than thought: ask the owner. Nothing saved")
        o |= {CODE[f]: pd.Timestamp(d) for f in SITES[k]}
    return o


def check():
    bad = [n for h, n in (l.split(None, 1) for l in open(H / "inputs_sha256.txt", encoding="utf-8") if len(l.split(None, 1)[0]) == 64) if sha(H / n.strip(" *\n")) != h]
    for n in bad: print("CHANGED SINCE THE TEST:", n.strip())
    O, V, R = z.build(); ts = z.COUNTED; x = z.load(); F = {t: row(t, x) for t in ts}; col = lambda k, s=ts: {t: F[t][k] for t in s}; back = flagged = 0; gaps = 0.
    for t in ts[-7:]:                                                              # as on the day: the quarter's six raw files counted afresh, nothing later on file
        W, Ho = then(t); b = row(t, tables(t, W, Ho)); g, f = look(t, W, Ho); gaps += g; flagged += bool(f); back += any(abs(b[k] - F[t][k]) > .01 for k in b) or abs(b["MAIN"] - O[MAIN][t]) > .01
        print(f"back-run {z.N(t)}: {b['MAIN']:.1f}, scored forecast {O[MAIN][t]:.1f} GWh", *("| " + s for _, s in f))
    m = lambda k, how, s=ts: z.miss(col(k), R, s, how); w = lambda k, a="MAIN", s=ts: z.wins(col(a), col(k), R, s)
    L.compare(dict(files_changed=len(bad), quarters=len(ts), forecasts_differ=sum(abs(F[t]["MAIN"] - O[MAIN][t]) > 1e-9 for t in ts), back_run_differs=back, back_run_missing=gaps, back_run_flagged=flagged, miss_a=m("MAIN", "a"), miss_b=m("MAIN", "b"),
                   benchmark_a=m("BENCHMARK", "a"), benchmark_b=m("BENCHMARK", "b"), won=w("BENCHMARK"), won_last8=w("BENCHMARK", s=ts[-8:]), first_rival_a=m("FIRST_RIVAL", "a"), first_rival_b=m("FIRST_RIVAL", "b"), first_rival_won=w("FIRST_RIVAL"),
                   plain_a=m("PLAIN_COUNT", "a"), plain_b=m("PLAIN_COUNT", "b"), plain_won=w("BENCHMARK", "PLAIN_COUNT"), plain_last8=w("BENCHMARK", "PLAIN_COUNT", ts[-8:]), main_beats_plain=w("PLAIN_COUNT"), two_ratios_a=m("TWO_RATIOS", "a"),
                   last8_rival_a=m("LAST8_RIVAL", "a", ts[-8:]), last8_rival_won=w("LAST8_RIVAL", s=ts[-8:]), nine_months=sum(R[T - i]["total"] for i in (1, 2, 3))),
              dict(files_changed=0, quarters=15, forecasts_differ=0, back_run_differs=0, back_run_missing=0, back_run_flagged=2, miss_a=2.30, miss_b=2.25, benchmark_a=7.71, benchmark_b=7.73, won=12, won_last8=6, first_rival_a=8.76, first_rival_b=8.70, first_rival_won=11,
                   plain_a=2.25, plain_b=2.18, plain_won=11, plain_last8=5, main_beats_plain=6, two_ratios_a=2.22, last8_rival_a=5.71, last8_rival_won=7, nine_months=2447))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); ap.add_argument("quarter", nargs="?")
    for x in ("--check", "--dry"): ap.add_argument(x, action="store_true")
    ap.add_argument("--farms", default=""); ap.add_argument("--sold", action="append", default=[]); a = ap.parse_args()
    if a.check: return check()
    if a.quarter != PERIOD: ap.error(f"give {PERIOD}")
    today = L.dt.date.today(); L.guard(H, PERIOD, "2026-12-31", LAST_DAY.isoformat(), T in z.load()[2]); sold = sales(a.sold)
    if today < FIRST_DAY and not a.dry: sys.exit(f"nothing is saved before {FIRST_DAY}: ONS still corrects its newest days. Until then only --dry. Nothing saved")
    if not a.dry and len(a.farms) < 20: sys.exit("first look for sold or new farms and say in --farms what was found, when and where. Nothing saved")
    st = collect(today); W, Ho, Su = now(); gap, flags = look(T, W, Ho, Su, sold); flags += plants()
    if gap > 0 and today < GAPS_FROM: sys.exit(f"half-hours are missing, {gap:.1f}% of a month at the worst place: try tomorrow. Nothing saved")
    if gap > 5: sys.exit(f"half-hours are missing, {gap:.1f}% of a month at the worst place, over 5%: nothing may be saved. Try again until {LAST_DAY}")
    m = moved(); print(f"change of the count since 28 December on the same hours: {m:+.2f}%")
    if abs(m) > 3: sys.exit("that is over 3%: perhaps misread. Nothing saved; look at the files by eye and tell the owner")
    for k, s in flags: print("LOOK:", s, "" if fold(k) in fold(a.farms) else "<- not named in --farms")
    if open_ := [k for k, _ in flags if fold(k) not in fold(a.farms)]: sys.exit(f"{len(open_)} point(s) to look at first; name them in --farms with what was found. Nothing saved")
    r = row(T, tables(T, W, Ho, sold)); out = dict(period=PERIOD, unit="GWh", worst_month_missing_pct=float(gap), sold="; ".join(a.sold) or "none", farms=a.farms, **{k: float(v) for k, v in r.items()})
    if not .5 < out["PLAIN_COUNT"] / out["YEAR_AGO"] < 1.7: sys.exit("the count is far from a year ago: perhaps misread. Nothing saved; look at the files by eye")
    if a.dry: return print("\n".join(f"{k:24} {v:.1f}" if isinstance(v, float) else f"{k:24} {v}" for k, v in out.items()), "\nDRY RUN, nothing saved")
    L.save(H, out, out["PLAIN_COUNT"], .9, 1.1)
    with open(H / "live_files.csv", "w", newline="", encoding="utf-8") as f: w = csv.writer(f); w.writerow(["file", "stamp", "days_to", "sha256"]); w.writerows([n, v["stamp"], v["to"], sha(p)] for n, v in st.items() if (p := next(NOW.rglob(n.replace("hourly_", "")), None)))


if __name__ == "__main__": main()
