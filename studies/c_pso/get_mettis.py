"""Mettis Global's monthly oil-sales news, addresses from its own sitemaps (2025-11 on: from a web search). Saves pages; prints digits masked."""
import re, sys, net
from art import text
net.DEFAULT_GAP = 12
sys.stdout.reconfigure(encoding='utf8')
A = """fuel-sales-disappoint-in-june-2018
oil-sales-hit-a-7-year-low-with-pso-and-hascol-worst-hit
oil-sales-reach-a-four-year-low
petroleum-product-sales-decline-by-30-percent-yoy-in-7mfy19
apl-outperforms-its-peers-in-terms-of-volumetric-growth
oil-marketing-companies-lose-volumes-to-unfavorable-economic-environment
pol-sales-dive-by-29-thanks-to-slackening-economic-activity
omcs-rich-gone-broke
omcs-review-pso-records-the-highest-sale-of-pol-products-during-october
omcs-review-pso-records-the-highest-sales-of-pol-products-up-by-21yoy-in-november
omcs-pso-turns-out-to-be-a-key-gainer-in-december
omcs-pso-leads-the-chart-by-posting-6yoy-rise-in-total-sales
omcs-hascol-witnesses-the-highest-decline-in-sales-among-its-peers
omcs-pso-faces-the-most-heat-of-lockdown-both-sales-and-market-share-decline
oil-sales-plunge-by-34-yoy-to-1-01-mts-in-september
oil-sales-rises-by-25-mom-to-1-26-mts-in-october
oil-sales-surge-9-mom-to-1-37-mts-in-november
oil-sales-fall-10-mom-to-1-24-mts-in-december
oil-sales-rise-12-mom-to-1-38-mts-in-january
oil-sales-drop-19-mom-to-1-12-mts-in-february
oil-sales-rise-3-mom-to-1-15-mts-in-march-2024
oil-sales-drop-6-yoy-to-1-10-mts-in-april-2024
oil-sales-rise-7-yoy-to-1-39-mts-in-may-2024
oil-sales-fall-to-lowest-in-almost-two-decades
oil-sales-fall-11-4-yoy-to-1-2m-mts-in-july-2024
oil-sales-fall-13-5-in-august
oil-sales-jump-20-in-sep
oil-sales-jump-18-in-oct
oil-sales-rise-15-to-1-58m-mts-in-nov
pso-market-share-hits-8-month-high-in-nov
oil-sales-rise-3-to-1-28m-mts-in-dec
pakistans-omcs-sales-surge-8-mom-in-january-reaching-1-4mn-tons
pakistans-omc-sales-drop-18-mom-in-feb-2025-see-2-yoy-growth
pakistans-omcs-sales-rise-7-mom-in-march-2025-up-5-yoy
pakistans-omcs-sales-rise-20-mom-in-april-2025-up-32-yoy
pakistans-omc-sales-rise-5-mom-in-may-2025-up-10-yoy
Pakistans-OMC-sales-rise-2-MoM-in-May-2025-up-8-YoY-53542
Pakistans-OMC-sales-drop-22-MoM-in-July-2025-up-2-YoY-54221
Pakistans-OMC-sales-rise-6-MoM-in-Aug-2025-up-7-YoY-54929
Pakistans-petroleum-sales-rise-6-in-first-quarter-of-FY26-55659
Pakistans-OMCs-sales-rise-9-MoM-in-October-2025-56428
OMC-sales-rise-6-YoY-in-December-2025-57603
OMC-sales-rise-13-MoM-in-March-2026-59410
OMC-sales-rise-7-MoM-in-June-2026-61517
OMC-sales-jumps-7-MoM-in-September-2026-63915
OMC-sales-decline-1-YoY-to-over-1m-tons-in-Nov26-65377""".split()
def body(b):
    t = text(b); m = re.search(r'PM GMT\+05:00|AM GMT\+05:00', t); t = t[m.end():] if m else t
    e = t.find('Copyright Mettis Link News'); return t[:e if e > 0 else 6000]
if __name__ == '__main__':
    for a in A:
        s, h, b = net.fetch('https://mettisglobal.news/' + a, net.DATA / f'art/{a}.html')
        if s in (401, 403, 418, 429): print('STOP', s); break
        t = re.sub(r'\d', '#', body(b)); print('##', a, s, len(t), flush=True)
        for x in re.split(r'(?<=[a-z\)#%])\. ', t):
            if re.search('PSO|Pakistan State', x): print('   ', x.strip()[:700], flush=True)
