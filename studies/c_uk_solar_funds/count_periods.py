"""Gate 2: how many half-year ends can be counted, from the LIST of documents only (no report opened).
A half-year figure needs the half-year report: first half = printed there; second half = year less first half.
Half-year reports held by Quartr, by end of the FIRST half of each financial year; annual reports by year end."""
import datetime as dt
# end month of first half, end month of year, years with a half-year paper listed, years with an annual paper listed
FUNDS = {
    "FSFL": dict(h1=6, fy=12, interim=[2023, 2024, 2025, 2026], annual=range(2014, 2026)),
    "BSIF": dict(h1=12, fy=6, interim=[2020, 2021, 2022, 2023, 2024, 2025], annual=range(2014, 2026)),
    "NESF": dict(h1=9, fy=3, interim=[2021, 2022, 2023, 2024, 2025, 2026], annual=range(2015, 2027)),
}
have, upper = {}, {}
for f, d in FUNDS.items():
    for y in range(2014, 2027):
        h1 = (y, d["h1"])
        h2 = (y if d["fy"] > d["h1"] else y + 1, d["fy"])
        if y in d["interim"]:
            have.setdefault(h1, set()).add(f)
            if h2[0] in d["annual"]:
                have.setdefault(h2, set()).add(f)
        if h2[0] in d["annual"]:      # most that could exist IF annual papers printed both halves
            upper.setdefault(h1, set()).add(f); upper.setdefault(h2, set()).add(f)
out = lambda k: not 2020 <= k[0] <= 2023
half = lambda k: (k[0], 1 if k[1] <= 6 else 2)     # grouping rule: calendar half in which the period ends
for name, s in (("half-year papers listed", have), ("upper limit if old annual papers print halves", upper)):
    c = sorted(k for k in s if out(k))
    print(f"{name}: fund-halves {sum(len(s[k]) for k in c)}, separate month-ends {len(c)}, "
          f"calendar halves (the rule) {len({half(k) for k in c})}; before 2020: {len({half(k) for k in c if k[0] < 2020})}")
