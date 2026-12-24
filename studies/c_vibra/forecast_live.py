"""Forward test: saves Vibra Energia's quarterly fuel revenue forecast once the quarter's last month is in the regulator's files, before its results.
Method: frozen_choices.json. Nothing here is fitted. ANP's files are used with permission reported by the project owner (25 December 2026).

    python forecast_live.py --check             # rebuilds the 31 scored quarters from the saved inputs; must say "0 differ"
    python forecast_live.py 2026Q4 --fetch      # downloads today's four files; saves the forecast if the last month is complete, else says what is missing
    python forecast_live.py 2026Q4 --later      # after the final file is out: downloads again, writes live_later.csv, for information only
    python forecast_live.py 2026Q4 --rehearse   # no request, nothing saved; a month that is missing is shown as missing

Appends to live_forecasts.csv; never overwrites a saved row. R$ million. Run without -I (imports net.py and score.py)."""
import argparse, csv, datetime as dt, hashlib, pathlib, re, sys, warnings, zipfile
import pandas as pd
H = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(H))
import net, score
warnings.filterwarnings("ignore"); net.DEFAULT_GAP = 12
B = "https://www.gov.br/anp/pt-br/"; M = B + "centrais-de-conteudo/dados-abertos/"; S = B + "assuntos/precos-e-defesa-da-concorrencia/precos/"
FILES = {"pagina.html": M + "dados-abertos-movimentacao-de-derivados-de-petroleo", "liquidos.zip": M + "arquivos/mdpg/liquidos.zip", "aviacao.zip": M + "arquivos/mdpg/aviacao.zip",
         "mensal_brasil.xlsx": S + "precos-revenda-e-de-distribuicao-combustiveis/shlp/mensal/mensal-brasil-desde-jan2013.xlsx", "precos_produtor.xls": S + "ppidp/precos-medios-ponderados-semanais-2013.xls"}
SAVED = {"liquidos.zip": "data/liquidos/liquidos.zip", "aviacao.zip": "data/aviacao/aviacao.zip", "mensal_brasil.xlsx": "data/mensal_brasil.xlsx", "precos_produtor.xls": "data/precos_produtor_2013.xls"}
NAME = {"Gasolina C": "petrol", "Etanol Hidratado": "ethanol", "Diesel B": "diesel", "Óleo Comb.": "fuel_oil", "QAV": "jet", "GAV": "jet"}
OUT, LATER = H / "live_forecasts.csv", H / "live_later.csv"


def volumes(liq, avi):
    """Own and whole-market thousand m3 by month and product, as in make_inputs.py (2018 on)."""
    D = []
    for z in (liq, avi):
        zf = zipfile.ZipFile(z); names = [n for n in zf.namelist() if re.search(r"_Vendas_(Historico.*|Atual)\.csv$", n) and not re.search("2007|2017", n)]; assert len(names) == 2, zf.namelist()
        for n in names:
            raw = zf.open(n).read(3); d = pd.read_csv(zf.open(n), sep=";", encoding="utf-8-sig" if raw == b"\xef\xbb\xbf" else "latin1", dtype=str); d.columns = [c.strip() for c in d.columns]
            c = [c for c in d.columns if c.startswith("Quant")][0]; p = d["Nome do Produto"].map(NAME); assert p.notna().all(), set(d["Nome do Produto"][p.isna()])
            D.append(pd.DataFrame({"month": d.Ano.astype(int) * 100 + d["Mês"].astype(int), "product": p, "own": d["Agente Regulado"].str.contains("VIBRA ENERGIA|PETROBRAS DISTRIB", na=False), "q": d[c].str.replace(",", ".", regex=False).astype(float)}))
    d = pd.concat(D); d = d[d.month >= 201801]; t = lambda x: x.groupby(["month", "product"]).q.sum().unstack().round(3)
    return t(d[d.own]), t(d)


def prices(pump, prod):
    x = pd.read_excel(pump, header=None); h = [i for i in x.index if str(x.loc[i, 1]).strip() == "PRODUTO"][0]; col = [c for c in x.columns if str(x.loc[h, c]).strip() == "PREÇO MÉDIO REVENDA"][0]
    x = x.loc[h + 1:]; x = x[x[1].notna()]; x["month"] = pd.to_datetime(x[0]).dt.strftime("%Y%m").astype(int); p = x.assign(v=x[col].astype(float)).pivot(index="month", columns=1, values="v")
    o = pd.DataFrame({"petrol": p["GASOLINA COMUM"], "ethanol": p["ETANOL HIDRATADO"], "diesel": (p["OLEO DIESEL"] + p["OLEO DIESEL S10"]) / 2}); y = pd.read_excel(prod, header=None).iloc[9:]
    for key, name in [("Querosene de Aviação - QAV", "jet"), ("Óleo Combustível A1", "fuel_oil")]:
        s = y[y[0].astype(str).str.startswith(key)]; m = (pd.to_datetime(s[1]) + pd.Timedelta(days=3)).dt.strftime("%Y%m").astype(int); o[name] = pd.to_numeric(s[8], errors="coerce").groupby(m).mean()
    return o[o.index >= 201801].round(4)


def check():
    rev, own, mkt, pr = score.load(); R = {k: float(r["value"]) for k, r in rev.items()}; n = bad = q_n = 0; T = open("out_first.txt", encoding="utf-8").read().splitlines()
    for l in T:
        w = l.split()
        if len(w) != 13 or not re.match(r"20\d\dQ\d$", w[0]): continue
        f = score.forecast(w[0], R, own, mkt, pr); q_n += 1
        for c, v in zip(["FORMULA"] + score.RIV + ["a_volume_only", "b_year_ago_ratio", "c_whole_market"], w[4:]):
            n += 1; bad += (v != "-") != (c in f) or v != "-" and abs(100 * (f[c] / R[w[0]] - 1) - float(v)) > .0051
    a, b = volumes(H / SAVED["liquidos.zip"], H / SAVED["aviacao.zip"]); p = prices(H / SAVED["mensal_brasil.xlsx"], H / SAVED["precos_produtor.xls"])
    for x, y in ((a, own), (b, mkt), (p, pr)):
        y = y[x.columns]; assert x.index.equals(y.index); n += x.size; bad += int(((x.fillna(0) - y.fillna(0)).abs() > 1e-3).sum().sum())
    print(f"{q_n} quarters and the input tables rebuilt, {n} values, {bad} differ")


def missing(q, own, mkt, pr):
    """What stops a forecast: every month of the quarter needs all five products, own and market, and a price; the last month must be of normal size."""
    out = []; m = score.months(q)
    for z in m:
        for name, t in (("own litres", own), ("market litres", mkt), ("price", pr)):
            gone = [c for c in score.P5 if z not in t.index or not t.loc[z].get(c, 0) > 0]
            if gone: out.append(f"{z}: no {name} for {', '.join(gone)}")
    if not out:
        for name, t in (("own", own), ("market", mkt)):
            a, b = t.loc[m[2]].sum(), t.loc[m[:2]].sum(axis=1).mean()
            if not .75 < a / b < 1.25: out.append(f"{m[2]}: {name} litres are {a / b:.0%} of the two months before: incomplete?")
    return out


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("quarter", nargs="?"); [ap.add_argument("--" + x, action="store_true") for x in ("check", "fetch", "later", "rehearse")]; a = ap.parse_args(); sys.stdout.reconfigure(encoding="utf-8")
    if a.check: return check()
    q, today = a.quarter, dt.date.today()
    if not q or not re.match(r"20\d\dQ[1-4]$", q) or a.fetch + a.later + a.rehearse != 1: ap.error("give a quarter and one of --fetch, --later, --rehearse")
    rows = lambda f: list(csv.DictReader(open(f, encoding="utf-8"))) if f.exists() else []
    rev = {r["period"]: r for r in rows(H / "revenue.csv")}; R = {k: float(r["value"]) for k, r in rev.items()}; have = any(r["quarter"] == q for r in rows(OUT))
    if a.fetch and have: sys.exit(f"{q} is already saved; nothing changed")
    if a.later and not have: sys.exit(f"{q} has no saved forecast yet; use --fetch")
    if not a.rehearse and q in R: sys.exit(f"{q} is already in the reported figures; nothing saved")
    for l in (score.q_add(q, -1), score.q_add(q, -4), score.q_add(q, -5)):
        if l not in R: sys.exit(f"{l} is not in revenue.csv; nothing saved")
    if a.rehearse: P = {k: H / v for k, v in SAVED.items()}
    else:
        D = H / "data" / "live" / today.isoformat(); P = {k: D / k for k in FILES}
        for k, u in FILES.items():
            s, h, b = net.fetch(u, P[k])
            if s != 200 or not b: sys.exit(f"{u} answered {s}: stop, do not retry. Nothing saved")
        t = re.sub(r"<[^>]+>", " ", P["pagina.html"].read_text(encoding="utf-8", errors="replace")); print("update dates printed on the page:", sorted(set(re.findall(r"[Aa]tualizad\w+ em:?\s*(\d\d/\d\d/\d{4})", re.sub(r"\s+", " ", t)))))
        W = [x.strip() for x in re.split(r"(?<=[.!?])\s", re.sub(r"\s+", " ", t)) if re.search(r"inconsist|erros? n|ser[ãa]o (atualizad|corrigid)|instabilidade", x, re.I)]; print("WARNING ON THE PAGE, report it with the forecast:" if W else "no warning about the data on the page", *[x[-400:] for x in W[:3]], sep="\n  ")
        with open(H / "live_files.csv", "a", newline="", encoding="utf-8") as g:
            w = csv.writer(g); g.tell() == 0 and w.writerow(["day", "file", "bytes", "sha256"]); [w.writerow([today, k, p.stat().st_size, hashlib.sha256(p.read_bytes()).hexdigest()]) for k, p in P.items()]
    own, mkt = volumes(P["liquidos.zip"], P["aviacao.zip"]); pr = prices(P["mensal_brasil.xlsx"], P["precos_produtor.xls"]); o, k, x = score.load()[1:]
    l = score.q_add(q, -1); d = max(abs(score.volume(own, z) / score.volume(o, z) - 1) for z in (l, score.q_add(q, -4))); print(f"litres of last quarter and a year ago against the tested files: largest change {d:.2%}; files now run to {own.index.max()} (litres) and {pr.index.max()} (prices)")
    if d > .01: sys.exit("the history has changed by more than 1%: check before saving. Nothing saved")
    gone = missing(q, own, mkt, pr); Z = [score.q_add(q, -4), l, q]
    if gone: sys.exit("not complete yet, nothing saved:\n  " + "\n  ".join(gone))
    print("own litres, thousand m3:\n", pd.DataFrame({z: own.reindex(score.months(z)).sum() for z in Z}).round(0).to_string(), "\naverage prices, R$ a litre:\n", pd.DataFrame({z: score.price(pr, z).mean() for z in Z}).round(2).to_string())
    f = score.forecast(q, R, own, mkt, pr); N = dict(FORMULA="form", last_quarter="S_last", year_ago="S_yearago", year_ago_growth="S_growth", diesel_price="S_diesel", last_volume_new_price="S_last_volume", c_whole_market="X_market", a_volume_only="F_volume", b_year_ago_ratio="F_yago")
    row = dict(saved_utc=dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"), quarter=q, **{n: round(float(f[c]), 1) for c, n in N.items()}, unit="R$ million", last_month_own_m3=round(float(own.loc[score.months(q)[2]].sum()), 1))
    if a.rehearse: return print("REHEARSAL, nothing saved:", row)
    F = LATER if a.later else OUT; new = not F.exists()
    with open(F, "a", newline="", encoding="utf-8") as g: w = csv.DictWriter(g, list(row)); new and w.writeheader(); w.writerow(row)
    print("SAVED", F.name, row)


if __name__ == "__main__":
    import os; os.chdir(H); main()
