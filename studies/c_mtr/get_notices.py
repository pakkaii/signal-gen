"""Fare notices and profit warnings from HKEXnews (no segment revenue in them; read before the freeze)."""
import net
for u in ["2013/0326/ltn20130326288", "2013/0416/ltn20130416501", "2016/0323/ltn20160323065", "2016/0420/ltn20160420137", "2017/0321/ltn20170321434", "2023/0321/2023032100643",
          "2019/0718/ltn20190718137", "2020/0707/2020070700948", "2021/0119/2021011900868"]:
    s, h, b = net.fetch(f"https://www1.hkexnews.hk/listedco/listconews/sehk/{u}.pdf", net.DATA / "notices" / (u.split("/")[-1] + ".pdf")); print(u, s, len(b), flush=True)
