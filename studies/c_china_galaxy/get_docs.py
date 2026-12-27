"""Reports and early notices from hkexnews.hk (owner-reported permission, 21 December 2026). Restartable; stops at a refusal.
Files a scout of this project already saved are copied, not asked for again."""
import csv
import json
import re
import shutil
import sys

from net import fetch, DATA, HERE

B = "https://www1.hkexnews.hk/listedco/listconews/sehk/"
SC = HERE.parent / "idea_scout/notes/round11/files"
G = {  # name: path (mainland reports are "overseas regulatory announcements" in the Chinese section)
    "g_2016FY": "2017/0331/ltn20170331239_c.pdf", "g_2017Q1": "2017/0428/ltn201704281048.pdf",
    "g_2017H1": "2017/0830/ltn201708301043_c.pdf", "g_2017Q3": "2017/1030/ltn20171030251.pdf",
    "g_2017FY": "2018/0328/ltn201803281901_c.pdf", "g_2018Q1": "2018/0426/ltn201804262293.pdf",
    "g_2018H1": "2018/0830/ltn201808301671_c.pdf", "g_2018Q3": "2018/1030/ltn20181030911.pdf",
    "g_2018FY": "2019/0327/ltn201903271550_c.pdf", "g_2019Q1": "2019/0424/ltn201904241271.pdf",
    "g_2019H1": "2019/0827/ltn20190827735_c.pdf", "g_2019Q3": "2019/1028/2019102800905.pdf",
    "g_2019FY": "2020/0329/2020032900391_c.pdf", "g_2023Q1": "2023/0427/2023042704458.pdf",
    "g_2023H1": "2023/0830/2023083002421_c.pdf", "g_2023Q3": "2023/1030/2023103001204.pdf",
    "g_2023FY": "2024/0328/2024032804684_c.pdf", "g_2024Q1": "2024/0429/2024042901206.pdf",
    "g_2024H1": "2024/0829/2024082901876_c.pdf", "g_2024Q3": "2024/1030/2024103000547.pdf",
    "g_2024FY": "2025/0328/2025032802918_c.pdf", "g_2025Q1": "2025/0429/2025042902293.pdf",
    "g_2025H1": "2025/0828/2025082801215_c.pdf", "g_2025Q3": "2025/1030/2025103000987.pdf",
    "g_2025FY": "2026/0330/2026033002154_c.pdf", "g_2026Q1": "2026/0429/2026042901972.pdf",
    "g_2026H1": "2026/0828/2026082800671_c.pdf", "g_2026Q3": "2026/1029/2026102901008.pdf",
    "g_2023FYb": "2024/0328/2024032804754_c.pdf", "g_2018H1b": "2018/0830/ltn201808301667_c.pdf",
    "p_2018H1": "2018/0726/ltn20180726620.pdf", "p_2019FY": "2020/0122/2020012200466.pdf",
    "p_2024FY": "2025/0123/2025012300934.pdf", "p_2025Q1": "2025/0409/2025040900316.pdf",
    "p_2025H1": "2025/0715/2025071500919_c.pdf"}


def titles(p):
    return json.loads(json.load(open(p, encoding="utf-8"))["result"])


def citic():
    out, want = {}, {}
    for y in (2016, 2017, 2018, 2019, 2025, 2026):
        for k, pat in (("Q1", r"FIRST QUARTERLY RESULTS"), ("H1", r"INTERIM RESULTS ANNOUNCEMENT"),
                       ("Q3", r"THIRD QUARTERLY RESULTS"), ("FY", r"ANNUAL RESULTS ANNOUNCEMENT")):
            want[f"c_{y}{k}"] = (f"{y} {pat}")
    want = {k: v for k, v in want.items() if k in
            "c_2016Q3 c_2016H1 c_2016FY c_2017Q1 c_2017H1 c_2017Q3 c_2017FY c_2018Q1 c_2018H1 c_2018Q3 c_2018FY c_2019Q1 c_2019H1 "
            "c_2019Q3 c_2019FY c_2025Q1 c_2025H1 c_2025Q3 c_2025FY c_2026Q1 c_2026H1".split()}
    for x in titles(SC / "18_work/l_citics.json"):
        t = re.sub(r"\s+", " ", x["TITLE"].upper())
        for k, v in want.items():
            if v in t and "PARTICIPATION" not in t and "CONVENING" not in t and "BOARD" not in t:
                out[k] = (x["FILE_LINK"].split("/sehk/")[1], x["DATE_TIME"])
    return out, [k for k in want if k not in out]


def notices():
    M = {m: i for i, m in enumerate("JANUARY FEBRUARY MARCH APRIL MAY JUNE JULY AUGUST SEPTEMBER OCTOBER NOVEMBER DECEMBER".split(), 1)}
    out = {}
    for x in titles(SC / "5_work/hk_06881.json"):
        m = re.search(r"FINANCIAL DATA FOR ([A-Z]+) (\d{4})", re.sub(r"\s+", " ", x["TITLE"].upper()))
        if m and m[1] in M:
            k = f"{m[2]}-{M[m[1]]:02d}"
            if "2016-04" <= k <= "2019-12":
                out["n_" + k] = (x["FILE_LINK"].split("/sehk/")[1], x["DATE_TIME"])
    return out


def main():
    c, lost = citic()
    print("CITIC titles not found:", lost)
    n = notices()
    print(len(G), "Galaxy,", len(c), "CITIC,", len(n), "monthly notices")
    allf = {**{k: (v, "") for k, v in G.items()}, **c, **n}
    done = {}
    for r in csv.DictReader(open(HERE.parent / "idea_scout/requests_log.csv", encoding="utf-8")):
        if r["saved_as"].endswith(".pdf"):
            done[r["url"]] = HERE.parent / "idea_scout" / r["saved_as"]
    with open(HERE / "documents.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["name", "url"])
        w.writerows((k, B + v[0]) for k, v in sorted(allf.items()))
    if "--list" in sys.argv:
        return
    (DATA / "docs").mkdir(parents=True, exist_ok=True)
    for i, (k, (p, _)) in enumerate(allf.items(), 1):
        d = DATA / "docs" / (k + ".pdf")
        if d.exists():
            continue
        if B + p in done and done[B + p].exists():
            shutil.copy(done[B + p], d)
            continue
        s, h, b = fetch(B + p, d)
        print(i, k, s, len(b), flush=True)
        if s != 200:
            raise SystemExit("STOPPED")


if __name__ == "__main__":
    main()
