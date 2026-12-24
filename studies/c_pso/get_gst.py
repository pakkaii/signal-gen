"""News of the monthly sales-tax rates on fuels, 2018-2019 (Mettis Global and Profit)."""
import re, sys, net
from art import text
net.DEFAULT_GAP = 12; sys.stdout.reconfigure(encoding='utf8')
A = """https://mettisglobal.news/fbr-cuts-sales-tax-on-petrol-and-high-speed-diesel
https://mettisglobal.news/fbr-raises-sales-tax-on-petrol-and-high-speed-diesel
https://mettisglobal.news/fbr-reduces-sales-tax-on-petroleum-products
https://mettisglobal.news/FBR-reduces-sales-tax-on-some-POL-products
https://profit.pakistantoday.com.pk/2018/11/06/decrease-in-sales-tax-on-petroleum-products-may-cause-rs60-billion-in-losses
https://profit.pakistantoday.com.pk/2019/01/04/finance-ministry-discreetly-imposes-rs20-93-per-litre-levy-on-pol-products
https://profit.pakistantoday.com.pk/2019/02/06/govt-discreetly-increases-levy-on-pol-products-by-rs22-per-litre
https://profit.pakistantoday.com.pk/2019/04/01/pol-prices-did-not-increase-much-due-to-tax-reduction
https://profit.pakistantoday.com.pk/2018/09/29/govt-maintains-petroleum-prices-for-october
https://profit.pakistantoday.com.pk/2018/11/30/govt-gives-two-rupee-relief-in-petrol-price
https://profit.pakistantoday.com.pk/2018/12/31/price-of-petrol-reduced-by-rs4-86-per-litre""".split()
for a in A:
    n = re.sub(r'\W+', '-', a.split('//')[1])[:90]
    s, h, b = net.fetch(a, net.DATA / f'gst/{n}.html'); t = re.sub(r'(?<=\d)\.(?=\d)', '·', text(b)); print('##', a, s)
    m = re.search(r'\w+ \d{1,2}, 20\d\d', t); print('date', m and m.group(0)); seen = set()
    for x in re.split(r'(?<=[.!?])\s+', t):
        if re.search(r'\d', x) and re.search(r'sales tax|GST|per ?cent|%|levy', x, re.I) and len(x) < 900 and x not in seen: seen.add(x); print(' -', x.replace('·', '.'), flush=True)
    if s in (401, 403, 418, 429): break
