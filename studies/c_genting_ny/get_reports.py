"""Downloads the quarterly reports 2012 to 2019 and 2022 to Q3 2026 from the company's own list, 10 s apart, a pause of a minute after every five. Stops at the first refusal."""
import re, html, pathlib, time, net
b = (net.DATA / "gm_q.html").read_text(encoding="utf8"); L = {}
for u in dict.fromkeys(html.unescape(x) for x in re.findall(r'href="(/assets/reports/quarterly/[^"]+\.pdf[^"]*)"', b)):
    m = re.search(r"/(\d)-q(\d{4})/", u); L.setdefault(f"{m.group(2)}Q{m.group(1)}", u)
n = 0
for q in sorted(L, reverse=True):
    if q < "2012Q1" or "2020" <= q[:4] <= "2021": continue
    d = net.DATA / "reports" / f"r{q}.pdf"
    if d.exists(): continue
    if n and n % 5 == 0: time.sleep(60)
    s, h, x = net.fetch("https://www.gentingmalaysia.com" + L[q], d); n += 1
    print(q, s, len(x), x[:4], flush=True)
    if s != 200: break
