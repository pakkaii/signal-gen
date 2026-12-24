import re, html, net, urllib.parse as up, subprocess, sys
L=list(dict.fromkeys(re.findall(r'href="([^"]+)"',open('data/hypo_press.html',encoding='utf-8',errors='replace').read())))
for p in ['20130716_PM_EUROPACE','20160415_PM_Trans','20191007','20230719','20160415_Hypoport-Ad','20241029','20160502_PM','20190513','20240506']:
    x=next(x for x in L if p in up.unquote(x)); u=up.quote(up.unquote(html.unescape(x)),safe=':/'); s,_,b=net.fetch(u,net.DATA/'peek'/f'hypo_{p}.pdf'); print(p,s,len(b),flush=True)
    subprocess.run(['pdftotext','-layout','-enc','UTF-8',str(net.DATA/'peek'/f'hypo_{p}.pdf')])
