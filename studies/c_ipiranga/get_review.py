"""Reviewer's requests, one list at a time: older copies of the litres file, copies of the national sales page and the regulator's monthly papers. Run without -I. Stops at any refusal."""
import sys
from net import fetch, DATA
C = "http://web.archive.org/cdx/search/cdx?output=json&fl=timestamp,original,statuscode,digest,length&limit=3000&url="
P = "gov.br/anp/pt-br/centrais-de-conteudo/"
LISTS = {
    "index": [(C + P + "dados-abertos/arquivos/mdpg/liquidos.zip", "review/cdx_liquidos.json"),
              (C + P + "dados-abertos/arquivos/vdpb/&matchType=prefix", "review/cdx_vdpb.json"),
              (C + P + "dados-abertos/dados-abertos-distribuidores-de-combustiveis-liquidos", "review/cdx_distrib.json")],
    # after the index: no copy of liquidos.zip exists; the vdpb listing answered 503 (out of service) and is not repeated.
    "archive": [("http://web.archive.org/web/20261030195344id_/https://www.gov.br/anp/pt-br/centrais-de-conteudo/publicacoes/sinteses/scc/2026/sintese-voumes-abril-2026.pdf?utm_source=chatgpt.com", "review/scc_2026_abril.pdf"),
                ("http://web.archive.org/web/20261005010214id_/https://www.gov.br/anp/pt-br/centrais-de-conteudo/publicacoes/sinteses/scc/2025/sintese-volumes-novembro.pdf", "review/scc_2025_novembro.pdf"),
                ("http://web.archive.org/web/20261201154547id_/https://www.gov.br/anp/pt-br/centrais-de-conteudo/publicacoes/sinteses/scc/2026/sintese-volumes-agosto-2026.pdf", "review/scc_2026_agosto.pdf"),
                ("http://web.archive.org/web/20260207235107id_/https://www.gov.br/anp/pt-br/centrais-de-conteudo/dados-abertos/vendas-de-derivados-de-petroleo-e-biocombustiveis", "review/vd_20260207235107.html"),
                ("http://web.archive.org/web/20260329020721id_/https://www.gov.br/anp/pt-br/centrais-de-conteudo/dados-abertos/vendas-de-derivados-de-petroleo-e-biocombustiveis", "review/vd_20260329020721.html"),
                ("http://web.archive.org/web/20260816115635id_/https://www.gov.br/anp/pt-br/centrais-de-conteudo/dados-abertos/vendas-de-derivados-de-petroleo-e-biocombustiveis", "review/vd_20260816115635.html")],
    "papers": [("https://www." + P + "publicacoes/sinteses/scc/2025", "review/scc_index_2025.html"),
               ("https://www." + P + "publicacoes/sinteses/scc/2026", "review/scc_index_2026.html")],
    "papers2": [("https://www." + P + "publicacoes/sinteses/scc/" + a, "review/" + b) for a, b in (
        ("2025/sintese-volumes-dezembro.pdf", "scc_2025_dezembro.pdf"), ("2026/sintese-volumes-janeiro-26.pdf", "scc_2026_janeiro.pdf"),
        ("2026/sintese-volumes-fevereiro-2026.pdf", "scc_2026_fevereiro.pdf"), ("2026/sintese-voumes-marco-2026.pdf", "scc_2026_marco.pdf"),
        ("2026/sintese-volumes-junho-2026.pdf", "scc_2026_junho.pdf"), ("2026/sintese-volumes-outubro-2026.pdf", "scc_2026_outubro.pdf"))],
}
if __name__ == "__main__":
    for u, d in LISTS[sys.argv[1]]:
        s, h, b = fetch(u, DATA / d); print(s, len(b), d, flush=True)
        if s in (401, 403, 429, 503): break
