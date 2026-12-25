"""Print the sensitivity pages of the slides (used only after the freeze)."""
import re,sys
sys.stdout.reconfigure(encoding='utf8')
import re,sys,subprocess,unicodedata
for d in sys.argv[2:]:
    print('===',d)
    raw=subprocess.run(['pdftotext','-layout','-enc','UTF-8',f'data/og/{d}_slides.pdf','-'],capture_output=True).stdout.decode('utf8','replace')
    for i,p in enumerate(raw.split('\f'),1):
        p=unicodedata.normalize('NFKC',p)
        if re.search(sys.argv[1],p):
            print('--p',i)
            for l in p.splitlines():
                if l.strip(): print(re.sub(' {3,}','  ',l)[:170])
