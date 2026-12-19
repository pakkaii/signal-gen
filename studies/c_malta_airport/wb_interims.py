"""Download MIA's interim reports for 2014-2018 from Wayback Machine captures (raw files, id_ form).
MIA's stock-exchange notices for those halves only said the statements were approved, without figures."""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from net import fetch, DATA
out = DATA / "interim"; out.mkdir(parents=True, exist_ok=True)
U = {
 2014: "https://mia-prod-s3-cdn.s3.amazonaws.com/wp-content/uploads/2016/03/J14_1319-MIA-2014-Interim-Financials-Report_FINAL.pdf",
 2015: "https://mia-prod-s3-cdn.s3.amazonaws.com/wp-content/uploads/2016/03/Interim-Report-2015.pdf",
 2016: "https://mia-prod-s3-cdn.s3.amazonaws.com/wp-content/uploads/2016/03/Interim-Report-2016.pdf",
 2017: "https://mia-prod-s3-cdn.s3.amazonaws.com/wp-content/uploads/2016/03/Interim-Report-2017.pdf",
 2018: "https://miamain.blob.core.windows.net/wp-uploads/wp-content/uploads/2018/07/Interim-Report-2018.pdf",
}
for y, u in U.items():
    st, h, b = fetch("http://web.archive.org/web/2019id_/" + u, out / f"interim_{y}.pdf")
    print(y, st, len(b), b[:5])
