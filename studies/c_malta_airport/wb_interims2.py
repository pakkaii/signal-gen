"""Second pass: fetch the interim reports for 2014, 2016 and 2018 from their December 2020 captures
(the 2019 copies were cut off at 1 MiB, or missing)."""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from net import fetch, DATA
out = DATA / "interim"
U = {
 2014: "20201201171423id_/https://mia-prod-s3-cdn.s3.amazonaws.com/wp-content/uploads/2016/03/J14_1319-MIA-2014-Interim-Financials-Report_FINAL.pdf",
 2016: "20201201170942id_/https://mia-prod-s3-cdn.s3.amazonaws.com/wp-content/uploads/2016/03/Interim-Report-2016.pdf",
 2018: "20201201174603id_/https://mia-prod-s3-cdn.s3.amazonaws.com/wp-content/uploads/2018/07/Interim-Report-2018.pdf",
}
for y, u in U.items():
    st, h, b = fetch("http://web.archive.org/web/" + u, out / f"interim_{y}.pdf", refresh=True)
    print(y, st, len(b), b[-8:])
