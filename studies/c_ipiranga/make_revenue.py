"""Writes revenue.csv: Ipiranga net revenues as first printed in Ultrapar's own releases, opened in Quartr. 'reprinted' = the same quarter in the next release."""
import csv
L = "https://web.quartr.com/m/documents/"
S = "figure read in Quartr's text of the page, page itself not opened"; D = "date is Quartr's filing date, page 1 not opened"
C = [  # period, value, release date, kind, document, page, note, reprinted
("2020Q1",17900,"2021-05-06","comparative",3346879,"19","year-ago column; "+D,""),
("2020Q2",12350,"2021-08-12","comparative",3346876,"20","year-ago column; "+D,""),
("2020Q3",16767,"2021-11-04","comparative",3346870,"20","year-ago column; "+D,""),
("2020Q4",19116,"2021-05-06","comparative",3346879,"19","quarter-before column; "+D,""),
("2021Q1",19845,"2021-05-06","first",3346879,"7",D,""),
("2021Q2",23864,"2021-08-12","first",3346876,"8",D,""),
("2021Q3",26614,"2021-11-04","first",3346870,"7",D+"; also read on page 20",""),
("2021Q4",29060,"2022-02-24","first",3346863,"8",S+"; "+D,""),
("2022Q1",28670,"2022-05-11","first",3346858,"6",S+"; "+D,""),
("2022Q2",33706,"2022-08-04","first",3346856,"6",S+"; "+D,""),
("2022Q3",35999,"2022-11-10","first",3346853,"6",S+"; "+D,""),
("2022Q4",32963,"2023-02-15","first",3346848,"7",D+"; the four quarters add up to the printed year, 131,338",""),
("2023Q1",27693,"2023-05-04","first",3346841,"6",D+"; printed again as 27,719 in 1Q24 (loyalty app)",""),
("2023Q2",26585,"2023-08-09","first",3346831,"6",S+"; "+D,""),
("2023Q3",29523,"2023-11-08","first",3346827,"6",S+"; "+D,""),
("2023Q4",30573,"2024-02-28","first",3346814,"7","printed again as 30,652 in 1Q24, page 17 of document 3346799 (loyalty app moved into Ipiranga)",30652),
("2024Q1",27693,"2024-05-08","first",3346799,"7","27,693.3 on page 17; by chance the same as 1Q23 first printed",""),
("2024Q2",29431,"2024-08-07","first",3346796,"7","",""),
("2024Q3",32115,"2024-11-13","first",3346784,"4","",""),
("2024Q4",32097,"2025-02-26","first",1854885,"5","",""),
("2025Q1",30234,"2025-05-07","first",3346743,"4","",""),
("2025Q2",30296,"2025-08-13","first",3346740,"4","",""),
("2025Q3",32975,"2025-11-12","first",2267888,"4","row is mislabelled 'Net income' in the release table; the text calls it net revenues",""),
("2025Q4",34128,"2026-03-04","first",2993232,"5","",""),
("2026Q1",33110,"2026-05-06","first",3346726,"4","",""),
("2026Q2",37462,"2026-08-12","first",3692418,"4","",""),
("2026Q3",40205,"2026-11-11","first",4011337,"4","",""),
]
with open("revenue.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f); w.writerow("period value unit release_date kind link page note reprinted".split())
    for p, v, d, k, doc, pg, n, r in C: w.writerow([p, v, "R$ million", d, k, L + str(doc), pg, n, r])
V = {c[0]: c[1] for c in C}
for name, qs, printed in [("2022", ["2022Q1","2022Q2","2022Q3","2022Q4"], 131338), ("2023", ["2023Q1","2023Q2","2023Q3","2023Q4"], 114375), ("9M24", ["2024Q1","2024Q2","2024Q3"], 89239),
    ("2024", ["2024Q1","2024Q2","2024Q3","2024Q4"], 121336), ("9M25", ["2025Q1","2025Q2","2025Q3"], 93505), ("2025", ["2025Q1","2025Q2","2025Q3","2025Q4"], 127633), ("9M26", ["2026Q1","2026Q2","2026Q3"], 110777), ("9M21", ["2021Q1","2021Q2","2021Q3"], 70323)]:
    print(name, "sum", sum(V[q] for q in qs), "printed", printed)
