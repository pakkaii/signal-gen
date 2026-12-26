"""Interim reports of the group from its page at Nasdaq Baltic (personal, non-commercial copies), 10 s apart. Run after the freeze commit."""
import re, net
b = (net.DATA / "nbreports.html").read_text(encoding="utf8")
for y, q, f in re.findall(r'href="[^"]*/tkm/((?:20)\d\d)_q([1-4])_(en_[a-z]+_con[_0-9]*)\.pdf"', b):
    if not 2011 <= int(y) <= 2026: continue
    s, h, d = net.fetch(f"https://www.nasdaqbaltic.com/market/upload/reports/tkm/{y}_q{q}_{f}.pdf", net.DATA / "reports" / f"{y}_q{q}.pdf")
    print(y, q, s, len(d), flush=True)
    if s != 200: print("STOP"); break
