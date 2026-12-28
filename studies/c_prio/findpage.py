"""findpage.py FILE.pdf ...: page with the results table ('Resultados do Período' / 'DEMONSTRAÇÃO DE RESULTADO' / 'Receita Total'), by text layer."""
import re, sys
import pypdfium2 as pdfium
for f in sys.argv[1:]:
    d = pdfium.PdfDocument(f); hit = {}
    for i in range(len(d)):
        t = re.sub(r"\s+", " ", d[i].get_textpage().get_text_range())
        for k, p in (("table", r"Resultados? do Per[ií]odo|Em milhares de (US|R)\$"), ("total", r"Receita Total|Receita L[íi]quida"), ("ops", r"DESEMPENHO OPERACIONAL|Offtakes|Brent M[ée]dio"), ("plan", r"(?i)negoci\w+ a venda|vendas? prevista|guidance|para o pr[óo]ximo trimestre|em tr[âa]nsito")):
            if re.search(p, t): hit.setdefault(k, []).append(i + 1)
    print(f.split("/")[-1], len(d), hit)
