"""Live forecast of CPFL Energia's wind output (Brazil), October to December 2026, GWh. Rules: frozen_live_rule.json (28 December 2026), on top of frozen_choices.json, score.py, review.md.

  python forecast_live.py --check     rebuilds the scored test and runs seven past quarters from the raw files through the code used here; must say "0 differ"
  python forecast_live.py 2026Q4      from 7 January 2027: gets ONS's files, checks every farm, saves the forecasts once. Needs --farms
     --dry                            the same without saving (possible from 1 January)
     --farms "TEXT"                   what the search for sold, bought or new farms found (date, place, result). Every point the script stops at has to be named in it; the text is saved
     --sold "SITE=YYYY-MM-DD"         a whole site sold on this day counts to the day before (may be repeated; not tested, the test had no sale). Sites: see SITES

MAIN = counted output x (printed / counted) over October 2025 to September 2026: the formula that was tested. YEAR_AGO_RATIO = the count x the ratio of October to December 2025, which the review
likes best. PLAIN_COUNT = the count as it is. BENCHMARK = the smallest miss among all forecasts of the review without farm names: wind output per megawatt of three states x CPFL's megawatts there x a
past share; the share is half the average of the last two quarters of the same half-year, half the share a year ago moved by its change over the last four quarters. FIRST_RIVAL = the hardest of the
test itself (average of last and year-ago share). For October to December that is also the benchmark's first half: the same two quarters. All get the same files as we do, but no farm names.

THE FILES: the hourly plant file (the count, by ONS's group identifiers, and the states' totals); the farm-by-farm wind file (takes out Aventura I, and is the second look, farm by farm); ONS's table
of plants (states' megawatts, owners). Both looks come from one operator: they show a farm lost from one file, not one lost from both. So every farm must have all its half-hours.
Farm-by-farm files before October 2026 are on disk for Rio Grande do Norte only: the back-run cannot look at the 11 farms in Ceara and Rio Grande do Sul one by one; the live run does.
ONS corrects its newest days (seen in December 2026, see c_voltalia): nothing is saved before 7 January, when 31 December is a week old.
THE FIGURE: row Wind of the table 'Generated Energy'. If only the year is printed: the year less 1,947 GWh, the nine months as first printed on 16 November 2026.
Source: Operador Nacional do Sistema Eletrico (ONS), dados.ons.org.br, CC BY; added up by us."""
import argparse, contextlib, csv, datetime as dt, hashlib, io, json, pathlib, re, sys, tempfile, types, unicodedata
sys.stdout.reconfigure(encoding="utf-8"); H = pathlib.Path(__file__).resolve().parent; sys.path[:0] = [str(H), str(H.parent)]
import pandas as pd
import live_six as L, net, count as ct, score as z
PERIOD = "2026Q4"; T = z.I(PERIOD); LIVE = H / "data/live"; NOW, FIRST = LIVE / "now", LIVE / "first"          # first = copies of 28 December 2026
FIRST_DAY, GAPS_FROM, LAST_DAY = dt.date(2027, 1, 7), dt.date(2027, 1, 12), dt.date(2027, 1, 14); NINE_MONTHS = 1947
B = "https://ons-aws-prod-opendata.s3.amazonaws.com/dataset/"
URL = dict(wind=B + "restricao_coff_eolica_detail_tm/RESTRICAO_COFF_EOLICA_DETAIL_%s.parquet", hourly=B + "geracao_usina_2_ho/GERACAO_USINA-2_%s.parquet", plants=B + "capacidade-geracao/CAPACIDADE_GERACAO.csv")
# ONS's identifier: (site, group name in the farm file, {ANEEL code: farm}). 44 farms; Aventura I is another owner's and is taken out
SITE = {"CJU_RNSTC": ("Santa Clara", "Conj. Santa Clara", {"030292-9": "Santa Clara I", "030308-9": "Santa Clara II", "030293-7": "Santa Clara III", "030307-0": "Santa Clara IV", "030378-0": "Santa Clara V", "030304-6": "Santa Clara VI", "030351-8": "Eurus VI"}),
        "CJU_RNMVD": ("Morro dos Ventos", "Conj. Morro dos Ventos", {"030301-1": "Morro dos Ventos I", "030310-0": "Morro dos Ventos III", "030311-9": "Morro dos Ventos IV", "030300-3": "Morro dos Ventos VI", "030302-0": "Morro dos Ventos IX", ct.AV: "Aventura I"}),
        "CJU_RNMVT": ("Morro dos Ventos II", "Conj. Morro dos Ventos II", {"030503-0": "Eurus I", "030504-9": "Eurus III", "030889-7": "Morro dos Ventos II"}),
        "CJU_RNMAC": ("Macacos", "Conj. Macacos", {"030661-4": "Macacos", "030660-6": "Juremas", "030671-1": "Pedra Preta", "030672-0": "Costa Branca"}),
        "CJU_RNCDV": ("Campo dos Ventos", "Conj. Campo dos Ventos", {"031072-7": "Campo dos Ventos I", "030500-6": "Campo dos Ventos II", "031071-9": "Campo dos Ventos III", "031069-7": "Campo dos Ventos V"}),
        "CJU_RNBSL": ("Bloco Sul", "Conj. Bloco Sul", {"031427-7": "Santa Monica", "031425-0": "Santa Ursula", "032215-6": "Sao Domingos", "031373-4": "Sao Benedito", "031372-6": "Santo Dimas", "031412-9": "Sao Martinho"}),
        "CJU_RNGAM": ("Gameleira", "Conj. Gameleira", {"037959-0": "Costa das Dunas", "037999-9": "Farol de Touros", "038002-4": "Figueira Branca", "038006-7": "Gameleira"}),
        "CJU_CEARD": ("Aracati II", "Conj. Aracati II", {"028887-0": "Bons Ventos", "028788-1": "Canoa Quebrada", "028770-9": "Enacel"}),
        "CEUCZ": ("Icaraizinho", "", {"028699-0": "Icaraizinho"}), "CEUFM": ("Praia Formosa", "", {"028631-1": "Praia Formosa"}),
        "CJU_CECHE": ("Pedra Cheirosa", "Conj. Pedra Cheirosa", {"031736-5": "Pedra Cheirosa I", "031698-9": "Pedra Cheirosa II"}),
        "CJU_RSACA": ("Atlantica", "Conj. Atlântica", {"030457-3": "Atlantica I", "030462-0": "Atlantica II", "030461-1": "Atlantica IV", "030480-8": "Atlantica V"})}
FARMS = {c: n for _, _, f in SITE.values() for c, n in f.items()}; GROUP = {c: g for g, (_, _, f) in SITE.items() for c in f}; SITES = {s: g for g, (s, _, _) in SITE.items()}
assert set(SITE) == set(ct.OWN) and len(FARMS) == 45
fold = lambda s: unicodedata.normalize("NFKD", str(s)).encode("ascii", "ignore").decode().lower().strip()
named = lambda key, text: re.search(r"(?<!\w)" + re.escape(fold(key)) + r"(?! [ivx]+\b)(?!\w)", fold(text)) is not None          # 'Santa Clara I' is not named by 'Santa Clara II', nor 'Morro dos Ventos' by its second group
months = lambda t: [f"{t // 4}_{t % 4 * 3 + k:02d}" for k in (1, 2, 3)]
num = lambda s: pd.to_numeric(s, errors="coerce")
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
COLS = ["id_estado", "nom_conjuntousina", "nom_usina", "id_ons", "ceg", "din_instante", "val_geracaoreferencia", "val_geracaoverificada", "val_disponibilidade"]


def wind(p): d = pd.read_parquet(p); d["c"] = d.ceg.astype(str).str.extract(r"(\d{6}-\d)")[0]; d["v"] = num(d.val_geracaoverificada); d["g"] = d.c.map(GROUP); return d
def hourly(p): d = pd.read_parquet(p, columns=["din_instante", "id_estado", "nom_tipousina", "nom_usina", "id_ons", "val_geracao"]); d = d[d.nom_tipousina == "EOLIELÉTRICA"].copy(); d["v"] = num(d.val_geracao); d["o"] = d.id_ons.astype(str).str.strip(); return d
def then(t): return [ct.F / f"wind_{m}.parquet" for m in months(t)], [ct.R / f"{m}.parquet" for m in months(t)]
def now(root=NOW): return tuple([root / kind / f"{'' if kind == 'hourly' else kind + '_'}{m}.parquet" for m in months(T)] for kind in ("wind", "hourly"))


def tables(t, W, Ho, plants, sold={}):
    """The study's own count.py run on the quarter's raw files alone, laid after the test's rows of earlier quarters. Returns score.load() on the result."""
    old = z.HERE; src = (H / "count.py").read_text(encoding="utf-8"); last = "'2026_09'"
    if src.count(last) != 1: sys.exit("count.py has changed; nothing saved")
    with tempfile.TemporaryDirectory() as d:
        d = pathlib.Path(d); (d / "data").mkdir(); (d / "data/plants.csv").write_bytes(plants.read_bytes()); use = [[str(p) for p in W], [str(p) for p in Ho]]
        if sold:                                                                   # after the sale the site stays in the states' totals, but no longer counts as CPFL's
            for k, files in enumerate((W, Ho)):
                for i, p in enumerate(files):
                    x = pd.read_parquet(p); q = d / f"{'wh'[k]}{i}"; q.mkdir(); who = x.ceg.astype(str).str.extract(r"(\d{6}-\d)")[0].map(GROUP) if k == 0 else x.id_ons.astype(str).str.strip()
                    gone = pd.concat([(who == g) & (x.din_instante >= day) for g, day in sold.items()], axis=1).any(axis=1)
                    if k == 0: x = x[~gone]
                    else: x["id_ons"] = x.id_ons.astype(object).mask(gone, "SOLD")
                    x.to_parquet(q / p.name); use[k][i] = str(q / p.name)
        m = types.ModuleType("counting"); m.__file__ = str(H / "count.py"); exec(compile(src.replace(last, repr(months(t)[-1])), "count.py", "exec"), m.__dict__)
        m.H, m.glob = d, types.SimpleNamespace(glob=lambda x: use[0] if "wind_" in x else use[1])
        with contextlib.redirect_stdout(io.StringIO()): m.main()
        for f in ("counted.csv", "state.csv"):
            a, b = (list(csv.DictReader(open(x / f, encoding="utf-8"))) for x in (H, d)); b = [r for r in b if r["quarter"] == z.N(t)]
            if len(b) != 1: sys.exit("the quarter could not be counted; nothing saved")
            with open(d / f, "w", newline="", encoding="utf-8") as o: w = csv.DictWriter(o, list(a[0])); w.writeheader(); w.writerows([r for r in a if z.I(r["quarter"]) < t] + b)
        try: z.HERE = d; return z.load()
        finally: z.HERE = old


def hardest(S, R, t):
    """the review's hardest: (share of the last two quarters of the same half-year, year-ago share x its step over four quarters), each x the three states' output per megawatt x CPFL's megawatts"""
    m = lambda e, i: z.MW[e][1 if i >= z.I("2021Q4") else 0]; q = lambda i: sum(S[i]["W_" + e] / S[i]["M_" + e] * m(e, i) for e in z.MW)
    K = [i for i in sorted(R) if i < t and R[i]["free"] <= z.cutoff(t) and i in S]; h = lambda i: R[i]["total"] / q(i); half = [i for i in K if (i % 4 > 1) == (t % 4 > 1)][-2:]
    pv = [i for i in K[-4:] if i - 4 in K]; step = sum(R[i]["total"] for i in pv) / sum(q(i) * h(i - 4) for i in pv) if pv else 1
    return q(t) * sum(map(h, half)) / len(half), q(t) * h(t - 4) * step


def row(t, x):
    """every column for quarter t from the tables x = score.load(); nothing printed for t or later is used"""
    C, S, R, X = x; R = {i: r for i, r in R.items() if i < t}; X = {i: r for i, r in X.items() if i < t}
    if t - 1 not in R: sys.exit("the quarter before is not in print; nothing saved")
    o, v = z.ours(C, R, t), z.rivals(S, R, X, t); same, step = hardest(S, R, t)
    return dict(MAIN=o[z.MAIN], YEAR_AGO_RATIO=o["S1 ratio of the same quarter a year ago"], PLAIN_COUNT=o["B plain count"], BENCHMARK=(same + step) / 2, FIRST_RIVAL=v["N three states by own megawatts, mean of last and year-ago share"],
                LAST_QUARTER=v["last quarter"], YEAR_AGO=v["year ago"])


def look(t, W, Ho, sold={}, live=False, say=print):
    """Farm by farm and against the second file. Returns (half-hours missing in the worst month of the worst farm, group or state, percent; points that a person has to look at). Stops at what cannot be right."""
    worst = 0.; flags, zero = [], []
    for i, m in enumerate(months(t)):
        n = pd.Period(m.replace("_", "-")).days_in_month * 48; start = pd.Timestamp(m.replace("_", "-") + "-01"); upto = {g: min(n, max(0, int((day - start) / pd.Timedelta(minutes=30)))) for g, day in sold.items()}          # half-hours that must be there
        keep = lambda d, g: d if g not in sold else d[d.din_instante < sold[g]]
        d = wind(W[i]); d = d[d.din_instante.dt.strftime("%Y_%m") == m]; h = hourly(Ho[i]); h = h[h.din_instante.dt.strftime("%Y_%m") == m]; states = sorted(set(d.id_estado) & set(z.MW)) if not live else list(z.MW)
        own = d[d.c.isin(FARMS)].drop_duplicates(["c", "din_instante"]); full = own.groupby("c").v.count(); short = {FARMS[c]: k for c in FARMS if ct.OWN[GROUP[c]] in states and (k := upto.get(GROUP[c], n) - int(keep(own[own.c == c], GROUP[c]).v.count() if GROUP[c] in sold else full.get(c, 0))) > 0}
        worst = max([worst] + [k / n for k in short.values()]); zero.append(own.groupby(["c", own.din_instante.dt.normalize()]).v.sum().unstack(0))
        if short: say(f"{m}: half-hours missing at {len(short)} of 45 wind farms, at most {max(short.values())} ({max(short, key=short.get)})")
        for g, (site, label, codes) in SITE.items():
            k = h[h.o == g]; few = upto.get(g, n) - 2 * int(keep(k, g).v.count())
            if k.din_instante.duplicated().any(): sys.exit(f"{m}: {site} stands twice in the hourly file. Nothing saved; tell the owner")
            if few > 0: worst = max(worst, few / n); say(f"{m}: {few // 2} hours missing in the hourly file for {site}")
            if ct.OWN[g] not in states: continue
            names = set(own[own.c.isin(codes)].nom_conjuntousina.fillna("")) - {label}; fresh = set(d[d.nom_conjuntousina == label].c) - set(codes) if label else set()
            if names or fresh: sys.exit(f"{m}: the farms of the group {site} are no longer those of the test ({sorted(names) or sorted(set(d[d.c.isin(fresh)].nom_usina))}). Nothing saved; tell the owner")
            a, b = keep(own[own.g == g], g).v.sum() / 2, keep(k, g).v.sum(); gap = 100 * (a / b - 1) if b > 0 else 0 if a == b else -100
            if abs(gap) > 5: flags.append((site, f"{m}: the farm-by-farm file shows {gap:+.1f}% against the hourly file for {site}"))
        for e in states:
            s = h[(h.id_estado == e) & ~h.nom_usina.str.contains("MMGD")]; few = n - 2 * s.din_instante.nunique(); r = d[d.id_estado == e].v.sum() / 2 / s.v.sum() if len(s) else 0; nm = {"RN": "Rio Grande do Norte", "CE": "Ceara", "RS": "Rio Grande do Sul"}[e]
            if few > 0: worst = max(worst, few / n); say(f"{m}: hours missing in the total of {nm}")
            elif not .88 < r < 1.03: flags.append((nm, f"{m}: all wind farms of {nm} in the farm-by-farm file make {100 * r:.0f}% of the state's total; 91% to 97% was usual in October to December"))
    q = pd.concat(zero).groupby(level=0).sum(min_count=1)
    for c in q:
        x = keep(q[c].dropna().rename("v").rename_axis("din_instante").reset_index(), GROUP[c]).v; run = best = 0
        for y in x: run = run + 1 if y <= 0 else 0; best = max(best, run)
        if best > 3: flags.append((FARMS[c], f"{FARMS[c]} made nothing on {best} days in a row (outage, sale, or lost from both files?)"))
    return 100 * worst, flags


def plants():
    """ONS's table of plants: what is new or different since 28 December 2026 among the wind farms with CPFL as the operator's agent. The table may not show a sale (see c_voltalia)."""
    def rd(p): d = pd.read_csv(p, sep=";", dtype=str); d["c"] = d.ceg.astype(str).str.extract(r"(\d{6}-\d)")[0]; return d[d.ceg.astype(str).str.startswith("EOL") & ((d.nom_agenteoperador + d.nom_agenteproprietario).map(fold).str.contains("cpfl") | d.c.isin(FARMS))]
    def one(d): return {c: (x.nom_usina.iloc[0], (x.nom_agenteproprietario.iloc[0], x.nom_agenteoperador.iloc[0], round(float(num(x.val_potenciaefetiva).sum()), 1), int(x.dat_desativacao.notna().sum()))) for c, x in d.groupby("c")}
    a, b = one(rd(FIRST / "plants.csv")), one(rd(NOW / "plants.csv")); f = [(b[c][0], f"new wind farm run by CPFL: {b[c][0]}, {b[c][1][2]} MW, owner {b[c][1][0]}") for c in b if c not in a]
    return f + [(a[c][0], f"{a[c][0]}: owner, operator, megawatts, closed units were {a[c][1]}, now {b[c][1] if c in b else 'not in the table'}") for c in a if c not in b or a[c][1] != b[c][1]]


def collect(today):
    """One look a day at each file; a file is taken anew when ONS has changed it. A refusal is final."""
    stop, book = LIVE / "refused.txt", LIVE / "stamps.json"
    if stop.exists(): sys.exit(f"ONS refused earlier ({stop.read_text(encoding='utf-8')}): no retry. Tell the owner. Nothing saved")
    if not all(p.exists() for x in now(FIRST) for p in x) or not (FIRST / "plants.csv").exists(): sys.exit("the copies of 28 December 2026 (data/live/first) are missing: nothing to compare with. Nothing saved")
    st = json.loads(book.read_text(encoding="utf-8")) if book.exists() else {}; stamp = lambda h: next((v for k, v in h.items() if k.lower() == "last-modified"), "")

    def ask(url, dest=None):
        s, h, b = net.fetch(url, dest, head=dest is None, refresh=True)
        if s in (401, 403, 418, 429): stop.write_text(f"{today}, status {s}", encoding="utf-8"); sys.exit(f"refused by ONS ({s}): stop for good, do not retry. Nothing saved")
        if s != 200: sys.exit(f"ONS answered {s}; nothing saved, try tomorrow with the same command (last day {LAST_DAY})")
        return stamp(h)
    W, Ho = now()
    for kind, m, p in [(k, m, p) for k, x in (("hourly", Ho), ("wind", W)) for m, p in zip(months(T), x)] + [("plants", "", NOW / "plants.csv")]:
        name = p.name if kind != "hourly" else "hourly_" + p.name; have = st.get(name, {}); url = URL[kind] % m if m else URL[kind]
        if p.exists() and have.get("asked") == str(today): continue
        end = pd.Period(m.replace("_", "-")).end_time.strftime("%Y-%m-%d") if m else ""
        if p.exists() and m and have.get("to", "") >= end and ask(url) == have.get("stamp"): st[name] = have | {"asked": str(today)}; book.write_text(json.dumps(st, indent=1), encoding="utf-8"); continue
        raw = LIVE / "raw" / name; s = ask(url, raw); to = ""
        try:
            if m:
                d = pd.read_parquet(raw); to = d.din_instante.max().strftime("%Y-%m-%d"); d = d if kind == "hourly" else d[d.id_estado.isin(list(z.MW))][COLS]
                p.parent.mkdir(parents=True, exist_ok=True); d.to_parquet(p)
            else: pd.read_csv(raw, sep=";", dtype=str)[["ceg", "id_estado", "nom_usina", "nom_agenteproprietario", "nom_agenteoperador", "dat_entradaoperacao", "val_potenciaefetiva", "dat_desativacao"]]; p.write_bytes(raw.read_bytes())
        except Exception as e: sys.exit(f"{name} is not the usual table ({type(e).__name__}); look at it by eye. Nothing saved")
        raw.unlink(); st[name] = dict(stamp=s, to=to, asked=str(today)); book.write_text(json.dumps(st, indent=1), encoding="utf-8"); print(f"{name}: fetched, stamp {s}{', to ' + to if to else ''}", flush=True)
    return st


def moved():
    """change of the count, and of the three states' wind totals, on hours that were on file on 28 December 2026, percent"""
    a, b = now(FIRST), now(); s = [[0., 0.], [0., 0.]]
    for x, y in zip(a[1], b[1]):
        x, y = hourly(x), hourly(y)
        for k, f in enumerate((lambda d: d[d.o.isin(SITE)], lambda d: d[d.id_estado.isin(list(z.MW))])): j = pd.concat([f(d).groupby(["o", "nom_usina", "din_instante"] if k else ["o", "din_instante"]).v.sum() for d in (x, y)], axis=1, join="inner"); s[k] = [s[k][i] + j.iloc[:, i].sum() for i in (0, 1)]
    return [100 * (v[1] / v[0] - 1) for v in s]


def sales(args):
    """--sold "SITE=DATE" -> {ONS's identifier: first day that no longer counts}"""
    o = {}
    for a in args:
        site, _, day = a.partition("="); k = next((s for s in SITES if fold(s) == fold(site)), None)
        if not k: sys.exit(f"unknown site {site!r}. Sites: {', '.join(SITES)}. A sale of single farms is not covered: ask the owner. Nothing saved")
        try: d = dt.date.fromisoformat(day)
        except ValueError: sys.exit("give the day of the sale as YYYY-MM-DD. Nothing saved")
        if not dt.date(2026, 10, 1) <= d <= dt.date(2027, 1, 1): sys.exit("a sale outside October to December 2026 does not touch this quarter's count, or the farm list is older than thought: ask the owner. Nothing saved")
        o[SITES[k]] = pd.Timestamp(d)
    return o


def check():
    root = H.parent.parent; bad = [n for h, n in (l.split(None, 1) for l in open(H / "inputs_sha256.txt", encoding="utf-8") if len(l.split(None, 1)[0]) == 64) if sha(root / n.strip(" *\n")) != h]
    for n in bad: print("CHANGED SINCE THE TEST:", n.strip())
    O, V, R = z.build(); ts = z.COUNTED; x = z.load(); F = {t: row(t, x) for t in ts}; col = lambda k, s=ts: {t: F[t][k] for t in s}; back = flagged = 0; gaps = 0.; S1 = "S1 ratio of the same quarter a year ago"
    for t in ts[-7:]:                                                              # as on the day: the quarter's six raw files counted afresh, nothing later on file
        W, Ho = then(t); b = row(t, tables(t, W, Ho, H / "data/plants.csv")); g, f = look(t, W, Ho); gaps += g; flagged += bool(f); back += any(abs(b[k] - F[t][k]) > .01 for k in b) or abs(b["MAIN"] - O[z.MAIN][t]) > .01
        print(f"back-run {z.N(t)}: {b['MAIN']:.1f}, scored forecast {O[z.MAIN][t]:.1f} GWh", *("| " + s for _, s in f), flush=True)
    m = lambda k, how: z.miss(col(k), R, ts, how); w = lambda k, a="MAIN", s=ts: z.wins(col(a), col(k), R, s); l8 = ts[-8:]
    L.compare(dict(files_changed=len(bad), quarters=len(ts), forecasts_differ=sum(abs(F[t]["MAIN"] - O[z.MAIN][t]) + abs(F[t]["YEAR_AGO_RATIO"] - O[S1][t]) > 1e-9 for t in ts), back_run_differs=back, back_run_missing=gaps, back_run_flagged=flagged,
                   miss_a=m("MAIN", "a"), miss_b=m("MAIN", "b"), benchmark_a=m("BENCHMARK", "a"), benchmark_b=m("BENCHMARK", "b"), won=w("BENCHMARK"), won_last8=w("BENCHMARK", s=l8), first_rival_a=m("FIRST_RIVAL", "a"), first_rival_b=m("FIRST_RIVAL", "b"),
                   first_rival_won=w("FIRST_RIVAL"), first_rival_last8=w("FIRST_RIVAL", s=l8), year_ago_ratio_a=m("YEAR_AGO_RATIO", "a"),
                   year_ago_ratio_b=m("YEAR_AGO_RATIO", "b"), year_ago_ratio_won=w("BENCHMARK", "YEAR_AGO_RATIO"), plain_a=m("PLAIN_COUNT", "a"), plain_b=m("PLAIN_COUNT", "b"), main_beats_plain=w("PLAIN_COUNT"), main_beats_year_ago_ratio=w("YEAR_AGO_RATIO"),
                   nine_months=sum(R[T - i]["total"] for i in (1, 2, 3))),
              dict(files_changed=0, quarters=13, forecasts_differ=0, back_run_differs=0, back_run_missing=0, back_run_flagged=3, miss_a=1.68, miss_b=1.74, benchmark_a=3.71, benchmark_b=3.87, won=9, won_last8=5, first_rival_a=4.46, first_rival_b=4.61, first_rival_won=8,
                   first_rival_last8=5, year_ago_ratio_a=1.02, year_ago_ratio_b=1.07, year_ago_ratio_won=10, plain_a=2.99, plain_b=2.85, main_beats_plain=8, main_beats_year_ago_ratio=2, nine_months=NINE_MONTHS))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); ap.add_argument("quarter", nargs="?")
    for x in ("--check", "--dry"): ap.add_argument(x, action="store_true")
    ap.add_argument("--farms", default=""); ap.add_argument("--sold", action="append", default=[]); a = ap.parse_args()
    if a.check: return check()
    if a.quarter != PERIOD: ap.error(f"give {PERIOD}")
    today = L.dt.date.today(); L.guard(H, PERIOD, "2026-12-31", LAST_DAY.isoformat(), T in z.load()[2]); sold = sales(a.sold)
    if today < FIRST_DAY and not a.dry: sys.exit(f"nothing is saved before {FIRST_DAY}: ONS still corrects its newest days. Until then only --dry. Nothing saved")
    if not a.dry and len(a.farms) < 20: sys.exit("first look for sold, bought or new farms and say in --farms what was found, when and where. Nothing saved")
    st = collect(today); W, Ho = now(); gap, flags = look(T, W, Ho, sold, True); flags += plants()
    if gap > 0 and today < GAPS_FROM: sys.exit(f"half-hours are missing, {gap:.1f}% of a month at the worst place: try tomorrow. Nothing saved")
    if gap > 5: sys.exit(f"half-hours are missing, {gap:.1f}% of a month at the worst place, over 5%: nothing may be saved. Try again until {LAST_DAY}")
    m = moved(); print(f"change since 28 December on the same hours: the count {m[0]:+.2f}%, wind of the three states {m[1]:+.2f}%")
    if max(map(abs, m)) > 3: sys.exit("that is over 3%: perhaps misread. Nothing saved; look at the files by eye and tell the owner")
    x = tables(T, W, Ho, NOW / "plants.csv", sold)
    for e in z.MW:
        if not .97 < (g := x[1][T]["M_" + e] / x[1][T - 1]["M_" + e]) < 1.1: flags.append(("megawatts " + e, f"megawatts {e}: the state's wind megawatts in ONS's table changed by {100 * (g - 1):+.1f}% against July to September; the benchmark rests on them"))
    for k, s in flags: print("LOOK:", s, "" if named(k, a.farms) else f"<- '{k}' not named in --farms")
    if open_ := [k for k, _ in flags if not named(k, a.farms)]: sys.exit(f"{len(open_)} point(s) to look at first; name them in --farms with what was found. Nothing saved")
    r = row(T, x); out = dict(period=PERIOD, unit="GWh", worst_month_missing_pct=float(gap), sold="; ".join(a.sold) or "none", farms=a.farms, **{k: float(v) for k, v in r.items()})
    if not .5 < out["PLAIN_COUNT"] / out["YEAR_AGO"] < 1.7: sys.exit("the count is far from a year ago: perhaps misread. Nothing saved; look at the files by eye")
    if a.dry: return print("\n".join(f"{k:24} {v:.1f}" if isinstance(v, float) else f"{k:24} {v}" for k, v in out.items()), "\nDRY RUN, nothing saved")
    L.save(H, out, out["PLAIN_COUNT"], .9, 1.15)
    with open(H / "live_files.csv", "w", newline="", encoding="utf-8") as f: w = csv.writer(f); w.writerow(["file", "stamp", "days_to", "sha256"]); w.writerows([n, v["stamp"], v["to"], sha(p)] for n, v in st.items() if (p := next(NOW.rglob(n.replace("hourly_", "")), None)))


if __name__ == "__main__": main()
