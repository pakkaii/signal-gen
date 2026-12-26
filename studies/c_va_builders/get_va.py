"""Downloads the VA lender files the rules need (addresses are read from the two saved list pages, none guessed).
Quarterly files October 2015 to December 2019 and October to December 2022; monthly files January 2023 to September 2026.
Stops at the first answer that is not 200."""
import html, re, sys
from urllib.parse import urljoin
import net
MON = {m: i + 1 for i, m in enumerate("jan feb mar apr may jun jul aug sep oct nov dec".split())}
def wanted():
    out = {}
    for f in ("lender_statistics.html", "archive.html"):
        t = (net.DATA / "idx" / f).read_text("utf8", "replace")
        for m in re.finditer(r'<a [^>]*href="([^"]+)"[^>]*>(.*?)</a>', t, re.S | re.I):
            u = urljoin("https://www.benefits.va.gov/HOMELOANS/", m.group(1))
            lab = re.sub(r"<[^>]+>|\s+", " ", html.unescape(m.group(2))).strip()
            k = None
            if (x := re.match(r"FY (\d{4}) (\w+) Lender Loan Volume", lab)) and x.group(2)[:3].lower() in MON:
                fy, mo = int(x.group(1)), MON[x.group(2)[:3].lower()]
                k = f"{fy - (mo >= 10)}-{mo:02d}"
                if not "2023-01" <= k <= "2026-09": k = None
            elif x := re.match(r"FY (\d{4}) (\d)\w\w Qtr Lender", lab): k = (int(x.group(1)), int(x.group(2)))
            elif lab.startswith("4th Quarter FY 2017"): k = (2017, 4)
            elif x := re.search(r"/(\d)qtr_(\d{4})_purchase\.pdf$", u): k = (int(x.group(2)), int(x.group(1)))
            if isinstance(k, tuple):
                fy, q = k
                if k == (2017, 4) and u.endswith(".pdf"): continue
                k = f"{fy - (q == 1)}Q{(q + 2) % 4 + 1}"
                if not ("2015Q4" <= k <= "2019Q4" or k == "2022Q4"): k = None
            if k: out[k] = u
    return dict(sorted(out.items()))
if __name__ == "__main__":
    w = wanted(); print(len(w))
    for k, u in w.items():
        if "--list" in sys.argv: print(k, u); continue
        s, h, b = net.fetch(u, net.DATA / "va" / (k + "." + u.rsplit(".", 1)[1]))
        print(k, s, len(b), h.get("Last-Modified", ""), flush=True)
        if s != 200: break
