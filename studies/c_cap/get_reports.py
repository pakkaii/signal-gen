"""Downloads CAP's quarterly 'Análisis Razonado' (management analysis) files named in the company's own list
(data/raw/cap_list.json, investor.cap.cl). 12 seconds apart, one at a time; a failed or refused address is not
asked again (data/raw/failed.txt) and a refusal stops the run for good.   get_reports.py 2014 2019 [max]"""
import json, pathlib, sys
import net
HERE = pathlib.Path(__file__).resolve().parent
F = HERE / "data/raw/failed.txt"
bad = F.read_text().split() if F.exists() else []
a, b = int(sys.argv[1]), int(sys.argv[2]); left = int(sys.argv[3]) if len(sys.argv) > 3 else 99
m = json.loads((HERE / "data/raw/cap_list.json").read_text(encoding="utf8"))["data"]["document_metas"]
if any(x.startswith("STOP") for x in bad): sys.exit("stopped for good earlier")
for d in sorted(m, key=lambda d: (d["file_year"], d["file_quarter"])):
    if "analisis" not in d["category_internal_name"] or not a <= d["file_year"] <= b: continue
    u = d.get("permalink") or d["file_url"]; dest = HERE / f"data/pdf/{d['file_year']}Q{d['file_quarter']}.pdf"
    if dest.exists() or u in bad or left <= 0: continue
    s, h, body = net.fetch(u, dest); left -= 1
    print(dest.name, s, len(body), body[:5] == b"%PDF-", flush=True)
    if s != 200 or body[:5] != b"%PDF-":
        with open(F, "a") as f: f.write(u + "\n")
        if s != 200:
            with open(F, "a") as f: f.write("STOP\n")
            sys.exit("refused or failed: stopped")
