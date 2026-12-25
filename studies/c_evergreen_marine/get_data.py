"""Inputs. OOIL annual reports (0316, HKEXnews, owner-reported permission of 21 Dec 2026) for the printed bunker share;
Taiwan dollar per US dollar, Federal Reserve H.10 (public domain). World Bank Pink Sheet of 2 Dec 2026 is copied from studies/c_matsuda/data."""
import net
O = {2013: '2014/0401/ltn20140401913', 2014: '2015/0401/ltn20150401963', 2015: '2016/0401/ltn20160401917',
     2016: '2017/0403/ltn201704031075', 2017: '2018/0406/ltn20180406585', 2018: '2019/0424/ltn20190424458'}
print(net.fetch('https://www.federalreserve.gov/releases/h10/hist/dat00_ta.htm', net.DATA / 'h10_twd.htm')[0])
for y, u in O.items():
    s, h, b = net.fetch(f'https://www1.hkexnews.hk/listedco/listconews/sehk/{u}.pdf', net.DATA / f'ooil/ar{y}.pdf'); print(y, s, len(b), flush=True)
