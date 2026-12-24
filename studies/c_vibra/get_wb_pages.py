"""Dated copies (Internet Archive) of the regulator's download page and dashboard page: evidence of when files were updated."""
import json, sys
from net import fetch, DATA
B="https://www.gov.br/anp/pt-br/centrais-de-conteudo/"
MOV=B+"dados-abertos/dados-abertos-movimentacao-de-derivados-de-petroleo"
PAN=B+"paineis-dinamicos-da-anp/paineis-dinamicos-do-abastecimento/painel-dinamico-do-mercado-brasileiro-de-combustiveis-liquidos"
def go(rows,url,tag):
    seen=set()
    for r in rows:
        if r[2]!="200" or r[3] in seen: continue
        seen.add(r[3])
        s,h,b=fetch(f"http://web.archive.org/web/{r[0]}id_/{url}", DATA/"wb"/f"{tag}_{r[0]}.html")
        print(tag,r[0],s,len(b),flush=True)
go([r for r in json.load(open(DATA/"wb/cdx_paineis.json"))[1:] if r[1]==PAN],PAN,"pan")
go(json.load(open(DATA/"wb/cdx_movpage.json"))[1:],MOV,"mov")
