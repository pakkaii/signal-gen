"""Added after the score was seen (information only, no effect on the verdict): harder guesses, side versions against them,
a second count of the landings straight from the raw file with other code, and a second working of the main formula."""
import csv, io, json, statistics as st, zipfile
import score as S
C = [r for r in S.cases() if S.out23(r["q"])]
P = {"four": "national: all food landings in Norway x share of last four", "ya": "national: all food landings in Norway x share a year ago", "fit": "national: mackerel and the rest, fitted weights",
     "m4": "national: mackerel, herring and capelin in Norway x share of last four", "mya": "national: mackerel, herring and capelin in Norway x share a year ago", "chg": "national: year ago + share x change",
     "est": "estimate less reported, split by seasons of 2 year(s), else year ago"}
W = {}
for a in P:
    for b in P:
        if a < b: W[f"half {a}, half {b}"] = lambda r, a=a, b=b: (r["simple"][P[a]] + r["simple"][P[b]]) / 2
W["mean of the six national forms"] = lambda r: st.mean(r["simple"][P[k]] for k in P if k != "est")
print("A. guesses made up after the score, from national landings and the estimate, no plant names:")
D = [dict(r, simple={k: f(r) for k, f in W.items()}) for r in C]; S.table(D, "main formula against them", show=True)
print("\nB. the side versions as if each were the formula, against the rivals fixed beforehand:")
for k in C[0]["short"]: S.table([dict(r, ours=r["short"][k]) for r in C], k)
print("\nC. against rivals that use no landing figures at all (nobody opens the Directorate's file):")
S.table([dict(r, simple={k: v for k, v in r["simple"].items() if "national" not in k and "quota" not in k}) for r in C], "main formula")
print("\nD. second count from the raw files of 2016 and 2025:")
F = json.load(open("frozen_choices.json", encoding="utf8"))["plants"]
for y in (2016, 2025):
    t, z = {}, zipfile.ZipFile(f"data/raw/fangst_{y}.zip")
    r = csv.reader(io.TextIOWrapper(z.open(z.namelist()[0]), encoding="utf-8-sig", newline=""), delimiter=";"); h = next(r)
    i = {k: h.index(k) for k in ("Mottaksstasjon", "Landingsnasjon (kode)", "Landingsdato", "Anvendelse hovedgruppe", "Rundvekt", "Salgslag", "Art - hovedgruppe")}
    ok = set(F["all years"]) | {p for p, v in F.items() if p != "all years" and v[0] <= y <= v[1]}
    for x in r:
        if x[i["Mottaksstasjon"]] in ok and x[i["Landingsnasjon (kode)"]] == "NOR" and x[i["Anvendelse hovedgruppe"]] == "Konsum" and x[i["Landingsdato"]][6:] == str(y) and ("Sildesalgslag" in x[i["Salgslag"]] or x[i["Art - hovedgruppe"]].startswith("Pelagisk")):
            q = (int(x[i["Landingsdato"]][3:5]) - 1) // 3 + y * 4; t[q] = t.get(q, 0) + float(x[i["Rundvekt"]].replace(",", ".") or 0) / 1e6
    print("  ", {S.qs(q): f"{t[q] / S.LAN[q]['own'] - 1:+.2%}" for q in sorted(t)}, "against data/landings.csv")
print("\nE. main formula worked out again without the scorer:", end=" ")
R = [(r["quarter"], float(r["value"])) for r in csv.DictReader(open("data/reported.csv", encoding="utf8"))]; L = {r["quarter"]: float(r["own"]) for r in csv.DictReader(open("data/landings.csv"))}
o = {R[i][0]: L[R[i][0]] * sum(v for _, v in R[i - 4:i]) / sum(L[q] for q, _ in R[i - 4:i]) for i in range(4, len(R))}
print(sum(abs(o[S.qs(r["q"])] - r["ours"]) > 1e-9 for r in S.cases()), "of", len(o), "differ")
