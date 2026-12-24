"""Downloads every signal file used (kept if already there). Run without -I (imports net.py). Then get_wb_pages.py for the dated pages."""
from net import fetch, DATA
G = "https://www.gov.br/anp/pt-br/"
M = G + "centrais-de-conteudo/dados-abertos/"
S = G + "assuntos/precos-e-defesa-da-concorrencia/precos/"
W = "http://web.archive.org/"
D = "gov.br/anp/pt-br/centrais-de-conteudo/"
for url, dest in [
    (M + "dados-abertos-movimentacao-de-derivados-de-petroleo", "page_mov.html"),
    (M + "arquivos/mdpg/liquidos.zip", "liquidos/liquidos.zip"),
    (M + "arquivos/mdpg/aviacao.zip", "aviacao/aviacao.zip"),
    (S + "precos-revenda-e-de-distribuicao-combustiveis/shlp/mensal/mensal-brasil-desde-jan2013.xlsx", "mensal_brasil.xlsx"),
    (S + "ppidp/precos-medios-ponderados-semanais-2013.xls", "precos_produtor_2013.xls"),
    (W + "cdx/search/cdx?url=" + D + "dados-abertos/dados-abertos-movimentacao-de-derivados-de-petroleo&output=json&fl=timestamp,original,statuscode,digest,length&limit=2000", "wb/cdx_movpage.json"),
    (W + "cdx/search/cdx?url=" + D + "paineis-dinamicos-da-anp/&matchType=prefix&filter=original:.*(dados|liquidos|zip).*&output=json&fl=timestamp,original,statuscode,digest,length&limit=3000", "wb/cdx_paineis.json"),
    (W + "web/20220303070640id_/https://www." + D + "paineis-dinamicos-da-anp/paineis-dinamicos-do-abastecimento/painel-dinamico-dados-liquidos.zip", "liq2022/liquidos_20220303.zip"),
]:
    s, h, b = fetch(url, DATA / dest); print(s, len(b), dest, flush=True)
