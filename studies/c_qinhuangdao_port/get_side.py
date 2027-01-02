"""Side papers needed for the rules: one annual report of 2020 to 2023 (is there a yearly plan?), and the notices of purchases and sales. Same manners as get_data.py."""
import sys, net
B = "https://www1.hkexnews.hk/listedco/listconews/sehk/"
W = {"annual_report_2021": "2022/0427/2022042700810.pdf", "sale_2017-05": "2017/0517/ltn20170517639.pdf", "capital_2018-11": "2018/1119/ltn20181119465.pdf",
     "sale_2024-04": "2024/0426/2024042604189.pdf", "sale_2024-05": "2024/0523/2024052301469.pdf", "sale_2024-09": "2024/0905/2024090501780.pdf", "sale_2024-10": "2024/1016/2024101600717.pdf"}
for n, u in W.items():
    s, h, b = net.fetch(B + u, net.DATA / f"side/{n}.pdf"); print(n, s, len(b), flush=True)
    if s != 200 or b[:4] != b"%PDF": sys.exit("stop")
