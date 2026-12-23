"""GAP traffic page: which report belongs to each quarter's last month. Only the report's file NAME is read (it often carries the date); the PDFs sit in a folder the robots file bars and are not opened."""
import pathlib, re, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import net
for y in range(2022, 2027):
    for m, es in (('03', 'Marzo'), ('06', 'Junio'), ('09', 'Septiembre'), ('12', 'Diciembre')):
        if f'{y}{m}' > '202609': continue
        s, h, b = net.fetch('https://www.aeropuertosgap.com.mx/en/traffic-report.html', net.DATA / f'gap/{y}_{m}.html', post=f'year={y}&month={es}&MM_Search=search'.encode())
        if s != 200: sys.exit(f'{s}: stop')
        print(y, m, re.findall(r'href="([^"]*/files/[^"]*)"', b.decode('utf-8', 'replace')), flush=True)
