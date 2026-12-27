import glob,re
for f in sorted(glob.glob('data/docs/*_r_*.txt')):
    t=open(f,encoding='utf-8').read(); pg='?'
    out=[]
    for l in t.split('\n'):
        m=re.match(r'\[page (\d+)\]',l)
        if m: pg=m[1]
        if re.match(r'(?i)(revenue|turnover)\s.*\d{2,3},\d{3}',l): out.append(f'p{pg}: {l[:90]}')
    print(f[10:], ' || '.join(out[:3]))
