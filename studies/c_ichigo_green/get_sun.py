"""One page per station: the weather office's own table of monthly sunshine hours for every year since the start."""
from net import fetch, DATA
fetch("https://www.data.jma.go.jp/stats/etrn/select/prefecture.php?prec_no=50&block_no=&year=&month=&day=&view=", DATA / "jma_pref_50.html")
for p, b in ((17, 47435), (18, 47420), (20, 47417), (21, 47424), (21, 47423), (42, 47624), (91, 47940), (72, 47891), (73, 47887), (87, 47829), (50, 47654), (81, 47784)):
    s, h, x = fetch(f"https://www.data.jma.go.jp/stats/etrn/view/monthly_s3.php?prec_no={p}&block_no={b}&year=&month=&day=&view=p4", DATA / f"sun_{b}.html")
    print(b, s, len(x), flush=True)
    if s != 200: break
