"""Hong Kong Land Registry (source: The Land Registry, Hong Kong; its notice allows reuse for non-commercial purposes with the source named).
24 files, one at a time, 10 s apart. Months after June 2026 are thrown away before anything is saved or shown. Stops at the first refusal.
-> data/lr/*.json (local) and data/registry.csv (local): year, month, and number and value (HK$ thousand) of agreements"""
import csv, json, pathlib, sys
import net
H = pathlib.Path(__file__).resolve().parent
B = "https://www.landreg.gov.hk/json/"
F = [("monthly_agt-pri", f"agt-pri-{i}") for i in (1, 2, 3, 4, 5)] + [("monthly_agt-pri", "agt-primary")] + [("monthly_agt", f"agt-{i}") for i in (3, 4, 5, 6)] + [("monthly_agt", "agt"), ("monthly_agt", "agt-2")]
M = {m: i + 1 for i, m in enumerate("Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split())}
K = {"new_n": "Number of Primary Sales for ASP Residential Building Units", "used_n": "Number of Secondary Sales for ASP Residential Building Units",
     "new_v": "Consideration of Primary Sales for ASP Residential Building Units", "used_v": "Consideration of Secondary Sales for ASP Residential Building Units",
     "res_n": "Number of ASP for Residential Building Units", "res_v": "Consideration of ASP for Residential Building Units",
     "all_n": "Number of ASP for All Building Units", "all_v": "Consideration of ASP for All Building Units"}


def month(r):
    m = str(r["Month"]).strip()
    if m.isdigit(): return int(m)
    return M.get(m[:3].title())


out = {}
for (d, n), t1 in [(f, t) for t in ("t1", "t2") for f in F]:      # t1 numbers, t2 values
    p = H / f"data/lr/{n}{'' if t1 == 't1' else '_t2'}.json"
    if not p.exists():
        s, h, b = net.fetch(B + d + "/" + n + f"/{t1}.json")
        print(n, t1, s, len(b), flush=True)
        if s != 200: sys.exit("refused: stop")
        L = [r for r in json.loads(b.decode("utf-8-sig")) if str(r["Year"]).strip().isdigit() and month(r) and (int(r["Year"]), month(r)) <= (2026, 6)]
        p.write_text(json.dumps(L), encoding="utf-8")
    for r in json.loads(p.read_text(encoding="utf-8")):
        o = out.setdefault((int(r["Year"]), month(r)), {})
        for k, t in K.items():
            v = str(r.get(t, "")).replace(",", "").strip()
            if v not in ("", "-"):
                if k in o and o[k] != float(v): print("differs between files:", k)
                o.setdefault(k, float(v))
with open(H / "data/registry.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f); w.writerow(["year", "month", *K])
    for (y, m), o in sorted(out.items()): w.writerow([y, m, *[o.get(k, "") for k in K]])
print("months", len(out), min(out), max(out), "gaps:", {k: sum(k not in o for (y, m), o in out.items() if y >= 2006) for k in K})
