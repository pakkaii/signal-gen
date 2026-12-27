"""Gate 1: when did the central bank put up each month's bank accounts? HEAD requests only: the web server's
Last-Modified time of the open-data file and the pdf. Stops at the first answer that is not 200."""
import sys, net
B = "https://www.bcra.gob.ar/archivos/Pdfs/PublicacionesEstadisticas/Entidades/"
for m in sys.argv[1:]:
    s, h, _ = net.fetch(B + m, head=True)
    print(m, s, h.get("Last-Modified") or h.get("last-modified"), h.get("Content-Length"), flush=True)
    if s != 200:
        break
