"""Print matching lines of the figure tables or slides, columns kept (after the freeze only): tab.py KIND REGEX DATE..."""
import subprocess,re,unicodedata,sys
sys.stdout.reconfigure(encoding='utf8')
k,rx=sys.argv[1:3]
for d in sys.argv[3:]:
    raw=subprocess.run(['pdftotext','-layout','-enc','UTF-8',f'data/og/{d}_{k}.pdf','-'],capture_output=True).stdout.decode('utf8','replace')
    print("==",d,k)
    for i,p in enumerate(raw.split('\f'),1):
        for l in unicodedata.normalize('NFKC',p).splitlines():
            if re.search(rx,l): print(i,re.sub(' {2,}','  ',l)[:190])
