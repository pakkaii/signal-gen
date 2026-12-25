"""Forward test: saves Ipiranga's quarterly net revenue forecast from the regulator's files that ../c_vibra/forecast_live.py has downloaded. Makes no web request.
Method: frozen_choices.json. Nothing here is fitted. ANP's files are used with permission reported by the project owner (25 December 2026).

    python forecast_live.py --check             # rebuilds the 22 scored quarters and the input tables; must say "0 differ"
    python forecast_live.py 2026Q4              # newest folder in ../c_vibra/data/live; saves the forecast if the last month is complete, else says what is missing
    python forecast_live.py 2026Q4 --later      # after the final file is out: writes live_later.csv, for information only
    python forecast_live.py 2026Q3 --rehearse   # dry run on the tested files, nothing saved

Appends to live_forecasts.csv; never overwrites a saved row. R$ million."""
import argparse, csv, datetime as dt, hashlib, os, pathlib, re, sys, warnings, zipfile
H = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(H))
import pandas as pd
import score
warnings.filterwarnings("ignore"); V = H.parent / "c_vibra"; WHO = dict(ipiranga="IPIRANGA", vibra="VIBRA ENERGIA|PETROBRAS DISTRIB", market="")
SAVED = {"liquidos.zip": V / "data/liquidos/liquidos.zip", "aviacao.zip": V / "data/aviacao/aviacao.zip", "mensal_brasil.xlsx": V / "data/mensal_brasil.xlsx", "precos_produtor.xls": V / "data/precos_produtor_2013.xls"}
NAME = {"Gasolina C": "petrol", "Etanol Hidratado": "ethanol", "Diesel B": "diesel", "Óleo Comb.": "fuel_oil", "QAV": "jet", "GAV": "jet"}
OUT, LATER = H / "live_forecasts.csv", H / "live_later.csv"


def volumes(liq, avi):
    """Thousand m3 by month and product for Ipiranga, Vibra and the whole market, as in make_inputs.py (2018 on)."""
    D = []
    for z in (liq, avi):
        zf = zipfile.ZipFile(z); names = [n for n in zf.namelist() if re.search(r"_Vendas_(Historico.*|Atual)\.csv$", n) and not re.search("2007|2017", n)]; assert len(names) == 2, zf.namelist()
        for n in names:
            raw = zf.open(n).read(3); d = pd.read_csv(zf.open(n), sep=";", encoding="utf-8-sig" if raw == b"\xef\xbb\xbf" else "latin1", dtype=str); d.columns = [c.strip() for c in d.columns]
            c = [c for c in d.columns if c.startswith("Quant")][0]; p = d["Nome do Produto"].map(NAME); assert p.notna().all(), set(d["Nome do Produto"][p.isna()])
            D.append(pd.DataFrame({"month": d.Ano.astype(int) * 100 + d["Mês"].astype(int), "product": p, "who": d["Agente Regulado"].fillna(""), "q": d[c].str.replace(",", ".", regex=False).astype(float)}))
    d = pd.concat(D); d = d[d.month >= 201801]; print("names taken for Ipiranga:", sorted(d.who[d.who.str.contains(WHO["ipiranga"])].unique()))
    return {k: d[d.who.str.contains(w)].groupby(["month", "product"]).q.sum().unstack().round(3) for k, w in WHO.items()}


def prices(pump, prod):
    x = pd.read_excel(pump, header=None); h = [i for i in x.index if str(x.loc[i, 1]).strip() == "PRODUTO"][0]; col = [c for c in x.columns if str(x.loc[h, c]).strip() == "PREÇO MÉDIO REVENDA"][0]
    x = x.loc[h + 1:]; x = x[x[1].notna()]; x["month"] = pd.to_datetime(x[0]).dt.strftime("%Y%m").astype(int); p = x.assign(v=x[col].astype(float)).pivot(index="month", columns=1, values="v")
    o = pd.DataFrame({"petrol": p["GASOLINA COMUM"], "ethanol": p["ETANOL HIDRATADO"], "diesel": (p["OLEO DIESEL"] + p["OLEO DIESEL S10"]) / 2}); y = pd.read_excel(prod, header=None).iloc[9:]
    for key, name in [("Querosene de Aviação - QAV", "jet"), ("Óleo Combustível A1", "fuel_oil")]:
        s = y[y[0].astype(str).str.startswith(key)]; m = (pd.to_datetime(s[1]) + pd.Timedelta(days=3)).dt.strftime("%Y%m").astype(int); o[name] = pd.to_numeric(s[8], errors="coerce").groupby(m).mean()
    return o[o.index >= 201801].round(4)


def check():
    rev, W, pr = score.load(); R = {k: float(r["value"]) for k, r in rev.items()}; n = bad = k = 0
    for l in open("out_first.txt", encoding="utf-8").read().splitlines():
        w = l.split()
        if len(w) != 14 or not re.match(r"20\d\dQ\d$", w[0]): continue
        f = score.forecast(w[0], R, W, pr); k += 1
        for c, v in zip(["FORMULA"] + score.RIV + score.SIDE, w[4:]): n += 1; bad += (v != "-") != (c in f) or v != "-" and abs(100 * (f[c] / R[w[0]] - 1) - float(v)) > .0051
    a = volumes(SAVED["liquidos.zip"], SAVED["aviacao.zip"]); p = prices(SAVED["mensal_brasil.xlsx"], SAVED["precos_produtor.xls"])
    for x, y in [(a[z], W[z]) for z in WHO] + [(p, pr)]:
        x = x.reindex(columns=y.columns); assert x.index.equals(y.index); n += x.size; bad += int(((x.fillna(0) - y.fillna(0)).abs() > 1e-3).sum().sum())
    print(f"{k} quarters and the input tables rebuilt, {n} values, {bad} differ")


def missing(q, W, pr):
    """Every month needs all four products (own, Vibra's, market) and a price; the last month must be of normal size."""
    out = []; m = score.months(q)
    for z in m:
        for name, t in [(k, W[k]) for k in WHO] + [("price", pr)]:
            gone = [c for c in score.P4 if z not in t.index or not t.loc[z].get(c, 0) > 0]
            if gone: out.append(f"{z}: no {name} figure for {', '.join(gone)}")
    if not out:
        for k in WHO:
            a, b = W[k].loc[m[2], score.P4].sum(), W[k].loc[m[:2], score.P4].sum(axis=1).mean()
            if not .75 < a / b < 1.25: out.append(f"{m[2]}: {k} litres are {a / b:.0%} of the two months before: incomplete?")
    return out


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("quarter", nargs="?"); [ap.add_argument("--" + x, action="store_true") for x in ("check", "later", "rehearse")]; a = ap.parse_args(); sys.stdout.reconfigure(encoding="utf-8")
    if a.check: return check()
    q, today = a.quarter, dt.date.today()
    if not q or not re.match(r"20\d\dQ[1-4]$", q): ap.error("give a quarter such as 2026Q4")
    rows = lambda f: list(csv.DictReader(open(f, encoding="utf-8"))) if f.exists() else []
    rev, o, op = score.load(); R = {k: float(r["value"]) for k, r in rev.items()}; have = any(r["quarter"] == q for r in rows(OUT))
    if not a.rehearse:
        if have and not a.later: sys.exit(f"{q} is already saved; nothing changed")
        if a.later and not have: sys.exit(f"{q} has no saved forecast yet")
        if a.later and any(r["quarter"] == q for r in rows(LATER)): sys.exit(f"{q} is already in live_later.csv; nothing changed")
        if q in R: sys.exit(f"{q} is already in the reported figures; nothing saved")
    l = score.q_add(q, -1)
    for z in (l, score.q_add(q, -4), score.q_add(q, -5)):
        if z not in R: sys.exit(f"{z} is not in revenue.csv; nothing saved")
    if a.rehearse: P, day = SAVED, "the tested files"
    else:
        D = sorted(d for d in (V / "data/live").glob("20??-??-??") if all((d / k).exists() for k in SAVED))
        if not D: sys.exit("no complete download in ../c_vibra/data/live; run ../c_vibra/forecast_live.py first. Nothing saved")
        day = D[-1].name; P = {k: D[-1] / k for k in SAVED}
        for k, p in P.items():
            s = hashlib.sha256(p.read_bytes()).hexdigest()
            if not any(r["day"] == day and r["file"] == k and r["sha256"] == s for r in rows(V / "live_files.csv")): sys.exit(f"{k} of {day} does not match its fingerprint in ../c_vibra/live_files.csv. Nothing saved")
    print("files downloaded on:", day); W = volumes(P["liquidos.zip"], P["aviacao.zip"]); pr = prices(P["mensal_brasil.xlsx"], P["precos_produtor.xls"])
    d = max(abs(score.volume(W[k], z) / score.volume(o[k], z) - 1) for k in WHO for z in (l, score.q_add(q, -4))); print(f"litres of last quarter and a year ago against the tested files: largest change {d:.2%}; files run to {W['market'].index.max()} (litres) and {pr.index.max()} (prices)")
    if d > .01: sys.exit("the history has changed by more than 1%: check before saving. Nothing saved")
    gone = missing(q, W, pr); Z = [score.q_add(q, -4), l, q]
    if gone: sys.exit("not complete yet, nothing saved:\n  " + "\n  ".join(gone))
    print("Ipiranga's litres, thousand m3:\n", pd.DataFrame({z: W["ipiranga"].reindex(score.months(z))[score.P4].sum() for z in Z}).round(0).to_string(), "\naverage prices, R$ a litre:\n", pd.DataFrame({z: score.price(pr, z)[score.P4].mean() for z in Z}).round(2).to_string())
    f = score.forecast(q, R, W, pr); N = dict(FORMULA="form", national_litres_price="S_market", last_quarter="S_last", year_ago="S_yearago", year_ago_growth="S_growth", diesel_price="S_diesel", last_volume_new_price="S_last_volume", c_vibra_litres="X_vibra", a_volume_only="F_volume", b_year_ago_ratio="F_yago")
    row = dict(saved_utc=dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"), quarter=q, **{n: round(float(f[c]), 1) for c, n in N.items()}, unit="R$ million", files_of=day)
    if a.rehearse: return print("REHEARSAL, nothing saved:", row)
    F = LATER if a.later else OUT; new = not F.exists()
    with open(F, "a", newline="", encoding="utf-8") as g: w = csv.DictWriter(g, list(row)); new and w.writeheader(); w.writerow(row)
    print("SAVED", F.name, row)


if __name__ == "__main__": os.chdir(H); main()
