"""After the rules: yearly reports (is a number planned for the year?), profit alerts (any revenue in them?), and the 2017 share-sale papers (January-March 2017). Same manners."""
import sys, net
B = "https://www1.hkexnews.hk/listedco/listconews/sehk/"
W = {"inside_2017-05-25": "2017/0525/ltn20170525833.pdf", "inside_2017-05-26": "2017/0526/ltn20170526177.pdf", "prospectus_summary_2017-07-04": "2017/0704/ltn20170704037.pdf",
     "alert_2018-01": "2018/0126/ltn20180126467.pdf", "alert_2019-04": "2019/0411/ltn201904111196.pdf", "alert_2020-04": "2020/0415/2020041501108.pdf", "alert_2023-01": "2023/0119/2023011900301.pdf", "alert_2023-08": "2023/0801/2023080101579.pdf",
     "annual_report_2016": "2017/0427/ltn201704272013.pdf", "annual_report_2017": "2018/0420/ltn20180420443.pdf", "annual_report_2018": "2019/0423/ltn20190423430.pdf", "annual_report_2023": "2024/0424/2024042400506.pdf",
     "annual_report_2024": "2025/0424/2025042400544.pdf", "annual_report_2025": "2026/0424/2026042401004.pdf", "zh_2017-07-13a": "2017/0713/ltn20170713017_c.pdf"}
for n, u in W.items():
    if sys.argv[1:] and n not in sys.argv[1:]: continue
    s, h, b = net.fetch(B + u, net.DATA / f"side/{n}.pdf"); print(n, s, len(b), flush=True)
    if s != 200 or b[:4] != b"%PDF": sys.exit("stop")
