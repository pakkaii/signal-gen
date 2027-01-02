"""Gate, before the freeze: does the change from two printed units to one division (January 2018) move the line by more than 5%? Prints the ratios new / old only, no figure."""
import re, pathlib
T = pathlib.Path(__file__).resolve().parent / "data/txt"
rd = lambda n: (T / (n + ".txt")).read_text("utf8"); num = lambda s: float(re.sub(r"[^\d]", "", s))
p = rd("2017-09-29_half_year").split("[[p2]]")[1].split("[[p3]]")[0].replace("\n", " ")
a = re.search(r"Antimony: .*?turnover increased significantly to ([\d,.]+) K€", p); b = re.search(r"Plastics: Turnover rose to ([\d,.]+) K€", p)
new = re.search(r"Specialty Chemicals BU Antimony.*?Turnover in € '000\*? ([^\n]+)", rd("interim_financial_report").split("[[p7]]")[1], re.S)[1]
n = [num(x) for x in re.findall(r"\d{1,3}[.,]\d{3}", new)]; assert len(n) == 6
print("January-June 2017, restated / first print: antimony %.3f plastics %.3f division %.3f" % (n[1] / num(a[1]), n[3] / num(b[1]), n[5] / (num(a[1]) + num(b[1]))), "| units add up:", abs(n[1] + n[3] - n[5]) < 5)
# year 2017: yearly report 2017 against the 2017 column of the yearly report 2018
t = rd("JVS_2017_ENG").split("[[p38]]")[1]; l = re.search(r"External sales incl\. sales to entities within the Group ([^\n]+)", t)[1]
x = [num(v) for v in re.findall(r"\d ?\d ?\d?[.,] ?\d ?\d ?\d", l)][:2]
l = re.search(r"Turnover in\n([^\n]+)\n", rd("2018-JV-eng-web-enkel").split("[[p51]]")[1])[1]; m = [num(v) for v in re.findall(r"\d{1,3}[.,]\d{3}", l)]
print("year 2017, restated / first print:", len(x), len(m), "antimony %.3f plastics %.3f division %.3f" % (m[1] / x[0], m[3] / x[1], m[5] / sum(x)), "| units add up:", abs(m[1] + m[3] - m[5]) < 5)
# was the part taken out of the antimony unit exactly the new unit Metals Recovery? then old antimony = new antimony + Metals Recovery, and January-June 2018 can be read on the old footing from its own paper
new2 = re.search(r"Metals Recycling BU Metals Recovery BU Lead Total.*?Turnover in € '000\*? ([^\n]+)", rd("interim_financial_report").split("[[p7]]")[1], re.S)[1]
r = [num(v) for v in re.findall(r"\d{1,3}[.,]\d{3}", new2)]; assert len(r) == 6
print("January-June 2017: (new antimony + Metals Recovery) / old antimony %.4f" % ((n[1] + r[1]) / num(a[1])), "| units add up:", abs(r[1] + r[3] - r[5]) < 5)
l = re.findall(r"Turnover in\n([^\n]+)\n", rd("2018-JV-eng-web-enkel").split("[[p51]]")[1])[1]; s = [num(v) for v in re.findall(r"\d{1,3}[.,]\d{3}", l)]
print("year 2017: (new antimony + Metals Recovery) / old antimony %.4f" % ((m[1] + s[1]) / x[0]), len(s))
