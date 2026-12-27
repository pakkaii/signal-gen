"""Reports in data/docs -> prints.csv (Galaxy's line), citic.csv, notices.csv, profit_notices.csv. Turnover is not touched."""
import csv
import re
import subprocess

from net import DATA, HERE

URL = {r["name"]: r["url"] for r in csv.DictReader(open(HERE / "documents.csv", encoding="utf-8"))}


def text(name):
    t = subprocess.run(["pdftotext", "-raw", "-enc", "UTF-8", str(DATA / "docs" / f"{name}.pdf"), "-"],
                       capture_output=True).stdout.decode("utf-8", "replace")
    t = re.sub("[\r\u200b\ufeff]", "", t)
    return re.sub("[\x00-\x08\x0b\x0e-\x1f\u00a0\ue000-\uf8ff\u2000-\u200a]", " ", t)


def printed(name):
    y, md = re.search(r"/sehk/(\d{4})/(\d{4})/", URL[name]).groups()
    return f"{y}-{md[:2]}-{md[2:]}"


def nums(s):
    out = []
    for x in re.findall(r"\(? ?-?\d[\d,]*(?:\.\d+)?\)?", s):
        v = float(re.sub(r"[(), ]", "", x))
        out.append(-v if x.startswith("(") else v)
    return out


def first(pat, t, name):
    m = re.search(pat, t)
    assert m, (name, pat)
    return nums(m.group(1))


def galaxy():
    rows = []
    add = lambda kind, period, v, name, how: rows.append([kind, period, round(v / 1e6, 3), printed(name), URL[name], how])
    line = r"ncluding:\s*N ?et (?:handling )?f ?ees? ?income ?(?:from)?\s+(?:from\s+)?brokerage\s+business\s+((?:[\d,.]+[ \n]){2,4})"
    for y in (2017, 2018, 2019, 2023, 2024, 2025, 2026):
        for k in ("Q1", "Q3"):
            n = f"g_{y}{k}"
            v = [x for x in first(line, text(n), n) if abs(x) > 1e6]
            if k == "Q1":
                assert len(v) == 2, (n, v)
                add("net", f"{y}Q1", v[0], n, "line"), add("net", f"{y - 1}Q1", v[1], n, "year-ago column")
            elif len(v) == 4:
                for p, x in zip((f"{y}Q3", f"{y - 1}Q3", f"{y}M9", f"{y - 1}M9"), v):
                    add("net", p, x, n, "line" if p.startswith(str(y)) else "year-ago column")
            else:
                assert len(v) == 2, (n, v)
                add("net", f"{y}M9", v[0], n, "line"), add("net", f"{y - 1}M9", v[1], n, "year-ago column")
    docs = {"2016FY": "g_2016FY", "2017H1": "g_2017H1", "2017FY": "g_2017FY", "2018FY": "g_2018FY", "2019H1": "g_2019H1",
            "2019FY": "g_2019FY", "2023H1": "g_2023H1", "2023FY": "g_2023FYb", "2024H1": "g_2024H1", "2024FY": "g_2024FY",
            "2025H1": "g_2025H1", "2025FY": "g_2025FY", "2026H1": "g_2026H1"}
    for p, n in docs.items():
        t, y, k = text(n), int(p[:4]), p[4:]
        m = re.search(r"其中：经纪业务手续费净收入 *(?:[八七六]、\d+(?:/十六、\d+)? *)?([\d,.]+ [\d,.]+)", t)
        i = re.search(r"\n\d\d\. *手 ?续 ?费.{0,60}?\n(?:.*\n){0,12}?手续费及佣金收入\n|\n手续费及佣金收入\n证券经纪业务", t)
        note = t[i.start():i.start() + 2500]
        num2 = r" *(\(? ?[\d,.]+\)? *\(? ?[\d,.]+\)?)"
        sec, fut = re.findall("\n证券经纪业务" + num2, note)[:2], re.findall("\n期货经纪业务" + num2, note)[:2]
        s = [sum(z) for z in zip(*map(nums, sec))]
        f = [sum(z) for z in zip(*map(nums, fut))]
        full = [a + b for a, b in zip(s, f)]
        if m:
            v, how = nums(m.group(1)), "line"
        else:
            v, how = (s if y == 2016 else full), "worked out from the fee note"
        tag = ["with futures" if abs(x - a) < 1 else "without futures" if abs(x - b) < 1 else "?" for x, a, b in zip(v, full, s)]
        add("net", p, v[0], n, f"{how}, {tag[0]}"), add("net", f"{y - 1}{k}", v[1], n, f"year-ago column, {how}, {tag[1]}")
    # first half of 2018: the accounts are scanned pictures; read by eye from the income statement (page 6 of the accounts)
    add("net", "2018H1", 1972370826.40, "g_2018H1", "line, read from a scan")
    add("net", "2017H1", 2069091820.46, "g_2018H1", "year-ago column, read from a scan")
    return rows


def citic():
    rows = []
    add = lambda kind, period, v, name, how: rows.append([kind, period, round(v, 3), printed(name), URL[name], how])
    line = r"ncluding:\s*Net fee income\s+from\s+brokerage\s+((?:[\d,.]+[ \n]){2,4})"
    for n in sorted(x for x in URL if x.startswith("c_")):
        y, k, t = int(n[2:6]), n[6:], text(n)
        if k in ("Q1", "Q3"):
            v = [x / 1e6 for x in first(line, t, n)]
            ps = (f"{y}Q1", f"{y - 1}Q1") if k == "Q1" else (f"{y}Q3", f"{y - 1}Q3", f"{y}M9", f"{y - 1}M9")
            if k == "Q3" and len(v) == 2:                       # since 2025: only the running total on the first table?
                ps = (f"{y}M9", f"{y - 1}M9")
            assert len(v) == len(ps), (n, v)
            for p, x in zip(ps, v):
                add("net", p, x, n, "line")
        elif k == "H1":
            v = [nums(x)[1] / 1e3 for x in re.findall(r"\n\s*(?:Fee and commission\s+)income ((?:[\d,]+ ){5}[\d,]+)", t)][:2]
            assert len(v) == 2, (n, v)
            add("gross", f"{y}H1", v[0], n, "brokerage segment"), add("gross", f"{y - 1}H1", v[1], n, "brokerage segment, year-ago")
        else:
            v = first(r"\n\s*Brokerage ([\d,]+ [\d,]+) -?[\d,]+ ", t, n)
            add("gross", f"{y}FY", v[0], n, "fee table"), add("gross", f"{y - 1}FY", v[1], n, "fee table, year-ago")
    return rows


def notices():
    rows = []
    for n in sorted(x for x in URL if x.startswith("n_")):
        m = re.search(r"\(as the parent company\)\s+(-?[\d,.]+) (-?[\d,.]+) ([\d,.]+)", text(n))
        v = [float(x.replace(",", "")) / 100 for x in m.groups()] if m else None
        if not v:
            print("CHECK", n, re.search(r"Table of key[\s\S]{0,700}", text(n)).group(0))
            continue
        rows.append([n[2:], printed(n), round(v[0], 3), round(v[1], 3), URL[n]])
    return rows


def main():
    def out(name, head, rows):
        with open(HERE / name, "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow(head)
            w.writerows(rows)
        print(name, len(rows))
    out("prints.csv", ["kind", "period", "value", "printed", "document", "how"], sorted(galaxy(), key=lambda r: (r[1], r[3])))
    out("citic.csv", ["kind", "period", "value", "printed", "document", "how"], sorted(citic(), key=lambda r: (r[1], r[3])))
    out("notices.csv", ["month", "printed", "revenue", "net_profit", "document"], notices())
    # company's early profit notices, turned into growth of the single quarter on a year ago (group net profit, million yuan;
    # what was already printed for the earlier part of the year is taken off both sides)
    q = lambda now, done, then, thendone: (now - done) / (then - thendone) - 1
    out("profit_notices.csv", ["quarter", "printed", "growth", "document", "how"], [
        ["2018Q2", "2018-07-26", round(q(1326, 1014.308, 2112, 1117.342), 4), URL["p_2018H1"], "half year 1,326 and 2,112"],
        ["2019Q4", "2020-01-22", round(q(5118.01, 3860.236, 2887.13, 1869.737), 4), URL["p_2019FY"], "year 5,118.01 and 2,887.13"],
        ["2024Q4", "2025-01-23", round(q(10133.36, 6963.658, 7878.77, 6603.306), 4), URL["p_2024FY"], "year 10,133.36 and 7,878.77"],
        ["2025Q1", "2025-04-09", .8, URL["p_2025Q1"], "range 70% to 90%"],
        ["2025Q2", "2025-07-15", round(q((6362 + 6801) / 2, 3015.846, 4388, 1631.459), 4), URL["p_2025H1"],
         "half year 6,362 to 6,801, against 4,388"]])


if __name__ == "__main__":
    main()
