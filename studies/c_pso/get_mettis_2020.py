"""Mettis Global's 2020 monthly news: read only for the year-ago (2019) figures printed in it (rule 4 of the tonnes order in frozen_choices.json)."""
import re, sys, net
from get_mettis import body
net.DEFAULT_GAP = 12; sys.stdout.reconfigure(encoding='utf8')
A = """omcs-pso-turns-out-to-be-a-key-gainer-in-december
omcs-pso-leads-the-chart-by-posting-6yoy-rise-in-total-sales
omcs-hascol-witnesses-the-highest-decline-in-sales-among-its-peers
omcs-pso-faces-the-most-heat-of-lockdown-both-sales-and-market-share-decline
omcs-pso-posts-muted-performance-despite-strong-rebound-in-hsd-demand
omcs-on-recovery-road-volumes-surge-in-may20-as-restrictions-eased
omcs-pso-remains-predominant-in-upturning-industrys-volume
omcs-volumetric-sales-improved-on-the-back-of-higher-fo-based-power-generation
omcs-upturn-continues-with-21-yoy-growth
omc-sales-up-by-2-yoy-in-sept20-on-increased-fo-demand-from-ipps
omcs-continue-double-digit-growth-in-december""".split()
for a in A:
    s, h, b = net.fetch('https://mettisglobal.news/' + a, net.DATA / f'art/{a}.html')
    t = re.sub(r'Related News.*', '', re.sub(r'^.*?Google 0:00 1x 2x', '', body(b)).split('Copyright Mettis')[0]); print('##', a, s); print(t[:3800], flush=True)
    if s in (401, 403, 418, 429): break
