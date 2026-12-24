"""Hourly Ontario demand, yearly files. Copyright (c) 2004-2026 Independent Electricity System Operator, all rights reserved.
This information is subject to the Terms of Use set out in the IESO's website (www.ieso.ca)."""
import net
for y in range(2014, 2027):
    n = f'PUB_Demand_{y}.csv'; s, h, b = net.fetch('https://reports-public.ieso.ca/public/Demand/' + n, net.DATA / 'demand' / n); print(n, s, len(b), flush=True)
    if s != 200: break
