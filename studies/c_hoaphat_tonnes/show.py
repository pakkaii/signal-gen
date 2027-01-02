import sys,re; sys.stdout.reconfigure(encoding="utf-8")
from lst import items,H
K=re.compile(r"(?i)tấn|sản lượng|tiêu thụ|lợi nhuận|doanh thu|lãi|kinh doanh|sales|tons|profit|kết quả|triệu")
for p in sys.argv[1:]:
    L=[i for i in items(f"data/list{p}.html") if re.search(r"\d\d/\d\d/20\d\d \d\d:\d\d",i[3])]
    ds=[re.search(r"\d\d/\d\d/20\d\d",i[3]).group() for i in L]
    print("##",p,ds[0] if ds else "",ds[-1] if ds else "")
    for i in L:
        if K.search(i[3]): print("  ",H(i[3])[:190])
