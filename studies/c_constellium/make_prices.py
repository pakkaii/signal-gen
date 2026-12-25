"""prices.csv (World Bank aluminium, ECB dollars per euro, monthly), duty.csv, us_share.csv."""
import csv, openpyxl
ws = openpyxl.load_workbook("data/CMO-Historical-Data-Monthly.xlsx", read_only=True, data_only=True)["Monthly Prices"]
R = list(ws.iter_rows(values_only=True))
c = [i for i, x in enumerate(R[4]) if x == "Aluminum"][0]
al = {f"{r[0][:4]}-{r[0][5:]}": r[c] for r in R if r[0] and len(str(r[0])) == 7 and str(r[0])[4] == "M"}
fx = {r["TIME_PERIOD"]: float(r["OBS_VALUE"]) for r in csv.DictReader(open("data/ecb_usd.csv", encoding="utf-8"))}
def out(f, h, rows):
    w = csv.writer(open(f, "w", newline="", encoding="utf-8")); w.writerow(h); w.writerows(rows); print(f, len(rows), rows[-1])
out("prices.csv", ["month", "lme_usd", "usd_per_eur"], [[m, round(float(al[m]), 2), round(fx[m], 5)] for m in sorted(al) if m in fx])
FR = "https://www.federalregister.gov/d/"
out("duty.csv", ["start", "rate", "signed", "source"], [
    ["2000-01-01", 0, "", "no Section 232 duty"],
    ["2018-03-23", .10, "2018-03-08", FR + "2018-05477"],
    ["2025-03-12", .25, "2025-02-10", FR + "2025-02832"],
    ["2025-06-04", .50, "2025-06-03", FR + "2025-10524"]])
Q = "https://web.quartr.com/m/sources/"
S = [  # year, printed, US revenue by destination, total, unit, link, note
    [2014, "2015-04-24", 524, 3666, "EUR", Q + "s71257613962", ""],
    [2015, "2016-04-18", 1677, 5153, "EUR", Q + "s47100904305", ""],
    [2016, "2017-03-21", 1511, 4743, "EUR", Q + "s44085206605", "read in the 2017 report's comparison column"],
    [2017, "2018-03-12", 1691, 5237, "EUR", Q + "s44085206605", ""],
    [2018, "2019-03-11", 1897, 5686, "EUR", Q + "s59296335260", "read in the 2019 report's comparison column"],
    [2019, "2020-03-09", 2175, 5907, "EUR", Q + "s59296335260", ""],
    [2020, "2021-03-17", 1941, 4883, "EUR", Q + "s71103262107", "read in the 2021 report's comparison column"],
    [2021, "2022-03-14", 2335, 6152, "EUR", Q + "s71103262107", ""],
    [2022, "2023-03-14", 2823, 8120, "EUR", Q + "s74738606403", "read in the 2023 report's comparison column"],
    [2023, "2024-03-18", 2532, 7239, "EUR", Q + "s74738606403", ""],
    [2024, "2025-02-28", 2472, 7335, "USD", Q + "s72171121630", "read in the 2025 report's comparison column"],
    [2025, "2026-02-25", 3308, 8449, "USD", Q + "s72171121630", ""]]
out("us_share.csv", ["year", "printed", "us_revenue", "total_revenue", "unit", "link", "note", "us_share"], [r + [round(r[2] / r[3], 4)] for r in S])
