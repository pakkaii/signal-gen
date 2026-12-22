"""Builds data/filelist.txt (results report and results slides, 3Q FY3/2013 to 2Q FY3/2027) from the saved index page."""
import pathlib
import re

D = pathlib.Path(__file__).resolve().parent / "data"
t = (D / "en_ir_library_fr_index.html").read_text(encoding="utf-8")
out = {"slides": [], "report": []}
for u, x in re.findall(r'href="([^"]+\.pdf)"[^>]*>(.*?)</a>', t, re.S):
    x = " ".join(re.sub(r"<[^>]+>", " ", x).split())
    m = re.search(r"(?:([123])Q )?FY3/(20\d\d) Consolidated (Results of Operations|Financial Results)", x)
    if not m:
        continue
    q, fy = int(m[1] or 4), int(m[2])
    if fy < 2013 or (fy == 2013 and q < 3):
        continue
    k = "slides" if "Operations" in m[3] else "report"
    out[k].append(f"{u} {k}_fy{fy}_q{q}.pdf")
print(len(out["slides"]), len(out["report"]))
(D / "filelist.txt").write_text("\n".join(out["slides"] + out["report"]) + "\n", encoding="utf-8")
