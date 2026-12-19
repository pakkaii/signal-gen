"""List Wayback captures under MIA's file-storage hosts whose names mention 'nterim' (CDX prefix query)."""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from net import fetch
for host in ["mia-prod-s3-cdn.s3.amazonaws.com/wp-content/uploads/", "miamain.blob.core.windows.net/wp-uploads/", "www.maltairport.com/wp-content/uploads/"]:
    st, h, b = fetch("http://web.archive.org/cdx/search/cdx?url=" + host + "&matchType=prefix&filter=original:.*nterim.*&fl=timestamp,length,original&collapse=urlkey&limit=500")
    print(host, st); print(b.decode('utf-8', 'replace')[:3000])
