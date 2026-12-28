"""Lists tags, period ends, filing dates and forms in the SEC company-data file on disk. No values are printed."""
import json, pathlib, re, sys
H = pathlib.Path(__file__).resolve().parent
d = json.load(open(H.parent / "c_tesla_revenue/data/sec/tsla_facts.json", encoding="utf-8"))
print(d.keys() if "facts" not in d else d["facts"].keys())
for ns, t in d["facts"].items():
    for k, v in t.items():
        if re.search(sys.argv[1], k):
            for u, r in v["units"].items():
                print(ns, k, "|", v.get("label"), u, len(r), r[0]["end"], r[-1]["end"], r[-1]["filed"])
                if len(sys.argv) > 2:
                    seen = {}
                    for x in r: seen.setdefault((x.get("start"), x["end"]), []).append(x["filed"] + " " + x["form"])
                    for e, s in seen.items(): print("   ", e, s)
