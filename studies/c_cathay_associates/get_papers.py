"""Older results papers from Hong Kong's exchange (owner-reported written permission of 21 December 2026), one at a time, 10 s apart; stops for good at the first refusal."""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import net
B = "https://www1.hkexnews.hk/listedco/listconews/sehk/"
P = {"airchina_results": ["2009/1027/ltn20091027660", "2010/0422/ltn20100422961", "2010/0422/ltn20100422963", "2010/1028/ltn20101028774", "2011/0329/ltn20110329885", "2011/0428/ltn20110428949",
                          "2011/1027/ltn20111027648", "2012/0327/ltn201203271629", "2012/0426/ltn201204261367", "2012/1030/ltn20121030704", "2013/0326/ltn201303261058", "2013/0425/ltn201304251386", "2013/1029/ltn20131029719"],
     "cathay_results": ["2010/0310/ltn20100310087", "2010/0804/ltn20100804262"], "cathay_alerts": sys.argv[1:]}
import pdfplumber
for k, v in P.items():
    for u in v:
        n = f"{k}_{u[:4]}{u[5:9]}_{u.split('/')[-1]}"
        s, h, b = net.fetch(B + u + ".pdf", net.DATA / "pdf" / (n + ".pdf")); print(n, s, len(b), flush=True)
        if s != 200: sys.exit("stopped")
        t = net.DATA / "txt" / (n + ".txt")
        if not t.exists():
            with pdfplumber.open(net.DATA / "pdf" / (n + ".pdf")) as d: t.write_text("\n".join(f"#### page {i + 1}\n" + (p.extract_text() or "") for i, p in enumerate(d.pages)), encoding="utf8")
