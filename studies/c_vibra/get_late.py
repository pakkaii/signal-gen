"""Fetched after the first score, as evidence only: the regulator's 2018 'market data' page and two archived copies of the aviation file."""
from net import fetch, DATA
W = "http://web.archive.org/web/"; G = "https://www.gov.br/anp/pt-br/centrais-de-conteudo/"
for u, d in [(W + "20180501172627id_/http://www.anp.gov.br:80/distribuicao-e-revenda/distribuidor/combustiveis-liquidos/dados-de-mercado", "wb/dados_mercado_20180501.html"),
             (W + "20260810052925id_/" + G + "dados-abertos/arquivos/mdpg/aviacao.zip", "avi2026/aviacao_20260810.zip"),
             (W + "20220303065713id_/" + G + "paineis-dinamicos-da-anp/paineis-dinamicos-do-abastecimento/painel-dinamico-dados-aviacao.zip", "avi2022/aviacao_20220303.zip")]:
    s, h, b = fetch(u, DATA / d); print(s, len(b), d, flush=True)
    if s in (401, 403, 429, 503): break
