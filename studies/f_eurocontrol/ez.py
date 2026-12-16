import sys, pathlib
H=pathlib.Path(__file__).resolve().parent; sys.path.insert(0,str(H.parent/'f_airlines')); sys.path.insert(0,str(H.parent/'f_korea_exporters'))
import net, pdftext, re; net.LOG=H/'requests_log.csv'; net.HERE=H
B='https://s203.q4cdn.com/522538739/files/'
for n,u in {'fy26.pdf':'content_files/FY26-RNS-FINAL.pdf','h1_22.pdf':'doc_financials/2022/q2/h1-22-trading-update.pdf','fy22.pdf':'doc_financials/2022/q4/2022-fy-results-release.pdf'}.items():
    s,h,b=net.fetch(B+u,H/'data/easyjet'/n); print('\n#####',n,s,len(b),h.get('Last-Modified'))
    t='\n'.join(pdftext.extract(str(H/'data/easyjet'/n))); (H/'data/easyjet'/(n+'.txt')).write_text(t,encoding='utf-8')
    for m in re.finditer(r'(?i)seats flown|passengers \(|capacity',t): print('..',t[max(0,m.start()-60):m.end()+170].replace('\n','|'))
