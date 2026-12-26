"""Tegma's quarterly releases from its own list (data/catalogue.json), Q1 2012 to Q3 2026, to check first-printed figures and dates."""
import json, sys
from net import fetch, DATA
sys.stdout.reconfigure(encoding="utf-8")
M = json.loads((DATA / "catalogue.json").read_text(encoding="utf-8"))["data"]["document_metas"]
for d in sorted(M, key=lambda d: d["file_date"]):
    if int(d["file_year"]) < 2012: continue
    q = f"{d['file_year']}Q{d['file_quarter']}"; u = d.get("file_url") or d.get("permalink")
    s, h, b = fetch(u, DATA / "releases" / f"{q}.pdf"); print(q, s, len(b), h.get("Content-Type"), h.get("Last-Modified"), flush=True)
    if s in (401, 403, 429, 503): sys.exit("refused: stop")
