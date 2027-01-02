"""Before the freeze: dates, tag names, form names only, never a value."""
import importlib.util, io, contextlib, pathlib, json, datetime as dt
H = pathlib.Path(__file__).resolve().parent
sp = importlib.util.spec_from_file_location("ld", H / "look_dates.py"); L = importlib.util.module_from_spec(sp)
with contextlib.redirect_stdout(io.StringIO()): sp.loader.exec_module(L)
d = dt.date.fromisoformat
print("CNK tags with a quarter or half-year ending June/Sept 2026 and 'even' or 'ale' in the name:")
f = json.load(open(H / "data/facts_cnk.json"))["facts"]
for ns in f:
    for t, v in f[ns].items():
        for u in v["units"].values():
            e = {x["end"] for x in u}
            if max(e) >= "2026-06" and ("even" in t.lower()): print("  ", ns, t, sorted(e)[-3:])
print("revenue facts: quarter, comparison quarter in the same report, form, filed")
T = {"rdi": ["Revenues"], "mcs": ["Revenues"], "cnk": ["SalesRevenueNet", "RevenueFromContractWithCustomerExcludingAssessedTax", "Revenues"], "amc": ["Revenues", "RevenueFromContractWithCustomerExcludingAssessedTax"]}
for k, tags in T.items():
    f = json.load(open(H / f"data/facts_{k}.json"))["facts"]["us-gaap"]
    for t in tags:
        if t not in f: print(k, t, "absent"); continue
        by = {}
        for x in f[t]["units"]["USD"]: by.setdefault((x["filed"], x["form"], x["accn"]), set()).add((x["start"], x["end"]))
        print("\n##", k, t)
        for (fd, fm, a), s in sorted(by.items()):
            n = lambda p: (d(p[1]) - d(p[0])).days + 1
            print(fd, fm, "Q:", [f"{p[1]}({n(p)})" for p in sorted(s, key=lambda p: p[1]) if 75 < n(p) < 106][-6:], "9M:", [f"{p[1]}({n(p)})" for p in sorted(s, key=lambda p: p[1]) if 255 < n(p) < 290], "Y:", [f"{p[1]}({n(p)})" for p in sorted(s, key=lambda p: p[1]) if n(p) > 340 or 200 < n(p) < 230])
print("\nReading: every NT form and every 8-K between quarter end and the report")
for form, fd, rd, it, acc, no in L.subs("rdi"):
    if fd >= "2012-01" and (form.startswith("NT") or form.startswith("8-K")): print(fd, form, rd, it, end=" | ")
