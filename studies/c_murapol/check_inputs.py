"""Second reading of the inputs: totals of the local tables against totals printed elsewhere (company slides and press texts). Prints only whether they agree."""
import csv, json
s = {r["quarter"]: float(r["revenue"]) for r in csv.DictReader(open("data/revenue.csv", encoding="utf8"))}
n = {}
for r in csv.DictReader(open("data/counts.csv", encoding="utf8")):
    if r["kind"] != "split" and r["printed"] >= n.get(r["quarter"], ("",))[0]: n[r["quarter"]] = (r["printed"], float(r["flats"]))
q = lambda y, *k: [f"{y}Q{i}" for i in k]
REV, CNT = (json.load(open("data/check_totals.json", encoding="utf8"))[k] for k in ("REV", "CNT"))          # totals with their sources; local file, because single quarters follow from them
bad = 0
for what, T, tab, tol in (("revenue", REV, s, .1), ("flats", CNT, {k: v[1] for k, v in n.items()}, 1.01)):
    for a, ks, want, src in T:
        d = sum(tab[k] for k in ks) - want; ok = abs(d) <= tol; bad += not ok
        print(f"{what:8s}{a:28s}{'agrees' if ok else 'DIFFERS'}{f' (off by {d:+.0f})' if what == 'flats' and abs(d) >= .5 else ''}   {src}")
print(bad, "differ")
