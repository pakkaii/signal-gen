"""Checks the typed table revenue.csv (local) against the saved reports and against itself. Prints no figures, only counts and gaps in percent."""
import csv, pathlib, re, sys
sys.stdout.reconfigure(encoding="utf-8")
H = pathlib.Path(__file__).resolve().parent
T = {r["quarter"]: r for r in csv.DictReader(open(H / "revenue.csv", encoding="utf-8"))}
bad = 0
nums = lambda s: re.findall(r"\d[\d,]*\.?\d*", s)
for q, r in T.items():
    t = (H.parent / "c_western_energy/data/reports" / (r["report"] + ".txt")).read_text(encoding="utf-8", errors="replace").splitlines()
    ya, end = r["basis"] != "first print", len(t)
    want = {"segment_revenue": "Total revenue |Revenue ", "us_days": "Operating Days", "us_revenue_per_day_usd": r"(Operating )?Revenue per Operating Day \(US", "cad_per_usd": "US dollar to Canadian", "canada_days": "Operating Days", "canada_revenue_per_day": r"(Operating )?Revenue per Operating Day"}
    sec, part, found = "", "", {}
    for i, l in enumerate(t):                       # walk the page, remembering the segment and the country
        if re.fullmatch(r"\s*Contract Drilling\s*", l): sec, part = "drilling", ""
        elif re.fullmatch(r"\s*Production Services\s*", l): sec = "service"
        elif re.fullmatch(r"\s*Canadian Operations\s*", l): part = "canada"
        elif re.fullmatch(r"\s*United States Operations\s*", l): part = "us"
        for k, p in want.items():
            if k in found or not re.match(r"\s*" + p, l): continue
            if k != "cad_per_usd" and sec != "drilling" or k[:2] in ("us", "ca") and k != "cad_per_usd" and part != ("us" if k[:2] == "us" else "canada"): continue
            s = re.sub(r"\(US\$?\)|\(\d\)", " ", l)
            s = s if len(nums(s)) > 1 else re.sub(r"\(\d\)", " ", t[i + 1])
            if k == "segment_revenue" and (i > 0 and part or len(nums(s)) < 2): continue
            n = [float(x.replace(",", "")) for x in nums(s)]
            if len(n) > 1: found[k] = n[1 if ya else 0]
    for k in want:
        if found.get(k) != float(r[k]): bad += 1; print(q, k, "differs from the script's reading")
print("typed values compared with the script's own reading of the reports:", 6 * len(T), "| different:", bad)
g = {}
for q, r in T.items():
    v = {k: float(r[k]) for k in ("segment_revenue", "us_days", "us_revenue_per_day_usd", "cad_per_usd", "canada_days", "canada_revenue_per_day")}
    g[q] = 100 * ((v["canada_days"] * v["canada_revenue_per_day"] + v["us_days"] * v["us_revenue_per_day_usd"] * v["cad_per_usd"]) / 1000 / v["segment_revenue"] - 1)
print("days x price per day, both countries, against segment revenue, %:", {q: round(x, 1) for q, x in g.items()})
import os
print("sha256 of the table:", __import__("hashlib").sha256((H / "revenue.csv").read_bytes()).hexdigest()[:16], "| rows", len(T))
