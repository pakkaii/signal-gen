"""List Wayback captures (timestamp, status, length) of given file addresses, exact match (cheap CDX query)."""
import pathlib, sys, urllib.parse
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from net import fetch
for u in sys.argv[1:]:
    st, h, b = fetch("http://web.archive.org/cdx/search/cdx?fl=timestamp,statuscode,length,original&url=" + urllib.parse.quote(u, safe=""))
    print(u.rsplit('/', 1)[-1], st); print(b.decode()[:1500])
