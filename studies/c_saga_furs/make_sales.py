"""Writes sales.csv: one row per closing notice, figures read by hand from the notices in data/cis/signal."""
import csv, glob, re
R = """2012-12-20|2013H1|143|1328|1328|no share sold given, all offered taken as sold
2013-03-18|2013H1|368|3469|3517|offered from the pre-sale notice
2013-06-13|2013H2|273|3250|3250|
2013-09-20|2013H2|106|556|556|foxes and finnraccoon only
2013-12-22|2014H1|34|1456|364|about 25 percent sold
2014-03-21|2014H1|238|4200|3900|'almost 238'
2014-06-12|2014H2|157|4600|4100|
2014-09-22|2014H2|76|1414|1414|almost all sold
2014-12-21|2015H1|49|1024|706|mink over 60 percent; no total share for foxes, taken as all
2015-03-17|2015H1|310|4673|4430|'just under 310'
2015-06-12|2015H2|220|4594|3980|'almost 220'
2015-09-21|2015H2|56|2123|1570|mink 77, fox 68 percent
2015-12-21|2016H1|12|330|129|a third of 300 foxes, almost all of 30 finnraccoon
2016-03-18|2016H1|124|4925|4222|mink almost all of 3700; fox just under 60 percent of 870
2016-06-17|2016H2|126|4100|4000|'almost 126'
2016-09-23|2016H2|69|2073|1770|
2016-12-21|2017H1|33|364|364|
2017-03-15|2017H1|189|4040|3780|
2017-06-16|2017H2|120|3860|3360|mink almost 90, fox 75 percent
2017-09-20|2017H2|92|2380|2230|
2017-12-21|2018H1|18|330|231|85 percent of other types, a good half of blue fox; split not given, 70 percent used
2018-03-13|2018H1|140|4100|3605|mink 85 percent, fox almost all
2018-06-15|2018H2|106|4635|3508|mink 73, fox 90 percent
2018-09-18|2018H2|49||1730|offered not given
2018-12-20|2019H1|20|315|287|blue fox and finnraccoon all, other foxes 80 percent; split not given, 90 percent of foxes used
2019-03-14|2019H1|106|3740|2990|mink 75 percent, fox almost all
2019-06-17|2019H2|100|4650|3385|mink 70, fox 90 percent
2019-09-20|2019H2|70|2320|2204|95 percent
2019-12-20|2020H1|12|280|157|half the foxes, all finnraccoon
2020-04-14|2020H1|31||1375|offered not given
2020-07-07|2020H2|20|5835|884|mink 16, fox under 10 percent
2020-09-16|2020H2|72|6306|4141|4 million mink, a fifth of 706 foxes
2020-12-17|2021H1|28|1020|780|
2021-03-10|2021H1|104|3160|2712|mink 90, fox 70 percent
2021-06-17|2021H2|188|4490|4160|
2021-09-16|2021H2|59|3080|2069|mink 70, fox a good half
2021-12-16|2022H1|11|1070|293|
2022-03-11|2022H1|27|2990|696|
2022-04-27|2022H1|5|1600|160|
2022-06-21|2022H2|92|5560|3058|55 percent
2022-07-08|2022H2|13|0|400|private sale with its own notice, from June's offering
2022-09-13|2022H2|123|5060|4639|mink 95, fox 65 percent
2023-03-15|2023H1|147|5450|4678|mink 85, fox 95 percent
2023-06-16|2023H2|111|5500|4100|mink 76, fox 60 percent
2023-09-13|2023H2|91|4565|4090|mink 90, fox 85 percent
2023-12-13|2024H1|8|152|136|
2024-03-14|2024H1|102|3325|2992|90 percent
2024-05-28|2024H2|128|4116|3806|mink 96, fox 50 percent
2024-09-11|2024H2|105|3777|3574|mink 95, fox 90 percent
2025-03-13|2025H1|96|3090|2600|total sold given
2025-06-12|2025H2|127|4100|3666|mink 92, fox 39 percent
2025-09-15|2025H2|97|4081|3611|mink 90, fox 68 percent
2026-03-31|2026H1|220|3375|3400|total sold given
2026-07-03|2026H2|281|4700|4600|total sold given
2026-09-24|2026H2|177|4091|4091|all sold"""
url = {}
for d, t, u in csv.reader(open("data/cis/list_fi.csv", encoding="utf-8")): url[u.rsplit(",", 1)[1]] = u
w = csv.writer(open("sales.csv", "w", newline="", encoding="utf-8"))
w.writerow(["closing_notice", "half", "value_meur", "offered_k", "sold_k", "note", "source_url"])
for l in R.splitlines():
    x = l.split("|"); f = [g for g in glob.glob(f"data/cis/signal/{x[0]}_*.html")]
    f = [g for g in f if re.search(rf"(?<!\d){x[2]}\D", open(g, encoding='utf-8').read())]
    assert len(f) == 1, (x, f)
    w.writerow(x + [url[re.search(r"_(c\d+)\.html", f[0])[1]]])
print("ok", len(R.splitlines()))
