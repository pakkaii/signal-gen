"""Dated proof of posting for 2016 to 2019: Internet Archive copies of Eurocontrol's service-units page (its own 'published' date
and the month it covers), then copies of the monthly files it links. early_postings.py pages|files"""
import re, sys, net
sys.stdout.reconfigure(encoding="utf-8")
A = "https://web.archive.org/web/"; OLD = "http://www.eurocontrol.int/publications/en-route-service-units-monitoring"; NEW = "https://www.eurocontrol.int/publication/en-route-service-units-monitoring"
if sys.argv[1] == "pages":
    for d in ["20161020", "20170120", "20170420", "20170720", "20171020", "20180120", "20180420", "20180720", "20181020", "20190120", "20190420", "20190720", "20191020", "20200120"]:
        s, h, b = net.fetch(f"{A}{d}id_/{NEW if d >= '20190701' else OLD}", net.DATA / f"pages/post_{d}.html")
        if s != 200: print(d, s, flush=True); sys.exit() if s in (401, 403, 429, 503) else None; continue
        t = b.decode("utf-8", "replace"); x = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", t))
        m = re.search(r"Published on (\d+ \w+ \d{4})", x) or re.search(r"Monitoring (\d+ \w+ \d{4})", x)
        print(d, "|", m[1] if m else None, "|", sorted(set(re.findall(r'href="([^"]*monthly-monitoring[^"]*)"', t))), flush=True)
else:
    for d, u, n in [("20180301", "http://www.eurocontrol.int/sites/default/files/publication/files/12-2016-monthly-monitoring-of-traffic.xls", "mon_2016_12.xls"),
                    ("20191115", "https://www.eurocontrol.int/sites/default/files/2019-11/10-2019-monthly-monitoring-service-units.xls", "mon_2019_10.xls"),
                    ("20171001", "http://www.eurocontrol.int/sites/default/files/publication/files/09-2017-monthly-monitoring-of-traffic.xls", "mon_2017_09.xls"),
                    ("20190801", "https://www.eurocontrol.int/sites/default/files/2019-07/06-2019-monthly-monitoring-traffic.xls", "mon_2019_06.xls")]:
        s, h, b = net.fetch(f"{A}{d}id_/{u}", net.DATA / n); print(n, s, len(b), {k: v for k, v in h.items() if k.lower() in ("last-modified", "x-archive-orig-last-modified", "memento-datetime")}, flush=True)
        if s in (401, 403, 429, 503): sys.exit()
