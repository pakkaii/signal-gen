"""Quarterly table of biznesradar.pl (saved page): quarter -> (revenue in million zloty, day of the report)."""
import html, pathlib, re
def fin():
    s = open(pathlib.Path(__file__).resolve().parent / "data/fin/fin_arh_q.html", encoding="utf8").read(); T = s[s.find('class="report-table"'):]
    q = re.findall(r"20\d\d/Q\d", T.split("</tr>")[0])
    r = re.search(r'data-field="IncomeRevenues".*?</tr>', T, re.S).group(0)
    c = [re.sub(r"\s+", " ", html.unescape(re.sub("<[^>]+>", " ", x))).strip() for x in re.findall(r'<td class="h[^"]*"[^>]*>(.*?)</td>', r, re.S)]
    d = re.findall(r"20\d\d-\d\d-\d\d", re.search(r"Data publikacji.*?</tr>", T, re.S).group(0))
    assert len(q) == len(c) == len(d), (len(q), len(c), len(d))
    return {a.replace("/", ""): (int(re.match(r"-?[\d ]+", b).group(0).replace(" ", "")) / 1000, e) for a, b, e in zip(q, c, d)}
if __name__ == "__main__":
    for k, v in fin().items(): print(k, *v)
