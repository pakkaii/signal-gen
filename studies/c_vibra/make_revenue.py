"""Writes revenue.csv: every figure was read on the named page of the company's own release, opened in Quartr."""
import csv
L = "https://web.quartr.com/m/documents/"
C = [  # period, value, release date, kind, document, page, note
("2017Q4",23204,"2019-02-26","comparative",5451990,"4","read as year-ago column of the 4Q18 release"),
("2018Q1",22499,"2019-05-06","comparative",5451987,"4","read as year-ago column of the 1Q19 release"),
("2018Q2",23597,"2019-07-31","comparative",5451984,"4","read as year-ago column of the 2Q19 release"),
("2018Q3",26455,"2019-02-26","comparative",5451990,"4","read as quarter-before column of the 4Q18 release"),
("2018Q4",25219,"2019-02-26","comparative",5451990,"4","first print, but marked so that it is not scored: left out in frozen_choices.json"),
("2019Q1",22432,"2019-05-06","first",5451987,"4",""),
("2019Q2",24045,"2019-07-31","first",5451984,"4",""),
("2019Q3",24360,"2019-11-11","first",5451982,"8",""),
("2019Q4",24148,"2020-03-11","first",5451979,"8",""),
("2020Q1",21188,"2020-06-10","first",5451976,"13",""),
("2020Q2",14882,"2020-08-11","first",5451969,"13",""),
("2020Q3",21137,"2020-11-10","first",5451958,"10",""),
("2020Q4",24294,"2021-03-10","first",5451949,"12",""),
("2021Q1",26133,"2021-05-11","first",5451940,"7",""),
("2021Q2",29023,"2021-08-10","first",5451934,"9",""),
("2021Q3",35694,"2021-11-15","first",5451924,"9","printed again as 35,882 a year later"),
("2021Q4",39271,"2022-03-23","first",310885,"14",""),
("2022Q1",38381,"2022-05-17","first",310884,"10","printed again as 38,503 a year later"),
("2022Q2",47154,"2022-08-15","first",310882,"12","printed again as 47,765 a quarter later and 47,290 a year later"),
("2022Q3",52006,"2022-11-11","first",310879,"8","printed again as 50,834 a quarter later and 51,061 a year later"),
("2022Q4",45077,"2023-03-22","first",310817,"9","printed again as 45,243 a quarter later"),
("2023Q1",39212,"2023-05-13","first",310813,"7",""),
("2023Q2",37363,"2023-08-15","first",310811,"6",""),
("2023Q3",43243,"2023-11-06","first",310807,"6",""),
("2023Q4",43846,"2024-03-05","first",332286,"5",""),
("2024Q1",39771,"2024-05-08","first",368468,"5",""),
("2024Q2",42297,"2024-08-06","first",413087,"5",""),
("2024Q3",46444,"2024-11-05","first",1769048,"5",""),
("2024Q4",44447,"2025-02-24","first",1851599,"5",""),
("2025Q1",26970+16868,"2025-05-06","first",1925468,"8-9","Retail 26,970 + B2B 16,868"),
("2025Q2",27503+16898,"2025-08-11","first",2071704,"8-9","Retail 27,503 + B2B 16,898"),
("2025Q3",28910+17972,"2025-11-05","first",2238927,"8-9","Retail 28,910 + B2B 17,972"),
("2025Q4",30185+18532,"2026-03-11","first",3057433,"9-10","Retail 30,185 + B2B 18,532"),
("2026Q1",28862+17802,"2026-05-06","first",3295959,"7-8","Retail 28,862 + B2B 17,802"),
("2026Q2",32033+23787,"2026-08-14","first",3686811,"7-8","Retail 32,033 + B2B 23,787"),
("2026Q3",32146+23354,"2026-11-04","first",4030465,"6-7","Retail 32,146 + B2B 23,354"),
]
with open("revenue.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f); w.writerow("period value unit release_date kind link page note".split())
    for p, v, d, k, doc, pg, n in C: w.writerow([p, v, "R$ million", d, k, L + str(doc), pg, n])
print(len(C))
