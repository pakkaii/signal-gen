"""Fetches candidates one by one until one is an OL Groupe notice."""
import sys, re, net, scan
B = "https://echanges.dila.gouv.fr/OPENDATA/AMF/ACT/"
for a in sys.argv[1:]:
    d = a.split("_")[1]; f = net.DATA / "pdf" / f"FCACT{a}.pdf"
    s, h, b = net.fetch(f"{B}{d[:4]}/{d[4:6]}/FCACT{a}.pdf", f)
    if s != 200: print(a, s); break
    t = scan.text(f); ok = len(re.findall("OL Groupe|Olympique Lyonnais", t, re.I)) > 2
    print(a, len(b), "OL" if ok else "-", re.sub(r"\d", "#", re.sub(r"\s+", " ", t[:110])), flush=True)
    if ok: break
