"""Profit (Pakistan Today)'s monthly oil-sales news, addresses from its own sitemaps. Saves pages; prints digits masked."""
import re, sys, net
from art import text
net.DEFAULT_GAP = 12
sys.stdout.reconfigure(encoding='utf8')
K = r'oil-sales-down|fuel-sales-climb|monthly-oil-sales|omc-sales-volume|petroleum-salesy|petroleum-(product-)?sales-(decl|rise|drop|surge|in-pak|fall)|omcs-(record|experience)|omc-sales-|omc-volumes|oil-sales-(up-10|surge|fall-23|rise)|pakistans?-(omcs-(report|see)|petroleum-sales|oil-sales)|high-fuel-prices-keep|ex-fo-omc|lower-diesel'
if __name__ == '__main__':
    U = set()
    for f in (net.DATA / 'profit_sm').glob('*articles*.xml'):
        U |= {u for u in re.findall(r'<loc>([^<]*)', f.read_text(encoding='utf8')) if re.search(r'/20(18|2[3-6])/\d\d/\d\d/(' + K + ')', u) and not re.search('iran|india|prices-rise|saudi', u)}
    for u in sorted(U):
        d = '-'.join(u.split('/')[3:6]); s, h, b = net.fetch(u, net.DATA / f'art/profit_{d}_{u.split("/")[-1][:60]}.html')
        if s in (401, 403, 418, 429): print('STOP', s); break
        t = text(b); i = t.find('Must Read'); t = re.sub(r'\d', '#', t[:i if i > 0 else None]); print('##', d, u.split('/')[-1][:80], s, len(t), flush=True)
        for x in re.split(r'(?<=[a-z\)#%])\. ', t):
            if re.search('PSO|Pakistan State', x): print('   ', x.strip()[-600:], flush=True)
