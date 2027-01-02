"""Checks the inputs before the score. Never sets a trade figure beside a company figure; prints counts and ranges over the whole span only."""
import csv, hashlib, json, pathlib, sys
H = pathlib.Path(__file__).resolve().parent; D = H / "data"; T = {}
for r in csv.DictReader(open(D / "series.csv", encoding="utf-8")): T.setdefault(r["name"], {})[r["month"]] = float(r["value"])
n = {k: len(v) for k, v in T.items()}; print("months per series", sorted(set(n.values())), "| series", len(n), "| last month", max(T["SEATS_WOOD"]))
S = {m: T["SEATS_WOOD"][m] + T["SEATS_METAL"][m] for m in T["SEATS_WOOD"]}
sh = [S[m] / T["FURN_X"][m] for m in S]; print("seat codes as a share of all furniture exports, lowest and highest month: %.0f%% to %.0f%%" % (100 * min(sh), 100 * max(sh)))
yr = lambda X, y: sum(v for m, v in X.items() if m.startswith(y)); print("metal frames' share of seats over the span: %.0f%%" % (100 * sum(T["SEATS_METAL"].values()) / sum(S.values())))
print("furniture exports, whole span, billion kroner: %.1f; furniture industry's export turnover: %.1f" % (sum(T["FURN_X"].values()) / 1e9, sum(T["TURN_FURN_X"].values()) / 1e3))
big = [m for m in S if (p := f"{int(m[:4]) - 1}{m[4:]}") in S and not .5 < S[m] / S[p] < 2]; print("months more than doubled or halved against a year ago:", len(big))
f = H / "../idea_scout/notes/round11/files/29_work/ssb_seats.json"
if f.exists():
    d = json.loads(f.read_text(encoding="utf-8")); L = list(d["dimension"]["Tid"]["category"]["index"]); K = d["size"][-1]; A = {t.replace("M", "-"): sum((d["value"][c * K + j] or 0) for c in range(d["size"][0])) for j, t in enumerate(L)}
    print("months that differ from the scout's download of 27 December:", sum(abs(A[m] - S[m]) > 1 for m in S), "of", len(S))
P = [r for r in csv.DictReader(open(D / "prints.csv", encoding="utf-8"))]; print("company rows", len(P), "| first prints", sum(not r["note"] for r in P), "| stand-ins", sum(r["standin"] == "1" for r in P), "| restated", sum(bool(r["note"]) for r in P))
q = {r["quarter"]: r for r in P if not r["note"]}; ch = [abs(float(r["yearago"]) / float(q[f"{int(k[:4]) - 1}{k[4:]}"]["stressless"]) - 1) for k, r in q.items() if r["yearago"] and k > "2016Q9" and f"{int(k[:4]) - 1}{k[4:]}" in q and k[:4] not in ("2016", "2018")]; print("year-ago figures checked against first prints, 2017 and 2019 on:", len(ch), "| more than 0.1% apart:", sum(x > .001 for x in ch))
with open(H / "inputs.sha256", "w", newline="\n") as g:
    for n in ("prints.csv", "series.csv", "eurofxref-hist.zip"): g.write(hashlib.sha256((D / n).read_bytes()).hexdigest() + "  data/" + n + "\n")
