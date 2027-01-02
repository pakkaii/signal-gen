"""Input checks that print no figure: parts add up; monthly tables agree with the Registry's own half-year pages (saved on its site since 2021) held from the scouting round."""
import csv, json, pathlib
H = pathlib.Path(__file__).resolve().parent
r = {(int(x["year"]), int(x["month"])): {k: float(v) for k, v in x.items() if k not in ("year", "month") and v} for x in csv.DictReader(open(H / "data/registry.csv", encoding="utf-8"))}
q = [m for m in r.values() if "new_v" in m]
print("months with a split", len(q), "| number parts off:", sum(abs(m["new_n"] + m["used_n"] - m["res_n"]) > 1 for m in q), "| value parts off by more than 2 million:", sum(abs(m["new_v"] + m["used_v"] - m["res_v"]) > 2 for m in q),
      "| all below residential:", sum(m["all_v"] < m["res_v"] for m in r.values()))
av = [m["res_v"] / m["res_n"] for m in q]; print("jump in average price between neighbouring months, largest factor", round(max(max(a / b, b / a) for a, b in zip(av, av[1:])), 2))
S = H.parent / "idea_scout/notes/round11/files/23_work"
for f in ("j05.json", "j12.json", "j26.json", "j18y.json"):
    for e in json.loads((S / f).read_text(encoding="utf-8-sig")):
        if "ASP Building Units" in e["Description"] and str(e["Increase (+) or Decrease (-) as compared with"]) == "False":
            y = int(e["Year"]); M = range(1, 7) if "1st" in e["Month"] else range(7, 13) if "2nd" in e["Month"] else range(1, 13)
            if all((y, m) in r for m in M):
                n = lambda s: float(str(s).replace(",", ""))
                print(y, e["Month"], "number differs by", f"{sum(r[y, m]['all_n'] for m in M) / n(e['Units']) - 1:+.3%}", "value by", f"{sum(r[y, m]['all_v'] for m in M) / n(e['Consideration (nearest $ million)']) - 1:+.3%}")
