"""Two Chinese summaries of the Shanghai yearly reports (2013, 2014): the only yearly revenue under Chinese rules on HKEXnews for those years. Owner-reported permission."""
import net
for l, n in (('/listedco/listconews/sehk/2014/0328/ltn20140328053_c.pdf', '20140328_ltn20140328053_c.pdf'), ('/listedco/listconews/sehk/2015/0326/ltn201503261247_c.pdf', '20150326_ltn201503261247_c.pdf')):
    s, h, b = net.fetch('https://www1.hkexnews.hk' + l, net.DATA / 'extra' / n); print(s, n, len(b))
