"""Three OOIL notices of early 2013 (they carry 2011Q4 to 2013Q2), added to the local table of 53 notices read by studies/c_cosco. HKEXnews, on permission the owner reported (21 December 2026), not seen by us."""
import net
for q, f in (('2012Q4', '2013/0122/ltn20130122015'), ('2013Q1', '2013/0426/ltn20130426410'), ('2013Q2', '2013/0719/ltn20130719133')):
    print(q, net.fetch(f'https://www1.hkexnews.hk/listedco/listconews/sehk/{f}.pdf', net.DATA / f'oocl/{q}.pdf')[0])
