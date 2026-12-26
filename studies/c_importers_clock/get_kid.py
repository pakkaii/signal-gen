"""Downloads Kid's quarterly reports from investor.kid.no (robots file allows all; no terms of use found) -> data/kid/"""
import json, net
for k, u in sorted(json.load(open("kid_links.json", encoding="utf-8")).items()):
    if k.startswith("report_"): print(k, net.fetch(u, net.DATA / "kid" / f"{k}.pdf")[0], flush=True)
