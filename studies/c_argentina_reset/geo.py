"""Print the 'net sales by geographical location' table and segment totals from CCU's accounts, rows rebuilt from words."""
import re, sys, pathlib, pdfplumber, subprocess
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
for f in sys.argv[1:]:
    print("=====", pathlib.Path(f).stem)
    raw = subprocess.run(["pdftotext", "-enc", "UTF-8", "-raw", f, "-"], capture_output=True).stdout.decode("utf-8", "replace").split("\f")
    hits = [i for i, t in enumerate(raw) if re.search(r"(sales by geographic|sales per geographic|ventas(?: netas)? por ubicaci[oó]n geogr|sales by country|ventas por pa[ií]s)", t, re.I)]
    with pdfplumber.open(f) as d:
        for i in hits:
            rows, top = [], None
            for w in sorted(d.pages[i].extract_words(), key=lambda w: w["top"]):
                if top is None or w["top"] - top > 3.5:
                    rows.append([]); top = w["top"]
                rows[-1].append(w)
            txt = [" ".join(x["text"] for x in sorted(r, key=lambda x: x["x0"])) for r in rows]
            keep = [l for l in txt if re.match(r"\s*(Argentina|Uruguay|Paraguay|Bolivia|Chile|Total|M\$|Foreign|Pa.ses ext|.*(geogr|period|per.odo|terminad|ended|ThCh)|.*20\d\d.*20\d\d)", l, re.I)]
            print("  page", i + 1); print("    " + "\n    ".join(k[:190] for k in keep[:24]))
