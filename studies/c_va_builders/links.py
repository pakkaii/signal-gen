"""Lists the links to lender volume files on the two saved VA pages."""
import re,html,pathlib
from urllib.parse import urljoin
D=pathlib.Path(__file__).parent/"data"/"idx"
for f,b in (("lender_statistics.html","https://www.benefits.va.gov/HOMELOANS/lender_statistics.asp"),("archive.html","https://www.benefits.va.gov/HOMELOANS/lender-statistics-qtr-reports-archive.asp")):
    t=(D/f).read_text("utf8","replace")
    print("==",f)
    for m in re.finditer(r'<a [^>]*href="([^"]+)"[^>]*>(.*?)</a>',t,re.S|re.I):
        u=m.group(1)
        if re.search(r'\.(xlsx?|pdf|csv)$',u,re.I): print(re.sub(r'<[^>]+>|\s+',' ',html.unescape(m.group(2))).strip()[:60],'|',urljoin(b,u))
