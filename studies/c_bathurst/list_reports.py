"""list_reports.py: turns Bathurst's announcement list (saved page) into data/list.csv: date, title, file."""
import re, html, csv, datetime as dt
t=open("data/asx.html",encoding="utf8").read(); A=[]
for b in re.split(r'<div class="row" data-type=',t)[1:]:
    d=re.search(r'date">\s*([A-Z][a-z]+ \d+, \d{4})',b); h=re.search(r'<h3>(.*?)</h3>',b,re.S); u=re.search(r'href="(/assets[^"]+)"',b)
    if d and h: A.append((dt.datetime.strptime(d.group(1),"%B %d, %Y").date().isoformat(),html.unescape(re.sub(r"\s+"," ",h.group(1))).strip(),u.group(1) if u else ""))
w=csv.writer(open("data/list.csv","w",newline="",encoding="utf-8")); w.writerow(["date","title","file"]); w.writerows(A)
