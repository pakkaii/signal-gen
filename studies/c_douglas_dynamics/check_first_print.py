"""Does the figure used stand in the company's own release? Prints yes/no only."""
import csv, re
import outlook as o
v={r["period"]:float(r["net_sales_usd_m"]) for r in csv.DictReader(open("reported.csv",encoding="utf-8"))}
ids={"2010Q4":"160","2011Q4":"135","2012Q4":"123","2013Q4":"109","2014Q4":"95","2015Q4":"82","2016Q4":"66","2017Q4":"54","2018Q4":"42","2019Q4":"26","2020Q4":"10","2021Q4":"184","2022Q4":"198","2023Q4":"211","2024Q4":"226","2025Q4":"242","2011Q1":"156","2012Q1":"133","2018Q1":"52",
"20109M":"166","20139M":"114","20149M":"101","20159M":"86","20169M":"70","20179M":"57","20189M":"45","20199M":"32","20219M":"181","20229M":"195","20239M":"207","20249M":"222","20259M":"239","20269M":"250"}
for p,i in ids.items():
    t=o.text(i); x=v[p]; k=f"{round(x*1000):,}"; m1=f"{x:.1f}"
    print(p, "exact" if k in t else ("rounded" if m1 in t else "NOT FOUND"), end="; ")
