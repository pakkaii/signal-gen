"""Print the segment sales lines of each press release (date line, exhibit headings, sales and volume rows)."""
import re, sys, pathlib, pdfplumber
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
for f in sys.argv[1:]:
    print("=====", pathlib.Path(f).stem)
    with pdfplumber.open(f) as d:
        for i, p in enumerate(d.pages):
            t = (p.extract_text() or "").split("\n")
            for l in t:
                if i == 0 and re.search(r"Santiago.{0,12}Chile,", l):
                    print(l[:80])
                if i >= 5 and re.match(r"\s*(Exhibit|Anexo|Ingresos por ventas|Net sales|Vol[uú]men|YTD|Acumulado|.*(International Business|Negocios Internacionales)$|(Third|First|Second|Fourth) Quarter|.*Operating segment|(Primer|Segundo|Tercer|Cuarto) [Tt]rimestre)", l) and "CLP" not in l and "HL" not in l:
                    print("  p%d" % (i + 1), l[:210])
