"""Looks at four other public AESO reports for one month (January 2025), to see whether must-run orders show by plant. Stops at the first answer that is not 200."""
from net import fetch, DATA
B = "http://ets.aeso.ca/ets_web/ip/Market/Reports/"
for n in ("DDSMarketReportServlet", "HistoricalTMRPriceReportServlet", "UnitCommitmentReportServlet", "UCSettlementSummaryReportServlet"):
    s, h, b = fetch(f"{B}{n}?beginDate=01012025&endDate=01312025&contentType=csv", DATA / f"aeso/look_{n}.csv")
    print(n, s, len(b), b[:600].decode("utf8", "replace"), flush=True)
    if s != 200: break
