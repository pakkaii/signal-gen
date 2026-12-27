"""The first file for April to June 2017 is a picture without text; the exchange's list also has a second English file for that quarter."""
import net
s, h, b = net.fetch("https://nasdaqbaltic.com/market/upload/reports/vlp/2017_q2_en_eur_00.pdf", net.DATA / "layout/vlp_2017Q2_00.pdf")
print(s, len(b))
