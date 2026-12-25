"""Argentina's net sales (thousand pesos) from the geographical note of every set of accounts; prints numbers and checks."""
import re, pathlib, pdfplumber, subprocess, json
H = pathlib.Path(__file__).resolve().parent
P = r"(sales by geographic|sales per geographic|ventas(?: netas| netos)? por ubicaci[oó]n geogr|geographical location)"
out = {}
for f in sorted((H / "data/ccu").glob("fs_*.pdf")):
    q = f.stem[3:]
    raw = subprocess.run(["pdftotext", "-enc", "UTF-8", "-raw", str(f), "-"], capture_output=True).stdout.decode("utf-8", "replace").split("\f")
    got = None
    with pdfplumber.open(f) as d:
        for i, t in enumerate(raw):
            if got or not re.search(P, t, re.I) or not re.search("Paraguay", t):
                continue
            rows, top = [], None
            for w in sorted(d.pages[i].extract_words(), key=lambda w: w["top"]):
                if top is None or w["top"] - top > 3.5:
                    rows.append([]); top = w["top"]
                rows[-1].append(w)
            r = {}
            for x in rows:
                l = " ".join(w["text"] for w in sorted(x, key=lambda w: w["x0"]))
                m = re.match(r"\s*(Chile|Argentina|Uruguay|Paraguay|Bolivia|Total)\b[^0-9-]*(?:\(\d\)\s*)?((?:[\d.,]{7,}|-)(?:\s+(?:[\d.,]{7,}|-))*)", l)
                if m and m.group(1) not in r:
                    r[m.group(1)] = [0 if z == "-" else int(re.sub("[.,]", "", z)) for z in m.group(2).split()]
            if "Argentina" in r and "Total" in r:
                got = (i + 1, r)
    if not got:
        print(q, "NOT FOUND"); continue
    pg, r = got
    ok = [sum(r[c][k] for c in r if c != "Total" and k < len(r[c])) - r["Total"][k] for k in range(len(r["Total"]))]
    print(q, "page", pg, "Argentina", r["Argentina"], "sum minus total", ok)
    out[q] = {"page": pg, "Argentina": r["Argentina"], "check": ok}
json.dump(out, open(H / "data/geo.json", "w"))
