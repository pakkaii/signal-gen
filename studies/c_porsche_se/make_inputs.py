"""Writes pse.csv, vw.csv, guidance.csv: figures typed from the reports, first prints, year to date, EUR million. Links per value."""
import csv
DOC = {r["period"]: r["link"] for r in csv.DictReader(open("documents.csv", encoding="utf-8"))}
# period, VW at-equity result (after purchase-price effects, one-time gains out), group result after tax (adjusted from 2024Q4 on), capital share last printed, release date, date source, note
CAL, Q = "calendar in Porsche SE's previous report", "Quartr event list"
PSE = [
 ("2017Q1", 1007, 986, "", "2017-05-15", "assumed (middle of May)", "investment in Volkswagen as printed"),
 ("2017Q2", 1950, 1903, "", "2017-07-31", CAL, "investment in Volkswagen as printed"),
 ("2017Q3", 2255, 2195, "", "2017-11-07", CAL, "investment in Volkswagen as printed"),
 ("2017Q4", 3412, "", 30.8, "2018-03-20", CAL, "3,495 - 85 = 3,410 with INRIX, which is minus 2"),
 ("2018Q1", 967, 951, "", "2018-05-15", CAL, "990 - 23"),
 ("2018Q2", 1939, 1904, 30.8, "2018-08-10", CAL, "1,982 - 43; almost only Volkswagen"),
 ("2018Q3", 2740, 2672, "", "2018-11-20", CAL, "2,801 - 62 = 2,739 with INRIX; Volkswagen 2,740 in the text"),
 ("2018Q4", 3550, 3473, 30.87, "2019-03-19", CAL, "3,632 - 82; one-time gain of 79 on new shares left out"),
 ("2019Q1", 894, 1141, "", "2019-05-17", CAL, "910 - 16; one-time gain of 265 on new shares left out"),
 ("2019Q2", 2095, 2381, 31.3, "2019-08-07", CAL, "2,150 - 55; one-time gain of 326 left out"),
 ("2019Q3", 3262, 3523, "", "2019-11-12", CAL, "3,333 - 71; one-time gain of 326 left out"),
 ("2019Q4", 4083, 4408, 31.3, "2020-03-19", Q, "4,172 - 89; one-time gain of 322 left out"),
 ("2020Q1", 109, 99, "", "2020-05-12", CAL, "127 - 18"),
 ("2020Q2", -417, -329, "", "2020-08-10", CAL, "minus 380 - 37; one-time gain of 126 left out"),
 ("2020Q3", 379, 437, "", "2020-11-10", CAL, "431 - 52; one-time gain left out"),
 ("2020Q4", 2524, 2624, 31.4, "2021-03-23", "assumed (report signed 10 March, Quartr event 21 March)", "2,614 - 90, from the year-ago column of the 2021 report; one-time gain left out; the 31.4% is from the 2021 report"),
 ("2021Q1", 1003, 995, "", "2021-05-19", CAL, "1,018 - 15"),
 ("2021Q2", 2514, 2464, "", "2021-08-10", CAL, "2,544 - 30"),
 ("2021Q3", 3366, 3299, "", "2021-11-09", CAL, "3,411 - 45"),
 ("2021Q4", 4628, 4566, 31.4, "2022-03-29", Q, "4,660 - 32"),
 ("2022Q1", 2044, 2130, "", "2022-05-11", Q, "2,058 - 15; printed 2,044"),
 ("2022Q2", 3212, 3239, 31.9, "2022-08-08", CAL, "3,250 - 38; one-time minus 108 from buying and selling shares left out"),
 ("2022Q3", 3805, 4029, "", "2022-11-08", CAL, "3,863 - 58; one-time minus 108 left out"),
 ("2022Q4", 4631, 4787, 31.9, "2023-03-23", Q, "4,683 - 52; one-time minus 108 left out"),
 ("2023Q1", 1336, 1265, "", "2023-05-15", Q, "printed"),
 ("2023Q2", 2365, 2308, 31.9, "2023-08-08", CAL, "thereof Volkswagen AG"),
 ("2023Q3", 3599, 3801, "", "2023-11-13", CAL, "thereof Volkswagen AG"),
 ("2023Q4", 4849, 5096, 31.9, "2024-03-20", Q + " (the calendar says 21 March)", "thereof Volkswagen AG"),
 ("2024Q1", 1011, 1068, "", "2024-05-14", CAL, "thereof Volkswagen AG"),
 ("2024Q2", 1991, 2132, 31.9, "2024-08-13", CAL, "thereof Volkswagen AG"),
 ("2024Q3", 2366, 2507, "", "2024-11-13", CAL, "thereof Volkswagen AG"),
 ("2024Q4", 2961, 3151, 31.9, "2025-03-26", CAL, "ongoing, thereof Volkswagen AG"),
 ("2025Q1", 469, 484, "", "2025-05-14", CAL, "ongoing, thereof Volkswagen AG"),
 ("2025Q2", 1155, 1110, 31.9, "2025-08-13", CAL, "ongoing, thereof Volkswagen AG"),
 ("2025Q3", 1723, 1594, "", "2025-11-11", CAL, "ongoing, thereof Volkswagen AG"),
 ("2025Q4", 2770, 2894, 31.94, "2026-03-26", CAL, "ongoing, thereof Volkswagen AG"),
 ("2026Q1", 403, 382, "", "2026-05-13", CAL, "ongoing, thereof Volkswagen AG"),
 ("2026Q2", 803, 949, 31.9, "2026-08-07", CAL, "ongoing, thereof Volkswagen AG"),
 ("2026Q3", 809, 930, "", "2026-11-10", CAL, "ongoing, thereof Volkswagen AG")]
U = "https://web.quartr.com/m/sources/"
FP, YC = "first print", "year-ago column of the 2019 report"
# period, result attributable to shareholders, goodwill write-down net of minorities, date, date source, page link, kind, note
E = "Quartr event list"; UN = "from memory, unverified"
F = "Quartr event list; the file's own time stamp is the same morning"
VW = [
 ("2018Q1", 3221, 0, "2018-04-26", UN, "s71727066710", YC, ""), ("2018Q2", 6452, 0, "2018-08-01", UN, "s77217672178", YC, ""),
 ("2018Q3", 9118, 0, "2018-10-30", "Porsche SE's Q3 2018 statement names 30 October 2018 as Volkswagen's reporting date", "s82237747488", YC, ""),
 ("2018Q4", 11827, 0, "2019-03-12", "Quartr lists a results event that day", "s81108866550", YC, ""),
 ("2019Q1", 2912, 0, "2019-05-02", E, "s71727066710", FP, ""), ("2019Q2", 6875, 0, "2019-07-25", E, "s77217672178", FP, ""),
 ("2019Q3", 10664, 0, "2019-10-30", E, "s82237747488", FP, ""), ("2019Q4", 13346, 0, "2020-03-17", E, "s81108866550", FP, ""),
 ("2020Q1", 405, 0, "2020-04-29", E, "s48398800335", FP, ""), ("2020Q2", -1201, 0, "2020-07-30", E, "s78893581110", FP, ""),
 ("2020Q3", 1382, 0, "2020-10-29", E, "s76551045816", FP, ""), ("2020Q4", 8334, 0, "2021-03-16", E, "s59068106598", FP, ""),
 ("2021Q1", 3244, 0, "2021-05-06", E, "s76660790944", FP, "year-ago column of the Q1 2022 report, same as 8,104 less 4,860"),
 ("2021Q2", 8104, 0, "2021-07-29", E, "s51441007311", FP, "10,865 less 2,761 in the Q3 2021 report"),
 ("2021Q3", 10865, 0, "2021-10-28", E, "s51441007311", FP, ""), ("2021Q4", 14843, 0, "2022-03-15", E, "s65187077702", FP, ""),
 ("2022Q1", 6555, 0, "2022-05-04", E, "s76660790944", FP, ""), ("2022Q2", 10296, 0, "2022-07-28", F, "s54848913522", FP, ""),
 ("2022Q3", 12253, 0, "2022-10-28", F, "s57475699007", FP, ""), ("2022Q4", 14867, 0, "2023-03-14", E, "s69198290085", FP, ""),
 ("2023Q1", 4209, 0, "2023-05-04", F, "s85357364030", FP, ""), ("2023Q2", 7459, 0, "2023-07-27", F, "s58332247892", FP, ""),
 ("2023Q3", 11348, 0, "2023-10-26", F, "s60186431779", FP, ""), ("2023Q4", 16013, 0, "2024-03-13", E, "s76388329049", FP, ""),
 ("2024Q1", 3266, 0, "2024-04-30", E, "s71813916215", FP, ""), ("2024Q2", 6378, 0, "2024-08-01", F, "s82881947277", FP, ""),
 ("2024Q3", 7590, 0, "2024-10-30", F, "s51642374930", FP, ""), ("2024Q4", 10721, 0, "2025-03-11", E, "s60799418772", FP, ""),
 ("2025Q1", 1831, 0, "2025-04-30", F, "s57391883499", FP, ""), ("2025Q2", 4005, 0, "2025-07-25", F, "s55700151054", FP, ""),
 ("2025Q3", 3523, 2036, "2025-10-30", F, "s73833210478", FP, "goodwill 2.7bn gross x 75.4%"), ("2025Q4", 6673, 2036, "2026-03-10", E, "s80583066323", FP, "goodwill as in Q3"),
 ("2026Q1", 1290, 0, "2026-04-30", F, "s83931189896", FP, ""), ("2026Q2", 2574, 0, "2026-07-24", F, "s82702488839", FP, ""),
 ("2026Q3", -2074, 4826, "2026-10-29", F, "s43445000898", FP, "goodwill 6.4bn gross (page s85774237364) x 75.4%")]
N = "https://www.porsche-se.com/en/investor-relations/finanznachrichten/ad-hoc-nachrichten/details?newsId="
# year, printed on, low, high, source, note
G = [
 ("2019", "2019-03-19", 3400, 4400, DOC["2018Q4"], "repeated in all three 2019 reports"),
 ("2020", "2020-03-19", 3500, 4500, DOC["2019Q4"], ""), ("2020", "2020-04-16", "", "", N + "1945861", "withdrawn"),
 ("2020", "2021-02-12", 2600, 2600, "title in Porsche SE's notice list", "about 2.6bn"),
 ("2021", "2021-03-23", 2600, 4100, DOC["2020Q4"], ""), ("2021", "2021-07-29", 3400, 4900, DOC["2021Q2"], "raised by notice of 29 July, range read in the half-year report"),
 ("2022", "2022-03-29", 4100, 6100, DOC["2021Q4"], ""),
 ("2023", "2023-03-23", 4500, 6500, DOC["2023Q1"], "range read in the Q1 report"), ("2023", "2023-10-20", 4500, 5500, N + "1075038811", "'lower half' of the range"),
 ("2024", "2024-03-20", 3800, 5800, DOC["2024Q1"], "range read in the Q1 report"), ("2024", "2024-07-09", 3500, 5500, N + "388173011", ""),
 ("2024", "2024-09-27", 2400, 4400, N + "1299772111", ""), ("2024", "2024-12-13", "", "", N + "1260336811", "withdrawn"),
 ("2024", "2025-03-07", 3300, 3300, N + "102167411", "about minus 20.0bn, after write-downs of 19.9bn and 3.4bn in the same notice"),
 ("2025", "2025-03-26", 2400, 4400, DOC["2024Q4"], "adjusted result"), ("2025", "2025-08-13", 1600, 3600, DOC["2025Q2"], ""),
 ("2025", "2025-09-19", 900, 2900, N + "1139190311", ""),
 ("2026", "2026-03-26", 1500, 3500, DOC["2025Q4"], ""), ("2026", "2026-09-18", -500, 1500, N + "1509849511", ""), ("2026", "2026-12-08", 400, 2400, N + "1080512311", "includes the Everllence gain")]
def out(f, head, rows):
    with open(f, "w", newline="", encoding="utf-8") as h: w = csv.writer(h); w.writerow(head); w.writerows(rows)
out("pse.csv", ["period", "vw_at_equity_ytd", "group_result_ytd", "capital_share_pct", "release_date", "date_source", "note", "link"], [r + (DOC[r[0]],) for r in PSE])
out("vw.csv", ["period", "attributable_ytd", "goodwill_ytd", "release_date", "date_source", "link", "kind", "note"], [r[:5] + (U + r[5],) + r[6:] for r in VW])
out("guidance.csv", ["year", "printed", "low", "high", "source", "note"], G)
