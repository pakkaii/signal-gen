"""CITIC's quarterly reports, monthly notices and early whole-period notices from hkexnews.hk (permission reported by the owner,
21 December 2026). Restartable; stops for good at the first answer that is not the file. Files the project already holds are
copied, not asked for again."""
import csv
import json
import re
import shutil
import sys

from net import fetch, DATA, HERE

ST = HERE.parent
B = "https://www1.hkexnews.hk/listedco/listconews/sehk/"
MON = {m: i for i, m in enumerate("JANUARY FEBRUARY MARCH APRIL MAY JUNE JULY AUGUST SEPTEMBER OCTOBER NOVEMBER DECEMBER".split(), 1)}


def titles():
    p = ST / "idea_scout/notes/round11/files/18_work/l_citics.json"
    return json.loads(json.load(open(p, encoding="utf-8"))["result"])


def pick():
    out = {}
    for x in titles():
        t = re.sub(r"\s+", " ", x["TITLE"].upper()).strip()
        link = x["FILE_LINK"].split("/sehk/")[1]
        m = re.fullmatch(r"(\d{4}) (FIRST|THIRD) QUARTERLY RESULTS", t)
        if m and (m[1] <= "2019" or m[1] >= "2023"):
            out[f"q_{m[1]}{'Q1' if m[2] == 'FIRST' else 'Q3'}"] = link
        m = re.search(r"FINANCIAL DATA FOR ([A-Z]+) (\d{4})$", t)
        if m and m[1] in MON and f"{m[2]}-{MON[m[1]]:02d}" <= "2019-12":
            out[f"n_{m[2]}-{MON[m[1]]:02d}"] = link
        if "AMC" in t:
            continue
        m = re.search(r"PRELIMINARY FINANCIAL DATA FOR THE (YEAR|FIRST HALF|HALF YEAR|FIRST QUARTER)\D*(\d{4})$", t) or \
            re.search(r"ESTIMATED (?:GROWTH|INCREASE) IN PROFIT FOR THE (YEAR|FIRST HALF|HALF YEAR|FIRST QUARTER)\D*(\d{4})$", t)
        if m and (m[2] <= "2019" or m[2] >= "2024"):
            k = {"YEAR": "FY", "FIRST HALF": "H1", "HALF YEAR": "H1", "FIRST QUARTER": "Q1"}[m[1]]
            out[f"p_{m[2]}{k}"] = link
    return out


def main():
    want = pick()
    held = {}
    for d in ("idea_scout", "c_china_galaxy"):
        for r in csv.DictReader(open(ST / d / "requests_log.csv", encoding="utf-8")):
            if r["saved_as"].endswith(".pdf"):
                held[r["url"]] = ST / d / r["saved_as"]
    with open(HERE / "documents.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["name", "url"])
        w.writerows((k, B + v) for k, v in sorted(want.items()))
    n = {c: sum(k.startswith(c) for k in want) for c in "qnp"}
    print("quarterly reports", n["q"], "monthly notices", n["n"], "early notices", sorted(k for k in want if k[0] == "p"))
    if "--list" in sys.argv:
        return
    (DATA / "docs").mkdir(parents=True, exist_ok=True)
    for i, (k, p) in enumerate(sorted(want.items(), key=lambda z: ("qpn".index(z[0][0]), z[0])), 1):
        d = DATA / "docs" / (k + ".pdf")
        if d.exists():
            continue
        if B + p in held and held[B + p].exists():
            shutil.copy(held[B + p], d)
            continue
        s, h, b = fetch(B + p)
        print(i, k, s, len(b), flush=True)
        if s != 200 or not b.startswith(b"%PDF"):
            raise SystemExit("STOPPED")
        d.write_bytes(b)
    print("done")


if __name__ == "__main__":
    main()
