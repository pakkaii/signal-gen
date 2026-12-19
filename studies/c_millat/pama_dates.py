"""When does PAMA post each month's figures? Lists Wayback Machine captures of PAMA's monthly PDFs (CDX prefix query on
pama.org.pk/wp-content/uploads/); the WordPress upload folder (year/month) and the first capture bound the posting date."""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from net import fetch, DATA
st, h, b = fetch("http://web.archive.org/cdx/search/cdx?url=pama.org.pk/wp-content/uploads/&matchType=prefix"
                 "&filter=original:.*\\.pdf.*&fl=timestamp,original&collapse=urlkey&limit=3000", DATA/'pama'/'cdx_uploads.txt')
print(st, len(b))
