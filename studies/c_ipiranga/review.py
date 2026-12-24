"""Independent rescoring of Ipiranga, written from the words of frozen_choices.json. score.py, make_inputs.py and extra.py are not imported.
Reads revenue.csv, volumes.csv, prices.csv, review_national.csv and ../c_vibra's committed tables. out_first.txt is read only to compare.
If ../c_vibra/data holds the raw files, the litres are rebuilt from them. Run with -I -X utf8."""
import csv, datetime as dt, hashlib, os, re, zipfile
from collections import defaultdict
from statistics import mean
Q = lambda i: f"{i // 4}Q{i % 4 + 1}"; N = lambda q: int(q[:4]) * 4 + int(q[5]) - 1
span = lambda a, z: [Q(i) for i in range(N(a), N(z) + 1)]
mm = lambda i: [(i // 4) * 100 + (i % 4) * 3 + k for k in (1, 2, 3)]
rows = lambda p: list(csv.DictReader(open(p, encoding="utf-8")))
F4 = ["petrol", "ethanol", "diesel", "fuel_oil"]; F5 = F4 + ["jet"]
P = {int(r["month"]): {k: float(r[k]) if r[k] else None for k in F5} for r in rows("prices.csv")}
VOL = {w: defaultdict(float) for w in ("ipiranga", "vibra", "market")}
for r in rows("volumes.csv"):
    for w in VOL: VOL[w][int(r["month"]), r["product"]] = float(r[w])
rv = rows("revenue.csv"); R = {N(r["period"]): float(r["value"]) for r in rv}; DATE = {r["period"]: r["release_date"] for r in rv}
RV = {N(r["period"]): float(r["value"]) for r in rows("../c_vibra/revenue.csv")}; DV = {r["period"]: r["release_date"] for r in rows("../c_vibra/revenue.csv")}
def pr(i):      # month prices of a quarter; a missing month takes the mean of the months present
    out = [dict(P.get(m, {})) for m in mm(i)]
    for k in F5:
        have = [o[k] for o in out if o.get(k) is not None]
        for o in out:
            if o.get(k) is None: o[k] = mean(have)
    return out
def B(w, i, prods=F4, n=3, cut=0, vol=None):
    v = vol or VOL[w]; p = pr(i); return sum(v[m, k] * (p[j][k] - (cut if k in F4[:3] else 0)) for j, m in enumerate(mm(i)[:n]) for k in prods)
def vq(w, i, k): return sum(VOL[w][m, k] for m in mm(i))
def fc(i, R, own, ps, **o):
    L, Y, X = R[i - 1], R.get(i - 4), R.get(i - 5); a = lambda z, k: mean(p[k] for p in pr(z)); g = lambda w, s, z: B(w, s, ps) / B(w, z, ps)
    f = {"FORMULA": L * B(own, i, **{"prods": ps, **o}) / B(own, i - 1, **{"prods": ps, **o}), "last_quarter": L, "diesel_price": L * a(i, "diesel") / a(i - 1, "diesel"),
         "last_volume_new_price": L * sum(vq(own, i - 1, k) * a(i, k) for k in ps) / sum(vq(own, i - 1, k) * a(i - 1, k) for k in ps),
         "national_litres_price": L * g("market", i, i - 1), "a_volume_only": L * sum(vq(own, i, k) for k in ps) / sum(vq(own, i - 1, k) for k in ps), "c_vibra_litres": L * g("vibra", i, i - 1), "x_ipiranga_litres": L * g("ipiranga", i, i - 1)}
    if Y: f["year_ago"] = Y; f["x_year_ago_national"] = Y * g("market", i, i - 4)
    if Y and X: f["year_ago_growth"] = Y * L / X; f["b_year_ago_ratio"] = Y * g(own, i, i - 4) * (L / X) / g(own, i - 1, i - 5)
    return {k: 100 * (x / R[i] - 1) for k, x in f.items()}
S5 = ["last_quarter", "year_ago", "year_ago_growth", "diesel_price", "last_volume_new_price"]; S6 = S5 + ["national_litres_price"]
ALL = span("2021Q2", "2026Q3"); A = span("2024Q1", "2026Q3"); C = span("2021Q2", "2023Q4"); W2 = ["2025Q4", "2026Q1"]; W3 = W2 + ["2026Q2"]; less = lambda qs, x: [q for q in qs if q not in x]
E = {q: fc(N(q), R, "ipiranga", F4) for q in ALL}; EV = {q: fc(N(q), RV, "vibra", F5) for q in A}
ab = lambda e, qs, k: mean(abs(e[q][k]) for q in qs)
def show(n, qs, h=None, who="FORMULA", e=None, riv=S6):
    e = e or E; h = h or min(riv, key=lambda k: ab(e, qs, k)); w = sum(abs(e[q][who]) < abs(e[q][h]) for q in qs)
    print(f"  {n}: {who} v {h}: won {w} of {len(qs)}, miss {ab(e, qs, who):.2f} v {ab(e, qs, h):.2f}"); return h, w, len(qs), round(ab(e, qs, who) + 1e-9, 2), round(ab(e, qs, h) + 1e-9, 2)
def corr(a, b): x, y = mean(a), mean(b); return sum((p - x) * (q - y) for p, q in zip(a, b)) / (sum((p - x) ** 2 for p in a) * sum((q - y) ** 2 for q in b)) ** .5
if __name__ == "__main__":
    print("== 1. Against out_first.txt"); T = open("out_first.txt", encoding="utf-8").read(); n = bad = 0
    def same(what, a, b, tol=.0051):
        global n, bad; n += 1
        if (abs(a - b) > tol) if isinstance(a, (int, float)) else a != b: bad += 1; print("  DIFFERS", what, a, b)
    col = ["FORMULA"] + S5[:1] + ["year_ago", "year_ago_growth", "diesel_price", "last_volume_new_price", "national_litres_price", "a_volume_only", "b_year_ago_ratio", "c_vibra_litres"]
    for ln in re.findall(r"^20\d\dQ\d .*$", T, re.M):
        w = ln.split(); q = w[0]; i = N(q); m = mm(i)[2]; y, k = divmod(m, 100); fd = dt.date(y + k // 12, k % 12 + 1, 25)
        same(q + " figure", float(w[1]), R[i]); same(q + " date", w[2], DATE[q]); same(q + " lead", int(w[3]), (dt.date.fromisoformat(w[2]) - fd).days)
        for c, x in zip(col, w[4:]): same(q + " " + c, float(x), E[q][c])
    def alt(**o): return {q: {**E[q], "FORMULA": fc(N(q), R, "ipiranga", F4, **o)["FORMULA"]} for q in A}
    R2 = dict(R); R2[N("2023Q4")] = 30652.; ER = {q: fc(N(q), R2, "ipiranga", F4) for q in A}; seen = ["2025Q3", "2026Q1", "2026Q2", "2026Q3"]
    J = [("A counted, 1Q24-3Q26", A, {}), ("last 8", A[-8:], {}), ("A without figures seen before", less(A, seen), {}), ("A without the two quarters under", less(A, W2), {}), ("C 2021-2023", C, {}), ("all", ALL, {}), ("last 8 against the rival", A[-8:], {"h": "national_litres_price"}),
         ("last month of both quarters missing", A, {"e": alt(n=2)}), ("fuel oil left out", A, {"e": alt(prods=F4[:3])}), ("pump prices less R$0.60", A, {"e": alt(cut=.6)}), ("4Q23 as printed again", A, {"e": ER})] + [("without " + q, less(A, [q]), {}) for q in A] \
        + [("A", A, {"h": k}) for k in S6] + [("A", A, {"who": s, "h": "national_litres_price"}) for s in ("a_volume_only", "b_year_ago_ratio", "c_vibra_litres")]
    for nm, qs, o in J:
        g = show(nm, qs, **o); m = re.search("^" + re.escape(nm) + r"[^\n]*?" + re.escape(o.get("who", "FORMULA")) + " v " + g[0] + r": won (\d+) of (\d+) \(\d+%\), miss ([\d.]+) v ([\d.]+)", T, re.M)
        if not m: bad += 1; print("  NOT FOUND", nm, g); continue
        for a, b in zip(map(float, m.groups()), g[1:]): same(nm, a, float(b), .0101)
    for nm, qs in [("A counted", A), ("last 8", A[-8:]), ("A without figures", less(A, seen)), ("A without the two", less(A, W2)), ("C 2021", C), ("all:", ALL)]:
        ln = re.search("^" + re.escape(nm) + r"[^\n]*\n(?:[^\n]*rivals only[^\n]*)\n +average miss: ([^\n]*)", T, re.M).group(1)
        for x in ln.split(", "): k, v = x.rsplit(" ", 1); same(nm + " mean " + k, float(v), ab(E, qs, k))
    ig = [R[N(q)] / R[N(q) - 1] - 1 for q in A]; vg = [RV[N(q)] / RV[N(q) - 1] - 1 for q in A]; c1, c2 = corr(vg, ig), corr([EV[q]["FORMULA"] for q in A], [E[q]["FORMULA"] for q in A])
    m = re.search(r"growth of the two ([\d.-]+); formula misses ([\d.-]+);", T); same("corr growth", float(m[1]), c1); same("corr misses", float(m[2]), c2)
    for q, x in re.findall(r"'(20\d\dQ\d)': (-?[\d.]+)", T): same("Vibra " + q, float(x), EV[q]["FORMULA"])
    d11 = sum((E[q]["FORMULA"] - E[q]["last_quarter"] > 0) == (R[N(q)] > R[N(q) - 1]) for q in A); same("direction", 11, d11); same("signed", -.41, mean(E[q]["FORMULA"] for q in A))
    for k in ("a_volume_only", "c_vibra_litres"): same("direct " + k, int(re.search("formula against " + k + r" directly: won (\d+)", T)[1]), sum(abs(E[q]["FORMULA"]) < abs(E[q][k]) for q in A))
    print(" ", n, "numbers compared; differences:", bad)
    print("== 2. Litres rebuilt from the raw files"); D = "../c_vibra/data/liquidos/liquidos.zip"
    if os.path.exists(D):
        print("  liquidos.zip sha256", hashlib.sha256(open(D, "rb").read()).hexdigest()[:16]); z = zipfile.ZipFile(D); got = {w: defaultdict(float) for w in VOL}; names = defaultdict(set)
        NM = {"Gasolina C": "petrol", "Etanol Hidratado": "ethanol", "Diesel B": "diesel", "Óleo Comb.": "fuel_oil"}
        for f in ("Liquidos_Vendas_Historico_2018_a_2023.csv", "Liquidos_Vendas_Atual.csv"):
            raw = z.read(f); L = raw.decode("utf-8-sig" if raw[:3] == b"\xef\xbb\xbf" else "latin1").splitlines(); h = [c.strip().strip(chr(34)) for c in L[0].split(";")]; ia, im, ig_, ip, iq = (next(j for j, c in enumerate(h) if c.startswith(s)) for s in ("Ano", "Mês", "Agente", "Nome do Prod", "Quant"))
            for r in csv.reader(L[1:], delimiter=";"):
                k = (int(r[ia]) * 100 + int(r[im]), NM[r[ip]]); v = float(r[iq].replace(",", ".")); a = r[ig_].strip().replace("Ó", "O"); got["market"][k] += v
                if "IPIRANGA" in a: names[a].add(k[0] // 100)
                if a == "IPIRANGA PRODUTOS DE PETROLEO S.A": got["ipiranga"][k] += v
                if a == "VIBRA ENERGIA S.A": got["vibra"][k] += v
        for w in VOL: ks = [k for k in VOL[w] if k[1] != "jet"]; print(f"  {w}: {len(ks)} month-products, largest difference {max(abs(got[w][k] - VOL[w][k]) for k in ks):.4f} thousand m3")
        print("  names with IPIRANGA:", {a: (min(y), max(y)) for a, y in names.items()})
    print("== 3. The regulator's warning (litres from October 2025). Both studies")
    print("  days with the warning possibly standing: after the copy of 23 March, by 7 May 2026, gone by 3 August. The 25 July 2026 forecast also divides by January-March litres.")
    for nm, e in (("IPIRANGA", E), ("VIBRA", EV)):
        for riv, t in ((S5, "five simple rivals"), (S6, "with national litres x prices as a rival")):
            print(" " + nm + ", " + t); h = show("all eleven", A, e=e, riv=riv)[0]; show("without the two", less(A, W2), e=e, riv=riv); show("without the three", less(A, W3), e=e, riv=riv); show("without the two, rival fixed on eleven", less(A, W2), h=h, e=e); show("last 8 without the two", less(A[-8:], W2), e=e, riv=riv)
        five = ["2025Q1", "2025Q2", "2025Q3", "2026Q2", "2026Q3"]; show("dated page and clean file, five simple rivals", five, e=e, riv=S5)
        show("dated by-distributor page, clean file only (1Q25 2Q25 3Q25 2Q26 3Q26)", five, e=e); w = sum(abs(e[q]["FORMULA"]) < abs(e[q]["national_litres_price"]) for q in A); lost = sum(abs(e[q]["FORMULA"]) < abs(e[q]["national_litres_price"]) for q in W2)
        print(f"  {nm}: if both warned quarters had been lost: {w - lost} of 11 against national litres x prices")
    print(" how wrong could Ipiranga's litres for the quarter have been (all months and products alike) and the formula still beat the national rival?")
    for q in W2:
        f, r = 1 + E[q]["FORMULA"] / 100, abs(E[q]["national_litres_price"]) / 100; print(f"  {q}: from {100 * ((1 - r) / f - 1):+.1f}% to {100 * ((1 + r) / f - 1):+.1f}%")
    print(" today's file, national litres, against the regulator's monthly papers made before results (thousand m3)")
    for r in rows("review_national.csv"): m = int(r["month"]); print(f"  {m} paper of {r['paper_made']}: " + ", ".join(f"{k} {float(r[k]):.0f} v {VOL['market'][m, k]:.0f} ({100 * (VOL['market'][m, k] / float(r[k]) - 1):+.2f}%)" for k in F4[:3]))
    print(" today's file, Ipiranga, against the volumes it printed (diesel; petrol + ethanol), thousand m3")
    CO = {"2023Q4": (3162, 2851), "2024Q1": (2750, 2745), "2024Q2": (3016, 2727), "2024Q3": (3283, 2735), "2024Q4": (2974, 2941), "2025Q1": (2775, 2699), "2025Q2": (2925, 2700), "2025Q3": (3284, 2770), "2025Q4": (3162, 3171), "2026Q1": (3026, 2890), "2026Q2": (3208, 2868), "2026Q3": (3580, 3054)}
    for q, (a, b) in CO.items(): x, y = vq("ipiranga", N(q), "diesel"), vq("ipiranga", N(q), "petrol") + vq("ipiranga", N(q), "ethanol"); print(f"  {q}: diesel {x:.0f} v {a} ({100 * (x / a - 1):+.1f}%), petrol + ethanol {y:.0f} v {b} ({100 * (y / b - 1):+.1f}%)")
    print("== 4. Timing: days from the date shown to results"); ti = {r["quarter"]: r for r in rows("timing.csv")}
    for q in A:
        t = ti[q]; d = dt.date.fromisoformat(DATE[q]); b, nl = t["by_distributor_page_dated"], t["national_litres_dated"]; print(f"  {q} results {d} (Vibra {DV[q]}) assumed {(d - dt.date.fromisoformat(t['forecast_date'])).days} | by-distributor {b or '-'} {(d - dt.date.fromisoformat(b)).days if b else ''} | national {nl or '-'} {(d - dt.date.fromisoformat(nl)).days if nl else ''}")
    show("seven with a dated by-distributor page", A[4:]); show("2024", A[:4])
    print("== 5. Separate from Vibra?"); V_ = "c_vibra_litres"; AB = lambda q, k: abs(E[q][k])
    for nm, qs in (("counted", A), ("2021-2023", C), ("all 22", ALL)): show("Ipiranga's own litres against Vibra's, " + nm, qs, h=V_); show("Vibra's litres against national, " + nm, qs, who=V_, h="national_litres_price")
    show("the other way round: Vibra's revenue from Ipiranga's litres (Vibra's five products, Ipiranga has no jet)", A, h="x_ipiranga_litres", e=EV)
    print("  correlations: revenue growth %.2f | formula misses %.2f | national rival's misses %.2f | gain over the national rival %.2f" % (c1, c2, corr([EV[q]["national_litres_price"] for q in A], [E[q]["national_litres_price"] for q in A]), corr([abs(EV[q]["national_litres_price"]) - abs(EV[q]["FORMULA"]) for q in A], [AB(q, "national_litres_price") - AB(q, "FORMULA") for q in A])))
    sh = lambda w, i: B(w, i) / B("market", i); print("  change in share of national value, Ipiranga v Vibra: correlation %.2f" % corr([sh("ipiranga", N(q)) / sh("ipiranga", N(q) - 1) for q in A], [sh("vibra", N(q)) / sh("vibra", N(q) - 1) for q in A]))
    print("  both won in", sum(abs(EV[q]["FORMULA"]) < abs(EV[q]["national_litres_price"]) and AB(q, "FORMULA") < AB(q, "national_litres_price") for q in A), "of 11 against national litres x prices")
    print("== 6. Rivals the study did not name"); 
    for q in A: E[q]["x_vibra_result"] = 100 * (R[N(q) - 1] * RV[N(q)] / RV[N(q) - 1] / R[N(q)] - 1); E[q]["x_mean_own_and_vibra"] = (E[q]["FORMULA"] + E[q][V_]) / 2
    show("Vibra's just printed revenue growth (too late for the 25th; out before Ultrapar in 7 of 11)", A, h="x_vibra_result"); show("year ago x growth in national litres x prices", A, h="x_year_ago_national"); show("average of the forecasts from both companies' litres", A, h="x_mean_own_and_vibra")
    print("  days Vibra reported before Ultrapar:", {q: (dt.date.fromisoformat(DATE[q]) - dt.date.fromisoformat(DV[q])).days for q in A})
