"""Builds studies/f_steam_players/reported/ubisoft_reported.csv and ubisoft_guidance.csv.

Run:  .venv/Scripts/python -I studies/f_steam_players/ubisoft_build_reported.py

The figures below were read by hand from Ubisoft's own press releases (PDFs listed on
https://www.ubisoft.com/en-us/company/about-us/investors, downloaded by ubisoft_get_data.py and
turned into text with pdftotext). Nothing is estimated. Each row names the release it came from;
the source URL is looked up in data/ubisoft/doc_index.csv by the release's publication date.

Ubisoft's financial year ends 31 March: Q1 = April to June, Q2 = July to September,
Q3 = October to December, Q4 = January to March.

"Net bookings" is Ubisoft's main sales figure since April 2018. The company states that it
"corresponds to the Sales indicator used prior to fiscal 2018-19", so the series before and after
April 2018 is one series ("sales" before, "net bookings" after).
"""
import csv
import pathlib

HERE = pathlib.Path(__file__).resolve().parent
IDX = HERE / "data" / "ubisoft" / "doc_index.csv"
OUT = HERE / "reported"
OUT.mkdir(exist_ok=True)

# period_end: (value EUR m, release date, derived, note)
D = "no (stated for the quarter in the release)"
NB = {
    "2013-06-30": (75.6, "2013-07-18", "yes: first-half 293.3 minus second quarter 217.7 (release of 2013-07-18 said '76 million')", "sales"),
    "2013-09-30": (217.7, "2013-11-12", "no (stated as the year-ago comparative in the 2014-10-30 release; the 2013-11-12 release said '217 million')", "sales"),
    "2013-12-31": (519.7, "2014-02-10", "yes: nine months 813.0 minus first half 293.3 (release said '520 million')", "sales"),
    "2014-03-31": (194.1, "2014-05-15", "no (stated as the year-ago comparative in the 2015-05-12 release; the 2014-05-15 release said '194 million')", "sales"),
    "2014-06-30": (360.1, "2014-07-10", "yes: first-half 484.2 minus second quarter 124.1 (release said '360 million')", "sales"),
    "2014-09-30": (124.1, "2014-10-30", D, "sales"),
    "2014-12-31": (809.7, "2015-02-12", D, "sales"),
    "2015-03-31": (169.9, "2015-05-12", D, "sales"),
    "2015-06-30": (96.6, "2015-07-09", D, "sales"),
    "2015-09-30": (110.7, "2015-11-04", D, "sales"),
    "2015-12-31": (561.8, "2016-02-11", D, "sales"),
    "2016-03-31": (624.9, "2016-05-12", D, "sales"),
    "2016-06-30": (139.1, "2016-07-19", D, "sales"),
    "2016-09-30": (142.2, "2016-11-03", D, "sales"),
    "2016-12-31": (529.9, "2017-02-09", D, "sales"),
    "2017-03-31": (648.6, "2017-05-16", D, "sales"),
    "2017-06-30": (202.1, "2017-07-18", D, "sales"),
    "2017-09-30": (264.2, "2017-11-07", D, "sales"),
    "2017-12-31": (725.0, "2018-02-12", D, "sales. PARTLY PRE-ANNOUNCED: on 2017-12-07 (three weeks before the quarter ended) the company raised its target to about 700"),
    "2018-03-31": (540.7, "2018-05-17", D, "sales"),
    "2018-06-30": (381.5, "2018-07-17", D, "net bookings (IFRS 15 sales were 400.0)"),
    "2018-09-30": (364.6, "2018-10-30", D, "net bookings (IFRS 15 sales were 367.1)"),
    "2018-12-31": (605.8, "2019-02-14", D, "net bookings (IFRS 15 sales were 562.0)"),
    "2019-03-31": (676.7, "2019-05-15", D, "net bookings (IFRS 15 sales were 516.5)"),
    "2019-06-30": (314.2, "2019-07-17", D, "net bookings (IFRS 15 sales were 363.4)"),
    "2019-09-30": (346.9, "2019-10-30", D, "net bookings (IFRS 15 sales were 334.1)"),
    "2019-12-31": (455.5, "2020-02-06", D, "net bookings (IFRS 15 sales were 416.2)"),
    "2020-03-31": (417.4, "2020-05-14", D, "net bookings (IFRS 15 sales were 481.1). Includes a reclassification of mobile revenues; without it the company gave 388.2"),
    "2020-06-30": (410.0, "2020-07-22", D, "net bookings (IFRS 15 sales were 427.3)"),
    "2020-09-30": (344.7, "2020-10-29", D, "net bookings (IFRS 15 sales were 329.7)"),
    "2020-12-31": (1001.0, "2021-02-09", D, "net bookings (IFRS 15 sales were 965.1)"),
    "2021-03-31": (484.9, "2021-05-11", D, "net bookings (IFRS 15 sales were 501.8)"),
    "2021-06-30": (326.0, "2021-07-20", D, "net bookings (IFRS 15 sales were 352.8)"),
    "2021-09-30": (392.1, "2021-10-28", D, "net bookings (IFRS 15 sales were 398.5)"),
    "2021-12-31": (746.1, "2022-02-17", D, "net bookings (IFRS 15 sales were 665.9)"),
    "2022-03-31": (664.2, "2022-05-11", D, "net bookings (IFRS 15 sales were 708.0). Company said the quarter included partnerships (amount not given)"),
    "2022-06-30": (293.3, "2022-07-21", D, "net bookings (IFRS 15 sales were 318.2)"),
    "2022-09-30": (406.1, "2022-10-27", D, "net bookings (IFRS 15 sales were 413.0). Includes first recognition of a mobile licensing partnership (Tencent, Assassin's Creed Jade); amount not given"),
    "2022-12-31": (726.9, "2023-02-16", D, "net bookings (IFRS 15 sales were 772.5). PRE-ANNOUNCED: on 2023-01-11 the company said about 725. Mobile was 43% of the quarter (licensing partnership)"),
    "2023-03-31": (313.2, "2023-05-16", D, "net bookings (IFRS 15 sales were 310.7)"),
    "2023-06-30": (267.7, "2023-07-20", D, "net bookings (IFRS 15 sales were 288.9)"),
    "2023-09-30": (554.8, "2023-10-26", D, "net bookings (IFRS 15 sales were 547.1). Company said new partnerships on the back catalogue contributed (amount not given)"),
    "2023-12-31": (626.2, "2024-02-08", D, "net bookings (IFRS 15 sales were 606.4)"),
    "2024-03-31": (872.7, "2024-05-15", D, "net bookings (IFRS 15 sales were 858.4). Includes significant business-to-business partnerships, among them licensing of Activision Blizzard cloud streaming rights (amount not given); PC was 44% of the quarter"),
    "2024-06-30": (290.0, "2024-07-18", D, "net bookings (IFRS 15 sales were 323.5)"),
    "2024-09-30": (352.3, "2024-10-30", D, "net bookings (IFRS 15 sales were 348.4). PRE-ANNOUNCED: on 2024-09-25 the company said 350 to 370"),
    "2024-12-31": (301.8, "2025-02-13", D, "net bookings (IFRS 15 sales were 318.1). PRE-ANNOUNCED: on 2025-01-09 the company said about 300"),
    "2025-03-31": (902.3, "2025-05-14", D, "net bookings (IFRS 15 sales were 909.2). Includes significant partnerships (amount not given), among them a mobile deal; Assassin's Creed Shadows released 20 March 2025"),
    "2025-06-30": (281.6, "2025-07-22", D, "net bookings (IFRS 15 sales were 310.8). A partnership expected in the quarter slipped to the next one"),
    "2025-09-30": (490.8, "2025-11-21", D, "net bookings (IFRS 15 sales were 347.1). Release postponed from 13 November 2025, shares suspended 14 to 20 November. Beat driven by partnerships (amount not given)"),
    "2025-12-31": (337.7, "2026-02-12", D, "net bookings (IFRS 15 sales were 318.4). PRE-ANNOUNCED: on 2026-01-21 the company gave an 'indicative' figure of about 330. Beat driven by partnerships"),
    "2026-03-31": (415.0, "2026-05-20", D, "net bookings (IFRS 15 sales were 419.5). PC was 55% of the quarter"),
    "2026-06-30": (255.8, "2026-07-23", D, "net bookings (IFRS 15 sales were 268.2)"),
    "2026-09-30": (388.9, "2026-11-19", D, "net bookings (IFRS 15 sales were 405.5). Company said that excluding partnerships net bookings rose more than 50% on the year"),
}

# Back-catalogue net bookings (games released in earlier financial years, including their live-service
# spending and, in recent years, partnership deals on old games). Cumulative figures as printed in the
# highlights table of each release: Q1, first half, nine months, full year.
BC_CUM = {  # financial year start: (Q1, H1, 9M, FY)
    "2018": (332.6, 564.9, 842.9, 1147.0),
    "2019": (272.5, 511.6, 764.7, 1115.8),
    "2020": (398.2, 713.1, 1019.3, 1288.4),
    "2021": (306.8, 596.2, 937.0, 1426.5),
    "2022": (256.3, 505.4, 754.8, 1004.0),
    "2023": (245.7, 694.6, 1054.6, 1498.1),
    "2024": (249.5, 494.2, 762.3, 1296.3),
    "2025": (260.4, 741.4, 1038.5, 1281.8),
    "2026": (221.0, 438.8, None, None),
}

# PC share of sales / net bookings (%), from the "breakdown by platform" table of each release.
# (share, release whose table it was read from, note)
PC = {
    "2015-09-30": (17, "2016-11-03", "year-ago comparative"), "2015-12-31": (12, "2017-02-09", "year-ago comparative"),
    "2016-03-31": (14, "2017-05-16", "year-ago comparative"), "2016-06-30": (26, "2017-07-18", "year-ago comparative"),
    "2016-09-30": (19, "2016-11-03", ""), "2016-12-31": (13, "2017-02-09", ""), "2017-03-31": (17, "2017-05-16", ""),
    "2017-06-30": (21, "2017-07-18", ""), "2017-09-30": (15, "2017-11-07", ""), "2017-12-31": (15, "2018-02-12", ""),
    "2018-03-31": (21, "2018-05-17", ""), "2018-06-30": (24, "2018-07-17", ""), "2018-09-30": (17, "2018-10-30", ""),
    "2018-12-31": (24, "2019-02-14", ""), "2019-03-31": (36, "2019-05-15", "shown as 33 a year later (2020-05-14 release)"),
    "2019-06-30": (34, "2019-07-17", ""), "2019-09-30": (22, "2019-10-30", ""), "2019-12-31": (27, "2020-02-06", ""),
    "2020-03-31": (26, "2020-05-14", "shown as 30 a year later (2021-05-11 release)"),
    "2020-06-30": (20, "2020-07-22", "shown as 21 a year later"), "2020-09-30": (32, "2020-10-29", ""),
    "2020-12-31": (21, "2021-02-09", ""), "2021-03-31": (21, "2021-05-11", ""), "2021-06-30": (24, "2021-07-20", ""),
    "2021-09-30": (20, "2021-10-28", "shown as 19 a year later"), "2021-12-31": (29, "2022-02-17", ""),
    "2022-03-31": (27, "2022-05-11", ""), "2022-06-30": (27, "2022-07-21", ""), "2022-09-30": (15, "2022-10-27", ""),
    "2022-12-31": (11, "2023-02-16", ""), "2023-03-31": (28, "2023-05-16", ""), "2023-06-30": (31, "2023-07-20", ""),
    "2023-09-30": (14, "2023-10-26", ""), "2023-12-31": (30, "2024-02-08", ""), "2024-03-31": (44, "2024-05-15", ""),
    "2024-06-30": (27, "2024-07-18", ""), "2024-09-30": (23, "2024-10-30", ""), "2024-12-31": (26, "2025-02-13", ""),
    "2025-03-31": (38, "2025-05-14", ""), "2025-06-30": (26, "2025-07-22", ""), "2025-09-30": (21, "2025-11-21", ""),
    "2025-12-31": (41, "2026-02-12", ""), "2026-03-31": (55, "2026-05-20", ""), "2026-06-30": (27, "2026-07-23", ""),
    "2026-09-30": (32, "2026-11-19", ""),
}

# The company's own target for the quarter, given at the previous results release (EUR m), and any
# later update before the quarter's results. (target text, date given, update text, update date)
GUID = {
    "2013-06-30": ("about 70", "2013-05-15", "", ""), "2013-09-30": ("about 200", "2013-07-18", "", ""),
    "2013-12-31": ("500 to 540", "2013-11-12", "", ""), "2014-03-31": ("187", "2014-02-10", "", ""),
    "2014-06-30": ("about 310", "2014-05-15", "", ""), "2014-09-30": ("about 85", "2014-07-10", "", ""),
    "2014-12-31": ("about 730", "2014-10-30", "", ""), "2015-03-31": ("about 146", "2015-02-12", "", ""),
    "2015-06-30": ("about 80", "2015-05-12", "", ""), "2015-09-30": ("about 90", "2015-07-09", "", ""),
    "2015-12-31": ("about 600", "2015-11-04", "", ""), "2016-03-31": ("about 591", "2016-02-11", "", ""),
    "2016-06-30": ("about 125", "2016-05-12", "", ""), "2016-09-30": ("about 100", "2016-07-19", "", ""),
    "2016-12-31": ("about 560", "2016-11-03", "", ""), "2017-03-31": ("644 to 684", "2017-02-09", "", ""),
    "2017-06-30": ("about 170", "2017-05-16", "", ""), "2017-09-30": ("about 190", "2017-07-18", "", ""),
    "2017-12-31": ("about 630", "2017-11-07", "about 700", "2017-12-07"),
    "2018-03-31": ("about 449", "2018-02-12", "", ""),
    "2018-06-30": ("about 350", "2018-05-17", "", ""), "2018-09-30": ("about 345", "2018-07-17", "", ""),
    "2018-12-31": ("about 600", "2018-10-30", "", ""),
    "2019-03-31": ("not given for net bookings (IFRS 15 sales about 571; full-year net bookings about 2,050)", "2019-02-14", "", ""),
    "2019-06-30": ("about 270", "2019-05-15", "", ""), "2019-09-30": ("about 310", "2019-07-17", "", ""),
    "2019-12-31": ("about 410", "2019-10-30", "", ""), "2020-03-31": ("about 333", "2020-02-06", "", ""),
    "2020-06-30": ("about 335", "2020-05-14", "", ""), "2020-09-30": ("about 290", "2020-07-22", "", ""),
    "2020-12-31": ("860 to 960", "2020-10-29", "", ""), "2021-03-31": ("464 to 524", "2021-02-09", "", ""),
    "2021-06-30": ("about 320", "2021-05-11", "", ""), "2021-09-30": ("about 340", "2021-07-20", "", ""),
    "2021-12-31": ("725 to 780", "2021-10-28", "", ""),
    "2022-03-31": ("no quarter figure found (full-year target only)", "2022-02-17", "", ""),
    "2022-06-30": ("about 280", "2022-05-11", "", ""), "2022-09-30": ("about 270", "2022-07-21", "", ""),
    "2022-12-31": ("about 830", "2022-10-27", "about 725", "2023-01-11"),
    "2023-03-31": ("no quarter figure found (full-year: down more than 10%)", "2023-02-16", "", ""),
    "2023-06-30": ("about 240", "2023-05-16", "", ""), "2023-09-30": ("about 350", "2023-07-20", "", ""),
    "2023-12-31": ("about 610", "2023-10-26", "", ""),
    "2024-03-31": ("no figure ('sharply up, record annual net bookings')", "2024-02-08", "", ""),
    "2024-06-30": ("about 275", "2024-05-15", "", ""), "2024-09-30": ("about 500", "2024-07-18", "350 to 370", "2024-09-25"),
    "2024-12-31": ("about 380", "2024-10-30", "about 300", "2025-01-09"),
    "2025-03-31": ("no quarter figure (full-year about 1.9bn, so about 956 implied)", "2025-02-13", "", ""),
    "2025-06-30": ("about 310", "2025-05-14", "", ""), "2025-09-30": ("about 450", "2025-07-22", "", ""),
    "2025-12-31": ("about 305", "2025-11-21", "about 330 ('indicative figure')", "2026-01-21"),
    "2026-03-31": ("about 390 (quoted as 'guidance of around 390m' in the 2026-05-20 release; equals the full-year target of about 1.5bn less nine months 1,110.1; the sentence that first gave it was not found in the 2026-02-12 release: date unverified)", "2026-02-12", "", ""),
    "2026-06-30": ("about 250", "2026-05-20", "", ""), "2026-09-30": ("about 370", "2026-07-23", "", ""),
    "2026-12-31": ("about 250", "2026-11-19", "", ""),
}

PREFER = ["reports", "Reports", "REPORTS"]


def url_for(idx, date):
    c = [r for r in idx if r["publication_date"][:10] == date and r["url"].lower().endswith(".pdf")
         and "slideshow" not in r["title"].lower()]
    rep = [r for r in c if any(p in r["title"] for p in PREFER)]
    if date == "2022-10-27":
        rep = [r for r in c if "H1_Earnings" in r["url"]]
    c = rep or c
    if not c:
        raise SystemExit("no document for " + date)
    r = c[0]
    t = r["publication_date"]
    stamp = "" if t[11:16] == "00:00" else f" Investor-page timestamp {t[11:16]} UTC."
    return r["url"], stamp


def main():
    idx = list(csv.DictReader(open(IDX, encoding="utf8")))
    rows = []
    for pe, (v, rel, der, what) in sorted(NB.items()):
        url, stamp = url_for(idx, rel)
        g = GUID.get(pe)
        gtxt = ""
        if g:
            gtxt = f" Company target given {g[1]}: {g[0]}."
            if g[2]:
                gtxt += f" Updated {g[3]}: {g[2]}."
        rows.append([pe, "net_bookings", v, "EUR million", rel, "exact", der, url,
                     f"Reported as {what}.{gtxt}{stamp}"])
    for fy, cum in sorted(BC_CUM.items()):
        y = int(fy)
        ends = [f"{y}-06-30", f"{y}-09-30", f"{y}-12-31", f"{y + 1}-03-31"]
        labels = ["Q1 as printed", "first half minus Q1", "nine months minus first half", "full year minus nine months"]
        prev = 0.0
        for k, c in enumerate(cum):
            if c is None:
                continue
            v = round(c - prev, 1)
            prev = c
            rel = NB[ends[k]][1]
            url, _ = url_for(idx, rel)
            rows.append([ends[k], "back_catalogue_net_bookings", v, "EUR million", rel, "exact",
                         "no (stated)" if k == 0 else f"yes: {labels[k]} (cumulative {c})", url,
                         "Net bookings from games released in earlier financial years; includes partnership deals on old games. "
                         "Earlier cumulative figures were sometimes restated slightly a year later; not adjusted here."])
    for pe, (s, rel, note) in sorted(PC.items()):
        url, _ = url_for(idx, rel)
        first = NB[pe][1]
        rows.append([pe, "pc_share_of_net_bookings", s, "percent", first, "exact", "no (printed in the platform table)", url,
                     ("Read from the " + rel + " release. " if rel != first else "") + "All PC stores together (Ubisoft's own launcher, Steam, Epic); "
                     "Steam alone is not disclosed. Whole percent only. " + (note + "." if note else "")])
        rows.append([pe, "pc_net_bookings_implied", round(NB[pe][0] * s / 100, 1), "EUR million", first, "exact",
                     f"yes: net bookings {NB[pe][0]} x PC share {s}% (share is rounded to a whole percent, so this is good to about +/- {round(NB[pe][0] * 0.005, 1)})",
                     url, "Not a figure the company prints; calculated from two figures it does print."])
    with open(OUT / "ubisoft_reported.csv", "w", newline="", encoding="utf8") as fh:
        w = csv.writer(fh)
        w.writerow(["period_end", "figure_name", "reported_value", "unit", "release_date", "release_date_source",
                    "derived", "source_url", "note"])
        w.writerows(rows)
    with open(OUT / "ubisoft_guidance.csv", "w", newline="", encoding="utf8") as fh:
        w = csv.writer(fh)
        w.writerow(["period_end", "company_target_eur_m", "target_given_date", "target_source_url",
                    "update_before_results", "update_date", "update_source_url", "reported_value", "results_release_date"])
        for pe, g in sorted(GUID.items()):
            u1 = url_for(idx, g[1])[0]
            u2 = url_for(idx, g[3])[0] if g[3] else ""
            nb = NB.get(pe, ("", "", "", ""))
            w.writerow([pe, g[0], g[1], u1, g[2], g[3], u2, nb[0], nb[1]])
    # checks: quarters add up to the full-year figures printed by the company
    FY = {"2014": 1463.8, "2015": 1394.0, "2016": 1459.9, "2017": 1731.9, "2018": 2028.6, "2019": 1534.0,
          "2020": 2240.6, "2021": 2128.5, "2022": 1739.5, "2023": 2321.4, "2024": 1846.4, "2025": 1525.1}
    for fy, tot in FY.items():
        y = int(fy)
        s = sum(NB[e][0] for e in [f"{y}-06-30", f"{y}-09-30", f"{y}-12-31", f"{y + 1}-03-31"])
        print(fy, "quarters sum", round(s, 1), "company full year", tot, "OK" if abs(s - tot) < 0.25 else "CHECK")
    n = len(NB)
    out2023 = [p for p in NB if not ("2020-01-01" <= p <= "2023-12-31")]
    print("net bookings quarters:", n, "outside 2020-2023:", len(out2023), "rows written:", len(rows))


if __name__ == "__main__":
    main()
