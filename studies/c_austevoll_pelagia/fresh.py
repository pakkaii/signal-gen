"""How finished is a fresh file? Shares only. Uses the file of 28 December 2026 (landings to 27 December)."""
import json, pandas as pd
F = json.load(open("frozen_choices.json", encoding="utf8"))["plants"]["all years"]
d = pd.read_parquet("data/ex_2026.parquet"); d = d[(d.use == "1") & d.plant.isin(F) & (d.land == "NOR")]
d["t"] = pd.to_datetime(d.date, format="%d.%m.%Y"); d["v"] = pd.to_datetime(d.ver, format="%d.%m.%Y")
print("last landing day in the file at these plants:", d.t.max().date(), "| last slip change:", d.v.max().date())
for a, b in (("2026-01-01", "2026-09-30"), ("2026-10-01", "2026-11-30"), ("2026-12-01", "2026-12-27")):
    x = d[d.t.between(a, b)]; lag = (x.v - x.t).dt.days
    c = lambda n: x.rw[lag <= n].sum() / x.rw.sum()
    print(a, b, "slips", len(x), "| on landing slips not yet written down:", f"{x.rw[x.typ == '1'].sum() / x.rw.sum():.1%}", "| last change within 2, 10, 30 days of landing:", f"{c(2):.0%} {c(10):.0%} {c(30):.0%}")
