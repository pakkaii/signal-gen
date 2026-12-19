"""List Wayback Machine captures of PDF files on maltairport.com whose address mentions interim/half-year
reports (CDX API), to find MIA's interim reports for 2008-2018, which MIA's stock-exchange notices did not carry."""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from net import fetch, DATA
out = DATA / "wb"; out.mkdir(parents=True, exist_ok=True)
url = ("http://web.archive.org/cdx/search/cdx?url=maltairport.com/&matchType=domain&filter=mimetype:application/pdf"
       "&filter=original:.*[Ii]nterim.*&output=json&fl=timestamp,original,length&collapse=urlkey&limit=5000")
st, h, b = fetch(url, out / "cdx_interim.json")
print(st, len(b))
