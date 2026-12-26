"""Government press releases on bus fares and tolls (www.info.gov.hk) and a Legislative Council background brief (www.legco.gov.hk), 10 s apart."""
import net
net.DEFAULT_GAP = 10
B = "https://www.info.gov.hk/gia/general/"
for u in ["201104/19/P201104190164.htm", "201302/19/P201302190441_print.htm", "201406/10/P201406100536.htm", "201901/08/P2019010800351.htm", "202103/16/P2021031600477.htm", "202112/30/P2021123000226.htm",
          "202305/30/P2023053000399.htm", "202412/17/P2024121700500.htm", "202611/18/P2026111800164.htm"]:
    s, h, b = net.fetch(B + u, net.DATA / "fares" / u.split("/")[-1]); print(u, s, len(b), flush=True)
    if s in (401, 403, 429, 503): break
for u in ["yr2024/english/panels/tp/papers/tp20241122cb3-879-5-e.pdf", "yr18-19/english/panels/tp/papers/tp20190215cb4-519-5-e.pdf"]:
    s, h, b = net.fetch("https://www.legco.gov.hk/" + u, net.DATA / "fares" / u.split("/")[-1]); print(u, s, len(b), flush=True)
    if s in (401, 403, 429, 503): break
