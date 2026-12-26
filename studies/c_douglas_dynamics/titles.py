"""Release list from the saved list pages: date, id, title (no figures are printed: digits in titles other than years stay)."""
import re, html, csv
import net
rows={}
for f in sorted((net.DATA/"ir").glob("list_*.html")):
    t=f.read_text(encoding="utf-8",errors="replace")
    for m in re.finditer(r'<a[^>]+href="(https://ir\.douglasdynamics\.com/news-events/press-releases/detail/(\d+)/[^"]*)"[^>]*>(.*?)</a>',t,re.S):
        ti=re.sub(r"\s+"," ",html.unescape(re.sub("<[^>]+>"," ",m[3]))).strip()
        near=re.sub("<[^>]+>"," ",t[max(0,m.start()-700):m.start()])
        d=re.findall(r"([A-Z][a-z]{2,8}\.? \d{1,2}, 20\d\d)",near)
        if ti and (m[2] not in rows or not rows[m[2]][0]): rows[m[2]]=(d[-1] if d else "",ti,m[1])
for k in sorted(rows,key=int):
    print(k,rows[k][0],"|",rows[k][1])
print(len(rows))
