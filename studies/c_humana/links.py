"""Month pages named on the first (allowed) listing page of each file family: data/month_pages.csv"""
import re,csv,pathlib,html
H=pathlib.Path(__file__).resolve().parent/'data'; out=[]
for fam in ('plan','contract'):
    t=(H/f'{fam}_list.html').read_text(encoding='utf-8')
    for m in re.finditer(r'<a href="([^"?]*)"[^>]*>[^<]*</a>(?:(?!<a ).)*?Report Period</label>\s*(\d{4}-\d{2})',t,re.S):
        out.append((fam,m.group(2),html.unescape(m.group(1))))
out=sorted(set(out)); csv.writer(open(H/'month_pages.csv','w',newline='')).writerows([('family','month','page')]+out)
for fam in ('plan','contract'):
    k=[o for o in out if o[0]==fam]; print(fam,len(k),k[0][1],k[-1][1])
