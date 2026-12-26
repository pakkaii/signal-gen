"""Reads each interim report: segment note (external revenue row, quarter columns) and revenue by client location. Writes data/extract.json."""
import json, pathlib, re, sys
import pdfplumber
sys.stdout.reconfigure(encoding="utf-8")
H = pathlib.Path(__file__).resolve().parent
OUT = H / "data" / "extract.json"
def lines(pg):
    W = sorted(pg.extract_words(x_tolerance=1.5, keep_blank_chars=False), key=lambda w: ((w["top"] + w["bottom"]) / 2, w["x0"])); L = []
    for w in W:
        y = (w["top"] + w["bottom"]) / 2
        if L and abs(L[-1][0] - y) < 3.2: L[-1][1].append(w)
        else: L.append([y, [w]])
    return [" ".join(x["text"] for x in sorted(l[1], key=lambda w: w["x0"])) for l in L]
def nums(s):
    s = re.sub(r"(?<=\d)\s*,\s*(?=\d{3}\b)", "", s); return [int(x) for x in re.findall(r"-?\d+", s)]
D = json.loads(OUT.read_text()) if OUT.exists() else {}
for f in sorted((H / "data" / "reports").glob("20*_q?.pdf")):
    if f.stem in D: continue
    d = {"seg": [], "geo": []}
    with pdfplumber.open(f) as p:
        for n, pg in enumerate(p.pages, 1):
            t = pg.extract_text() or ""
            if n < 12 or not re.search(r"External revenue|client location|location of client", t): continue
            L = lines(pg); per = ""
            for i, s in enumerate(L):
                m = re.search(r"\b(I|II|III|IV) quarter (20\d\d)|\b(3|6|9|12) months (20\d\d)|\byear (20\d\d)", s)
                if m: per = m.group(0)
                if re.match(r"\s*External revenue\b", s) and re.search(r"\d", s) and "types" not in s: d["seg"].append([n, per, nums(re.sub(r"External revenue", "", s))])
                if re.match(r"\s*(Estonia|Latvia|Lithuania|Total)\b", s): d["geo"].append([n, s])
    D[f.stem] = d; print(f.stem, d["seg"], [g for g in d["geo"]][:4], flush=True)
    OUT.write_text(json.dumps(D))
