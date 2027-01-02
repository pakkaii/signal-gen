"""Downloads the frozen inputs, each once. Addresses come from the sites' own pages (see count.md).
get_data.py uruguay | weekly | paraguay"""
import sys
from net import fetch, DATA
U = {"uruguay": [("https://www.inac.uy/innovaportal/file/4468/1/serie-mensual-faena-bovinos-por-establecimiento-y-categoria-desde-2005_c4468.xls", "inac/bovinos.xls")],
     "weekly": [("https://www.inac.uy/innovaportal/file/18785/1/informe-de-faena---20261226.pdf", "inac/informe_faena.pdf")],
     # SENACSA open data: national totals of export plants by month, listed on its page "Faena e Industrialización"
     "paraguay": [(f"https://docs.google.com/spreadsheets/d/{i}/gviz/tq?tqx=out:csv", f"sen/py_{y}.csv") for y, i in
                  (("2023", "12Cod48sd01tvkCLWnx3YwCvifThddUoT"), ("2024", "1VcUbgzXpRKhcFnKQ7cE5yIeRYEG-rz9l"),
                   ("2025", "10YYfl38oSlFpBNg2vV_VqwgGCbFSMH2E"), ("2026", "1OS4qnbiywXe5AxY_JZKLx5--4YbQWl0Q"))]}
for u, d in U[sys.argv[1]]:
    s, h, b = fetch(u, DATA / d)
    print(d, s, len(b))
    if s != 200: sys.exit("stopped at the first refusal")
