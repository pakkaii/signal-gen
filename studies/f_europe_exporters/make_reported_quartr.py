"""Writes mowi_reported.csv and remy_reported.csv from figures read through the owner's Quartr connection on 22 Nov 2026.

Run:  .venv/Scripts/python -I studies/f_europe_exporters/make_reported_quartr.py

Every figure below was typed from a Quartr page (the company's own results slides); the page link is in the row.
Mowi's total harvest for Q1 2018 to Q3 2022 is kept from the earlier mowi_reported.csv (mowi.com news posts), and was
checked against the Quartr pages where both exist. Nothing is estimated except release dates flagged release_estimated.
"""
import csv
import pathlib

HERE = pathlib.Path(__file__).resolve().parent
Q = "https://web.quartr.com/m/sources/"

# ------------------------------------------------------------------ Mowi
# period_end: (total GWT, year-ago in same slide or None, total source, full-report date)
REPORT_DATE = {
    "2018-03-31": "2018-05-09", "2018-06-30": "2018-08-22", "2018-09-30": "2018-10-31", "2018-12-31": "2019-02-13",
    "2019-03-31": "2019-05-07", "2019-06-30": "2019-08-21", "2019-09-30": "2019-10-30", "2019-12-31": "2020-02-12",
    "2020-03-31": "2020-05-13", "2020-06-30": "2020-08-26", "2020-09-30": "2020-11-04", "2020-12-31": "2021-02-17",
    "2021-03-31": "2021-05-19", "2021-06-30": "2021-08-25", "2021-09-30": "2021-11-10", "2021-12-31": "2022-02-16",
    "2022-03-31": "2022-05-11", "2022-06-30": "2022-08-24", "2022-09-30": "2022-11-09", "2022-12-31": "2023-02-15",
    "2023-03-31": "2023-05-10", "2023-06-30": "2023-08-23", "2023-09-30": "2023-11-08", "2023-12-31": "2024-02-14",
    "2024-03-31": "2024-05-08", "2024-06-30": "2024-08-21", "2024-09-30": "2024-11-06", "2024-12-31": "2025-02-12",
    "2025-03-31": "2025-05-14", "2025-06-30": "2025-08-20", "2025-09-30": "2025-11-05", "2025-12-31": "2026-02-11",
    "2026-03-31": "2026-05-13", "2026-06-30": "2026-08-18", "2026-09-30": "2026-11-04",
}
# total harvest read through Quartr: value, year-ago shown beside it (None if not read), page, "own" or "next" (comparison column of a later deck)
TOTAL = {
    "2018-12-31": (105783, None, "s303478003", "next"),
    "2019-12-31": (116314, 105783, "s303478003", "own"),
    "2022-12-31": (130549, None, "s64214404205", "next"),
    "2023-03-31": (102944, 96600, "s68130850344", "own"),
    "2023-06-30": (107482, 102679, "s47949828005", "own"),
    "2023-09-30": (135004, None, "s57393492560", "next"),
    "2023-12-31": (129234, 130549, "s64214404205", "own"),
    "2024-03-31": (96495, None, "s71892873588", "next"),
    "2024-06-30": (110419, None, "s60504988461", "next"),
    "2024-09-30": (161020, 135004, "s57393492560", "own"),
    "2024-12-31": (133596, 129234, "s78016873310", "own"),
    "2025-03-31": (108064, 96495, "s71892873588", "own"),
    "2025-06-30": (133239, 110419, "s60504988461", "own"),
    "2025-09-30": (165640, 161020, "s63480820872", "own"),
    "2025-12-31": (151927, 133596, "s63989264372", "own"),
    "2026-03-31": (136477, 108064, "s44934471642", "own"),
    "2026-06-30": (149911, 133239, "s47688242344", "own"),
    "2026-09-30": (185641, 165640, "s81374905802", "own"),
}
# Norway ("salmon of Norwegian origin"): harvest GWT, price achievement % of reference price, page, own/next
NORWAY = {
    "2018-12-31": (58602, 101, "s302359760", "next"), "2019-03-31": (56135, 97, "s175598130", "next"),
    "2019-06-30": (51368, 100, "s329796793", "next"), "2019-09-30": (63407, 110, "s58214397811", "next"),
    "2019-12-31": (65970, 102, "s302359760", "own"), "2020-03-31": (50492, 89, "s175598130", "own"),
    "2020-06-30": (56598, 98, "s329796793", "own"), "2020-09-30": (76453, 102, "s58214397811", "own"),
    "2020-12-31": (78473, 106, "s75919821845", "own"), "2021-03-31": (74992, 92, "s84150310667", "own"),
    "2021-06-30": (56085, 92, "s82759729375", "own"), "2021-09-30": (71024, 102, "s52029601693", "own"),
    "2021-12-31": (71103, 95, "s56559680490", "own"), "2022-03-31": (59424, 89, "s220454113", "own"),
    "2022-06-30": (59815, 82, "s300994258", "own"), "2022-09-30": (87415, 101, "s220025908", "own"),
    "2022-12-31": (87065, 100, "s65857398461", "own"), "2023-03-31": (65627, 93, "s54585207500", "own"),
    "2023-06-30": (61469, 95, "s49220723994", "own"), "2023-09-30": (86228, 108, "s79168902368", "own"),
    "2023-12-31": (81177, 106, "s73602299703", "next"), "2024-03-31": (54711, 83, "s56637339137", "own"),
    "2024-06-30": (59364, 84, "s61319254229", "own"), "2024-09-30": (105776, 111, "s66304207153", "next"),
    "2024-12-31": (83649, 112, "s73602299703", "own"), "2025-03-31": (61703, 104, "s74041166465", "own"),
    "2025-06-30": (72600, 111, "s82932135627", "own"), "2025-09-30": (99444, 113, "s66304207153", "own"),
    "2025-12-31": (98174, 105, "s61912424295", "own"), "2026-03-31": (75559, 104, "s84942367763", "own"),
    "2026-06-30": (85231, 104, "s62566214844", "own"), "2026-09-30": (133788, 106, "s47419941755", "own"),
}
OLD_TOTAL = {  # kept from the earlier file (mowi.com news posts)
    "2018-03-31": (81212, "https://mowi.com/news/q12019/"), "2018-06-30": (78346, "https://mowi.com/news/best-second-quarter-ever-for-mowi/"),
    "2018-09-30": (109896, "https://mowi.com/news/record-high-volumes-for-mowi-in-the-third-quarter/"), "2019-03-31": (104118, "https://mowi.com/news/q12019/"),
    "2019-06-30": (98483, "https://mowi.com/news/best-second-quarter-ever-for-mowi/"),
    "2019-09-30": (116989, "https://mowi.com/news/record-high-volumes-for-mowi-in-the-third-quarter/"),
    "2019-12-31": (116314, "https://mowi.com/news/record-high-volumes-for-mowi-in-2020/"),
    "2020-03-31": (83119, "https://mowi.com/news/operational-ebit-of-eur-109-million-in-the-first-quarter-for-mowi/"),
    "2020-06-30": (104303, "https://mowi.com/news/operational-ebit-of-eur-99-million-in-the-second-quarter-for-mowi/"),
    "2020-09-30": (125773, "https://mowi.com/news/operational-ebit-of-eur-80-million-in-the-third-quarter-for-mowi/"),
    "2020-12-31": (126634, "https://mowi.com/news/record-high-volumes-for-mowi-in-2020/"),
    "2021-03-31": (125468, "https://mowi.com/news/record-high-q1-volumes-and-lower-farming-cost-for-mowi/"),
    "2021-06-30": (107977, "https://mowi.com/news/improved-results-for-mowi-on-strong-salmon-demand/"),
    "2021-09-30": (117115, "https://mowi.com/news/record-high-third-quarter-revenues-for-mowi/"),
    "2021-12-31": (115040, "https://mowi.com/news/record-high-volumes-and-revenues-for-mowi-in-2021/"),
    "2022-03-31": (96600, "https://mowi.com/news/earnings-almost-double-to-reach-record-high-levels-for-mowi/"),
    "2022-06-30": (102679, "https://mowi.com/news/record-result-for-mowi-in-the-second-quarter/"),
    "2022-09-30": (133808, "https://mowi.com/news/yet-another-record-breaking-quarter-for-mowi-overshadowed-by-infamous-tax-proposal/"),
}
TRADING_UPDATE = {"2026-09-30": "2026-10-19"}      # the only trading-update date known (ideas.csv); Quartr lists no trading-update events for Mowi
NOVA_SEA = {"2025-12-31", "2026-03-31", "2026-06-30", "2026-09-30"}


def mowi():
    rows = []
    for pe in sorted(REPORT_DATE):
        if pe in TOTAL:
            v, ya, page, kind = TOTAL[pe]
            url = Q + page
            note = "harvest volume, tonnes gutted weight; Quartr, 'Key financials' slide of " + ("this quarter's results deck" if kind == "own" else "a later results deck (comparison column)")
            if pe in OLD_TOTAL:
                note += "; equals the mowi.com news-post figure kept before" if OLD_TOTAL[pe][0] == v else "; DIFFERS from the earlier news-post figure %d" % OLD_TOTAL[pe][0]
        elif pe in OLD_TOTAL:
            v, url = OLD_TOTAL[pe]
            ya = None
            note = "harvest volume, tonnes gutted weight; kept from the earlier file (mowi.com news post); not re-read through Quartr"
        else:
            continue
        n = NORWAY.get(pe)
        if pe in NOVA_SEA:
            note += "; includes Nova Sea (bought October 2025, consolidated from Q4 2025), which the year-ago figure does not"
        rows.append({"period_end": pe, "reported_value": v, "release_date": REPORT_DATE[pe], "release_estimated": False, "source_url": url, "note": note,
                     "yearago_same_filing": ya if ya else "", "norway_harvest": n[0] if n else "",
                     "norway_price_achievement_pct": n[1] if n else "", "norway_source_url": Q + n[2] if n else "",
                     "norway_note": ("Norway slide of " + ("this quarter's deck" if n[3] == "own" else "a later deck (comparison column)")) if n else "not collected",
                     "trading_update_date": TRADING_UPDATE.get(pe, "")})
    with open(HERE / "mowi_reported.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    print("mowi rows", len(rows), "with Norway", sum(1 for r in rows if r["norway_harvest"] != ""))
    for y in range(2018, 2026):
        t = [r["reported_value"] for r in rows if r["period_end"].startswith(str(y))]
        nw = [r["norway_harvest"] for r in rows if r["period_end"].startswith(str(y)) and r["norway_harvest"] != ""]
        print(y, "total", sum(t) if len(t) == 4 else "incomplete", "norway", sum(nw) if len(nw) == 4 else "incomplete")


# ------------------------------------------------------------------ Remy Cointreau, Cognac division sales, EUR m
P1, P2 = "s43447032399", "s44182143242"          # April 2022 sales deck, 'Quarterly sales by division' 1/2 and 2/2
P3, P4 = "s72764991049", "s79691799593"          # April 2024 sales deck
P5, P6 = "s78811675534", "s57401013854"          # April 2026 sales deck
P7 = "s78858132382"                              # October 2026 sales release, appendix
REMY = [  # period_end, value, release date, estimated?, page, own or comparison column
    ("2020-06-30", 98.7, "2020-07-21", True, P1, "cmp"), ("2020-09-30", 206.8, "2020-10-23", True, P1, "cmp"),
    ("2020-12-31", 267.0, "2021-01-26", True, P2, "cmp"), ("2021-03-31", 162.5, "2021-04-29", True, P2, "cmp"),
    ("2021-06-30", 199.6, "2021-07-20", False, P1, "own"), ("2021-09-30", 265.0, "2021-10-22", True, P1, "own"),
    ("2021-12-31", 332.7, "2022-01-25", False, P2, "own"), ("2022-03-31", 151.0, "2022-04-29", False, P2, "own"),
    ("2022-06-30", 292.3, "2022-07-26", False, P3, "cmp"), ("2022-09-30", 345.9, "2022-10-25", False, P3, "cmp"),
    ("2022-12-31", 314.0, "2023-01-27", False, P4, "cmp"), ("2023-03-31", 147.9, "2023-04-28", False, P4, "cmp"),
    ("2023-06-30", 155.1, "2023-07-25", False, P3, "own"), ("2023-09-30", 261.0, "2023-10-27", False, P3, "own"),
    ("2023-12-31", 197.1, "2024-01-26", False, P4, "own"), ("2024-03-31", 165.4, "2024-04-26", False, P4, "own"),
    ("2024-06-30", 135.5, "2024-07-24", False, P5, "cmp"), ("2024-09-30", 206.0, "2024-10-25", False, P5, "cmp"),
    ("2024-12-31", 155.7, "2025-01-29", False, P6, "cmp"), ("2025-03-31", 114.6, "2025-04-30", False, P6, "cmp"),
    ("2025-06-30", 131.3, "2025-07-25", False, P5, "own"), ("2025-09-30", 168.9, "2025-10-30", False, P5, "own"),
    ("2025-12-31", 150.2, "2026-01-29", False, P6, "own"), ("2026-03-31", 123.2, "2026-04-30", False, P6, "own"),
    ("2026-06-30", 141.9, "2026-07-29", False, P7, "own"), ("2026-09-30", 196.8, "2026-10-28", False, P7, "own"),
]


def remy():
    val = {r[0]: r[1] for r in REMY}
    rows = []
    for pe, v, rel, est, page, kind in REMY:
        ya_pe = str(int(pe[:4]) - 1) + pe[4:]
        note = "Cognac division sales, EUR m, reported (not organic); Quartr, quarterly table of " + \
               ("the company's sales deck or release for the year this quarter belongs to" if kind == "own" else "the following year's April sales deck (comparison column, as restated if at all)")
        note += "; release date " + ("ESTIMATED: that sales release is not in Quartr (same weekday pattern as neighbouring years)" if est else "is the Quartr event date of the sales release")
        rows.append({"period_end": pe, "reported_value": v, "release_date": rel, "release_estimated": est, "source_url": Q + page, "note": note,
                     "yearago_same_filing": val.get(ya_pe, "") if kind == "own" else ""})
    with open(HERE / "remy_reported.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    print("remy rows", len(rows))
    for fy in range(2020, 2026):
        q = [val[k] for k in (f"{fy}-06-30", f"{fy}-09-30", f"{fy}-12-31", f"{fy + 1}-03-31")]
        print(f"FY{fy}/{fy + 1 - 2000}", round(sum(q), 1))


if __name__ == "__main__":
    mowi()
    remy()
