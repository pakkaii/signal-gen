"""Makers' monthly letters (Anfavea) listed on its own page: the issue that follows each quarter end, 2024 to 2026. For dates and first-printed counts."""
import json, re, sys
from net import fetch, DATA
t = (DATA / "anf_cartas.html").read_text(encoding="utf-8")
L = json.loads(re.search(r"cartasDisponiveis =\s*(\[.*?\]);", t, re.S).group(1))
for d in L:
    if d["ano"] >= 2024 and d["mes"] in (1, 4, 7, 10):
        s, h, b = fetch(f"https://www.anfavea.com.br/cartas/carta{d['numero']}.pdf", DATA / "letters" / f"{d['ano']}-{d['mes']:02d}_{d['numero']}.pdf")
        print(d["ano"], d["mes"], d["numero"], s, len(b), h.get("Last-Modified"), flush=True)
        if s != 200: sys.exit("refused or missing: stop")
