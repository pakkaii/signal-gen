"""Writes reported_cum.csv (RWE's printed running totals, British gas, typed from the documents named) and leads.csv. Checks each figure
against its second reading: the prior-year column of the next year's report, or the row total of the same table."""
import csv, datetime as dt, pathlib
H = pathlib.Path(__file__).resolve().parent
# year, span, GWh first printed, document, page, report date, second reading GWh, where, note
R = [
 (2015,'H1',12400,5651611,17,'2016-08-11','','','prior-year column of the 2016 report; billion kWh, one decimal; used in averages only'),
 (2015,'FY',29300,2264870,45,'2017-03-14','','','prior-year column of the 2016 report; used in averages only'),
 (2016,'H1',17400,5651611,17,'2016-08-11',17400,'5651605 p16',''), (2016,'FY',36200,2264870,45,'2017-03-14',36200,'2264866 p44',''),
 (2017,'H1',17300,5651605,16,'2017-08-14',17300,'5651598 p15',''), (2017,'FY',32400,2264866,44,'2018-03-13',32400,'2264854 p45',''),
 (2018,'H1',17200,5651598,15,'2018-08-14',17200,'5651590 p15',''), (2018,'FY',33200,2264854,45,'2019-03-14',33200,'2264771 p54',''),
 (2019,'H1',18000,5651590,15,'2019-08-14',18000,'row total 18.6 = 18.0 + 0.4 + 0.2',''), (2019,'FY',33500,2264771,54,'2020-03-12',33482,'2264753 p48','GWh printed a year later'),
 (2020,'Q1',6124,109089,8,'2021-05-12',6124,'row total 6,310 = 6,124 + 186','prior-year column of the 2021 report, not the first print'),
 (2020,'H1',9716,111899,14,'2021-08-12',9716,'row total 9,984 = 9,716 + 268','prior-year column of the 2021 report, not the first print'),
 (2020,'9M',17047,115225,7,'2021-11-11',17047,'row total 17,435 = 17,047 + 388','prior-year column of the 2021 report, not the first print'),
 (2020,'FY',25250,2264753,48,'2021-03-16',25138,'2264725 p49','later 25,138: bought-in power taken out of the table from the 2021 annual report on'),
 (2021,'Q1',9324,109089,8,'2021-05-12',9324,'123299 p10',''), (2021,'H1',18062,111899,14,'2021-08-12',18062,'130537 p16',''),
 (2021,'9M',25905,115225,7,'2021-11-11',25905,'130538 p8',''), (2021,'FY',35263,2264725,49,'2022-03-15',35263,'2264701 p46',''),
 (2022,'Q1',9345,123299,10,'2022-05-12',9345,'164586 p8',''), (2022,'H1',20205,130537,16,'2022-08-11',20205,'202900 p14',''),
 (2022,'9M',29532,130538,8,'2022-11-10',29532,'264505 p7',''), (2022,'FY',38464,2264701,46,'2023-03-21',38464,'2264691 p43',''),
 (2023,'Q1',7238,164586,8,'2023-05-11',7238,'372721 p7',''), (2023,'H1',15540,202900,14,'2023-08-10',15540,'418216 p13',''),
 (2023,'9M',21822,264505,7,'2023-11-14',21822,'1779899 p6',''), (2023,'FY',27829,2264691,43,'2024-03-14',27829,'2264624 p41 (extract)',''),
 (2024,'Q1',6355,372721,7,'2024-05-15',6355,'1946253 p7 (extract)',''), (2024,'H1',9419,418216,13,'2024-08-14',9419,'2077567 p12 (extract)',''),
 (2024,'9M',12639,1779899,6,'2024-11-13',12639,'2263968 p5 (extract)',''), (2024,'FY',18662,2264624,41,'2025-03-20',18662,'3055654 p40','first reading from the search extract of the page'),
 (2025,'Q1',7127,1946253,7,'2025-05-15',7127,'3319613 p6 (extract)','search extract of the page'), (2025,'H1',10539,2077567,12,'2025-08-14',10539,'3668664 p13 (extract)','search extract of the page'),
 (2025,'9M',14733,2263968,5,'2025-11-12',14733,'3690716 p6 (extract)','search extract of the page'), (2025,'FY',20034,3055654,40,'2026-03-12',20034,'row total 20,409 = 20,034 + 375',''),
 (2026,'Q1',5845,3319613,6,'2026-05-13',5845,'row total 5,992 = 5,845 + 147','search extract of the page'), (2026,'H1',9692,3668664,13,'2026-08-13',9692,'row total 9,913 = 9,692 + 221','search extract of the page'),
 (2026,'9M',13026,3690716,6,'2026-11-11',13026,'row total 13,312 = 13,026 + 286','search extract of the page')]
with open(H / 'reported_cum.csv', 'w', newline='', encoding='utf-8') as f:
    w = csv.writer(f); w.writerow(['year', 'span', 'gwh', 'quartr_document', 'page', 'report_date', 'second_gwh', 'second_source', 'note', 'link'])
    for r in R: w.writerow(list(r) + [f'https://web.quartr.com/m/documents/{r[3]}'])
print('figures', len(R), 'second readings that differ:', [(r[0], r[1], r[2], r[6]) for r in R if r[6] not in ('', r[2])])
# period, end, RWE's data sheet ('' = date not found), report
L = [('2017H1','2017-06-30','','2017-08-14'),('2017H2','2017-12-31','','2018-03-13'),('2018H1','2018-06-30','','2018-08-14'),('2018H2','2018-12-31','','2019-03-14'),
 ('2019H1','2019-06-30','','2019-08-14'),('2019H2','2019-12-31','','2020-03-12'),('2024Q1','2024-03-31','','2024-05-15'),('2024Q2','2024-06-30','2024-07-23','2024-08-14'),
 ('2024Q3','2024-09-30','2024-10-24','2024-11-13'),('2024Q4','2024-12-31','2025-02-13','2025-03-20'),('2025Q1','2025-03-31','2025-04-29','2025-05-15'),
 ('2025Q2','2025-06-30','2025-07-23','2025-08-14'),('2025Q3','2025-09-30','2025-10-23','2025-11-12'),('2025Q4','2025-12-31','2026-02-05','2026-03-12'),
 ('2026Q1','2026-03-31','2026-04-27','2026-05-13'),('2026Q2','2026-06-30','','2026-08-13'),('2026Q3','2026-09-30','','2026-11-11')]
D = dt.date.fromisoformat
with open(H / 'leads.csv', 'w', newline='', encoding='utf-8') as f:
    w = csv.writer(f); w.writerow(['period', 'forecast_date', 'data_sheet', 'report', 'days_to_first_print', 'days_to_report', 'sheet_date_from'])
    for p, e, s, r in L:
        fd = D(e) + dt.timedelta(days=12); a = (D(s) - fd).days if s else ''
        w.writerow([p, fd, s, r, a, (D(r) - fd).days, 'date in the file name or text, web search' if s else 'not found: a sheet probably came first, lead unverified']); print(p, fd, s, a, (D(r) - fd).days)
