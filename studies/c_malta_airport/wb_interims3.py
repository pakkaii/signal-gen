"""Third pass: the 2016 interim report from the 2022 capture under www.maltairport.com (earlier copies cut at 1 MiB)."""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from net import fetch, DATA
st, h, b = fetch("http://web.archive.org/web/20221207005637id_/https://www.maltairport.com/wp-content/uploads/2016/03/Interim-Report-2016.pdf",
                 DATA / "interim" / "interim_2016.pdf", refresh=True)
print(st, len(b), b[-8:])
