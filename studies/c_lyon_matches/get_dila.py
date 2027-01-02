"""Archive of company notices (DILA, open licence 2.0). get_dila.py idx 2014/11 ... | get_dila.py pdf FCACT..._yyyymmdd.pdf ... ; stops at the first refusal."""
import sys, re, net
B = "https://echanges.dila.gouv.fr/OPENDATA/AMF/ACT/"
for a in sys.argv[2:]:
    if sys.argv[1] == "idx":
        s, h, b = net.fetch(B + a + "/", net.DATA / "idx" / (a.replace("/", "_") + ".html"))
        print(a, s, len(re.findall(rb'href="FCACT', b)), flush=True)
    else:
        d = a.split("_")[1]; s, h, b = net.fetch(B + d[:4] + "/" + d[4:6] + "/" + a, net.DATA / "pdf" / a)
        print(a, s, len(b), flush=True)
    if s != 200: break
