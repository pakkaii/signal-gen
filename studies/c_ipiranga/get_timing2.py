"""Dated copies (Internet Archive) that show which months of by-distributor deliveries were in print, 2019-2020, and the national sales page in 2024. Run without -I."""
from net import fetch, DATA
W = "http://web.archive.org/web/"
O = "http://www.anp.gov.br/"; D = O + "distribuicao-e-revenda/distribuidor/combustiveis-liquidos/dados-de-mercado"
V = "https://www.gov.br/anp/pt-br/centrais-de-conteudo/dados-abertos/vendas-de-derivados-de-petroleo-e-biocombustiveis"
E = O + "images/Distribuidor/COMBUSTIVEIS_LIQUIDOS/homologacao-das-quotas/Publicacao_das_entregas/"
L = [(f"{W}{t}id_/{D}", f"wb/dm_{t}.html") for t in ("20190411205220", "20190510105723", "20190719053223", "20191019012703", "20191118093729", "20200117212901", "20200217020501")]
L += [(f"{W}{t}id_/{V}", f"wb/vd_{t}.html") for t in ("20240406231613", "20240829145152", "20241225081224")]
L += [(f"{W}20191114022117id_/{E}2019/201905.xlsx", "entregas/201905.xlsx")]
for u, d in L:
    s, h, b = fetch(u, DATA / d); print(s, len(b), d, flush=True)
    if s in (401, 403, 429, 503): break
