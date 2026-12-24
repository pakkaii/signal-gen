"""Evidence on timing only: which regulator pages with sales by distributor were in print, and when. Internet Archive indexes. Run without -I."""
from net import fetch, DATA
C = "http://web.archive.org/cdx/search/cdx?output=json&fl=timestamp,original,statuscode,digest&limit=2000&url="
P = "gov.br/anp/pt-br/centrais-de-conteudo/"
for u, d in [
    (C + "www.anp.gov.br/images/Distribuidor/COMBUSTIVEIS_LIQUIDOS/homologacao-das-quotas/&matchType=prefix", "wb/cdx_entregas.json"),
    (C + "www.anp.gov.br/distribuicao-e-revenda/distribuidor/combustiveis-liquidos/dados-de-mercado", "wb/cdx_dados_mercado.json"),
    (C + P + "publicacoes/sinteses/scc&matchType=prefix", "wb/cdx_scc.json"),
    (C + P + "dados-abertos/vendas-de-derivados-de-petroleo-e-biocombustiveis", "wb/cdx_vendas.json"),
]:
    s, h, b = fetch(u, DATA / d); print(s, len(b), d, flush=True)
    if s in (401, 403, 429, 503): break
