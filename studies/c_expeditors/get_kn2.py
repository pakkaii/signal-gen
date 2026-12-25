"""The full-year accounts of 2016 to 2018 (attached to the same dated releases): needed for October to December, the base of the next January to March."""
import net
for q, u in (('2016Q4', '374952/consolidatedfinancialstatements2016.pdf'), ('2017Q4', '517459/consolidatedfinancialstatements2017.pdf'), ('2018Q4', '660168/consolidatedfinancialstatements2018-370062.pdf')):
    print(q, net.fetch('https://newsroom.kuehne-nagel.com/download/' + u, net.DATA / f'kn/{q}fy.pdf')[0], flush=True)
