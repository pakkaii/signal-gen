"""Ordinary profit year to date: shows candidate numbers beside the words in the slides (after the first score)."""
import csv,re,subprocess,unicodedata,sys
sys.stdout.reconfigure(encoding='utf8')
for r in csv.DictReader(open('lag.csv',encoding='utf8')):
    k=r['release'].replace('-',''); kind='detail' if 'from the figure tables;' in r['note'] else 'slides'
    t=unicodedata.normalize('NFKC',subprocess.run(['pdftotext','-layout','-enc','UTF-8',f'data/og/{k}_{kind}.pdf','-'],capture_output=True).stdout.decode('utf8','replace'))
    L=[re.sub(' {2,}',' ',l.strip())[:95] for l in t.splitlines() if re.search('経常利益',l) and re.search(r'\d{3}',l) and not re.search('変動する|控除|除く|に対',l)]
    print(r['release'],' ## '.join(L[:3]))
