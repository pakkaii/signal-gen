"""customs.csv: kilos and dollars of code 2524 exported from Minacu by month, from the saved answers of the trade service."""
import csv,json,re
out=[]; other=[]
for y in range(2014,2027):
    for x in json.load(open(f"data/2524_{y}.json",encoding="utf-8"))["data"]["list"]:
        r=[f"{x['year']}-{x['monthNumber']}",int(x["metricKG"]),int(x["metricFOB"])]
        (out if x["noMunMinsgUf"].startswith("Mina") else other).append(r)
assert len({r[0] for r in out})==len(out)
csv.writer(open("customs.csv","w",newline="",encoding="utf-8")).writerows([["month","kg","fob_usd"]]+sorted(out)); print(len(out),"months; other towns' rows:",len(other), other)
