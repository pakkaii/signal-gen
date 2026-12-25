"""Five files on the operating-data page were replaced later. Copies of the page in the Internet Archive show the first uploads; these are fetched from the company's own site if still there."""
import net
FIRST = {'201612': ('2017-03', '20170315071910499'), '201712': ('2018-02', '20180213060126542'), '202206': ('2022-08', '20220812040128186'), '202406': ('2024-07', '20240712060710273'), '202512': ('2026-02', '20260213024606332')}
for m, (d, n) in FIRST.items():
    s, h, b = net.fetch(f'https://www.cmport.com.hk/UpFiles/bpic/{d}/{n}.pdf', net.DATA / f'first/{m}.pdf'); print(m, s, len(b), {k: v for k, v in h.items() if k.lower() == 'last-modified'})
