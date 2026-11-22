"""Writes reported/pearlabyss_reported.csv from figures read by hand from Pearl Abyss's own earnings
releases (PDF decks and, from 1Q26, "earnings letters") on its investor-relations board.

Run:  .venv/Scripts/python -I studies/f_steam_players/make_pearlabyss_reported.py

Every value is typed from the text of the document named in source_url (downloaded by get_pearlabyss.py,
converted with pdftotext). Values are FIRST-REPORTED unless the note says otherwise: Pearl Abyss restates
earlier quarters in later decks (accounting changes, and in 2026 the sale of CCP Games), so a later deck
can show a different number for the same quarter. Nothing is estimated.
"""
import csv
import pathlib

HERE = pathlib.Path(__file__).resolve().parent
OUT = HERE / "reported" / "pearlabyss_reported.csv"
B = "https://www.pearlabyss.com/Board/Detail?_boardNo="

# quarter -> (period_end, release_date, release_date_source, board number of the quarter's own release)
Q = {
    "3Q17": ("2017-09-30", "", "estimated: mid-November 2017, date not found (unverified)", None),
    "4Q17": ("2017-12-31", "2018-02-13", "from calendar (press report of the announcement, greened.kr; not on the company board)", None),
    "1Q18": ("2018-03-31", "2018-05-11", "from calendar (company IR board post date)", 149),
    "2Q18": ("2018-06-30", "2018-08-10", "from calendar (company IR board post date)", 177),
    "3Q18": ("2018-09-30", "2018-11-09", "from calendar (company IR board post date)", 215),
    "4Q18": ("2018-12-31", "2019-02-14", "from calendar (company IR board post date)", 254),
    "1Q19": ("2019-03-31", "2019-05-10", "from calendar (company IR board post date)", 302),
    "2Q19": ("2019-06-30", "2019-08-09", "from calendar (company IR board post date)", 368),
    "3Q19": ("2019-09-30", "2019-11-08", "from calendar (company IR board post date)", 431),
    "4Q19": ("2019-12-31", "2020-02-13", "from calendar (company IR board post date)", 516),
    "1Q20": ("2020-03-31", "2020-05-13", "from calendar (company IR board post date)", 575),
    "2Q20": ("2020-06-30", "2020-08-13", "from calendar (company IR board post date)", 642),
    "3Q20": ("2020-09-30", "2020-11-12", "exact (press reports dated 12 Nov 2020; the company board shows 11 Nov 2020)", 1373),
    "4Q20": ("2020-12-31", "2021-02-16", "from calendar (company IR board post date)", 1485),
    "1Q21": ("2021-03-31", "2021-05-12", "from calendar (company IR board post date)", 11763),
    "2Q21": ("2021-06-30", "2021-08-12", "from calendar (company IR board post date)", 12042),
    "3Q21": ("2021-09-30", "2021-11-10", "exact (company IR board post date, matches press reports)", 12292),
    "4Q21": ("2021-12-31", "2022-02-15", "from calendar (company IR board post date)", 12463),
    "1Q22": ("2022-03-31", "2022-05-12", "from calendar (company IR board post date)", 12595),
    "2Q22": ("2022-06-30", "2022-08-11", "from calendar (company IR board post date)", 12793),
    "3Q22": ("2022-09-30", "2022-11-09", "from calendar (company IR board post date; the post has no attachment)", 12940),
    "4Q22": ("2022-12-31", "2023-02-14", "from calendar (company IR board post date; the post has no attachment)", 13108),
    "1Q23": ("2023-03-31", "2023-05-11", "from calendar (company IR board post date; the post has no attachment)", 13279),
    "2Q23": ("2023-06-30", "2023-08-10", "from calendar (company IR board post date)", 13408),
    "3Q23": ("2023-09-30", "2023-11-09", "from calendar (company IR board post date)", 13519),
    "4Q23": ("2023-12-31", "2024-02-15", "from calendar (company IR board post date)", 13633),
    "1Q24": ("2024-03-31", "2024-05-10", "from calendar (company IR board post date)", 13744),
    "2Q24": ("2024-06-30", "2024-08-08", "from calendar (company IR board post date)", 13849),
    "3Q24": ("2024-09-30", "2024-11-11", "from calendar (company IR board post date)", 14008),
    "4Q24": ("2024-12-31", "2025-02-11", "from calendar (company IR board post date)", 14138),
    "1Q25": ("2025-03-31", "2025-05-13", "from calendar (company IR board post date)", 14288),
    "2Q25": ("2025-06-30", "2025-08-13", "from calendar (company IR board post date)", 14399),
    "3Q25": ("2025-09-30", "2025-11-12", "exact (company IR board post date, matches press reports)", 14513),
    "4Q25": ("2025-12-31", "2026-02-12", "exact (company IR board post date, matches press reports)", 14624),
    "1Q26": ("2026-03-31", "2026-05-12", "exact (company IR board post date, matches press reports)", 14789),
    "2Q26": ("2026-06-30", "2026-08-11", "exact (company IR board post date, matches press reports)", 15177),
    "3Q26": ("2026-09-30", "2026-11-12", "exact (company IR board post date, matches press reports)", 15330),
}
OWN = "from the quarter's own release"
GAME_PRESS = "https://www.gamemeca.com/en/mv.php?gid=1771421"

rows = []


def add(q, name, value, unit, derived="no", src=None, note=""):
    pe, rd, rds, no = Q[q]
    rows.append([pe, name, value, unit, rd, rds, derived, src or (B + str(no)), note])


# ---------------------------------------------------------------- total operating revenue (consolidated)
TOTAL = {  # quarter: (value in billion KRW, source board number or None for own, note)
    "3Q17": (27.6, 149, "read from the 1Q18 release (five-quarter chart); the quarter's own release was not found, so this may differ from the first-reported value. Calendar-year quarter (the company then had a June year-end)"),
    "4Q17": (24.8, 149, "read from the 1Q18 release (five-quarter chart); the quarter's own release is not on the company board"),
    "1Q18": (75.5, None, OWN), "2Q18": (112.7, None, OWN), "3Q18": (117.0, None, OWN),
    "4Q18": (99.1, None, OWN + "; includes EVE (CCP Games) from 23 Oct 2018. Later decks show 99.6"),
    "1Q19": (130.8, None, OWN + ". Restated to 132.6 from the 2Q19 release onward"),
    "2Q19": (152.3, None, OWN + ". Restated to 143.8 in the 2Q20 release"),
    "3Q19": (134.4, None, OWN + ". Restated to 134.5 / 134.0 in 2020 releases"),
    "4Q19": (119.6, None, OWN + ". Restated to 116.6, 121.6 and 122.2 in 2020 releases"),
    "1Q20": (133.2, None, OWN), "2Q20": (131.7, None, OWN), "3Q20": (118.3, None, OWN),
    "4Q20": (105.6, None, OWN),
    "1Q21": (100.9, None, OWN + ". Pearl Abyss took over publishing of Black Desert PC in North America and Europe from Kakao Games on 25 Feb 2021 (scope change)"),
    "2Q21": (88.5, None, OWN + "; 88,520 million in the 2Q22 appendix"),
    "3Q21": (96.4, None, OWN + "; 96,400 million in the 2Q22 appendix"),
    "4Q21": (118.0, None, OWN + "; 117,975 million. Includes 32.6 billion of non-game 'other' revenue (total minus the two game lines); cause not stated in the deck text (unverified: investment gains at the Pearl Abyss Capital subsidiary)"),
    "1Q22": (91.4, None, OWN + "; 91,429 million"),
    "2Q22": (94.0, None, OWN + "; 94,028 million"),
    "3Q22": (97.3, 13408, "97,270 million, read from the 2Q23 release appendix; the 3Q22 post on the company board has no attachment, so first-reported value not confirmed"),
    "4Q22": (103.0, 13408, "102,952 million, read from the 2Q23 release appendix; the 4Q22 post has no attachment, so first-reported value not confirmed"),
    "1Q23": (85.8, 13408, "85,757 million, read from the 2Q23 release appendix; the 1Q23 post has no attachment, so first-reported value not confirmed"),
    "2Q23": (78.4, None, OWN + "; 78,356 million"),
    "3Q23": (84.9, None, OWN + "; 84,926 million"),
    "4Q23": (84.4, None, OWN), "1Q24": (85.4, None, OWN), "2Q24": (81.8, None, OWN),
    "3Q24": (79.5, None, OWN + "; 79,453 million"),
    "4Q24": (95.7, None, OWN + "; 95,730 million"),
    "1Q25": (83.7, None, OWN + "; 83,685 million"),
    "2Q25": (79.6, None, OWN + "; 79,562 million"),
    "3Q25": (106.8, None, OWN + "; 106,818 million"),
    "4Q25": (95.5, "press", "as first reported on 12 Feb 2026 including EVE; taken from press coverage of the release because the company's 4Q25 PDF has no readable text layer (unverified against the company document)"),
    "1Q26": (328.5, None, OWN + "; 328,498 million. Continuing operations only: EVE (CCP Games, renamed Fenris Creations) was sold on 6 May 2026 and is excluded. Crimson Desert launched 19 Mar 2026"),
    "2Q26": (192.6, None, OWN + "; 192,610 million. Continuing operations (no EVE)"),
    "3Q26": (101.5, None, OWN + "; 101,503 million. Continuing operations (no EVE)"),
}
for q, (v, src, note) in TOTAL.items():
    s = GAME_PRESS if src == "press" else (B + str(src) if src else None)
    add(q, "total_operating_revenue", v, "KRW billion", "no", s, note)

# the same total restated without EVE (continuing operations), from the 2026 earnings letters
for q, v, no in [("1Q25", 63225, 14789), ("2Q25", 55385, 14789), ("3Q25", 85973, 14789), ("4Q25", 68132, 14789)]:
    add(q, "total_operating_revenue_excl_eve_restated", round(v / 1000, 1), "KRW billion", "no", B + str(no),
        f"{v:,} million; restated in the 1Q26 earnings letter (12 May 2026) to leave out EVE after its sale. Not known at the quarter's own release date: use only as the year-ago base for 2026 growth")

# ---------------------------------------------------------------- Black Desert IP revenue (PC + console + mobile, all regions)
BD = {
    "1Q18": (75.5, None, "all revenue was Black Desert before the CCP purchase; PC 33.9 and mobile 41.6 in the same release"),
    "2Q18": (112.7, None, "all revenue was Black Desert; PC 29.9 and mobile 82.8 in the 3Q18 release"),
    "3Q18": (117.0, None, "all revenue was Black Desert; PC 27.3 and mobile 89.7 in the same release"),
    "4Q18": (86.2, None, OWN + ". Later decks show 86.8"),
    "1Q19": (116.3, None, OWN + ". Restated to 118.1 from the 2Q19 release"),
    "2Q19": (137.4, None, OWN + ". Restated to 128.8 in the 2Q20 release"),
    "3Q19": (119.8, None, OWN + ". Restated to 119.3 in the 3Q20 release"),
    "4Q19": (102.0, None, OWN + ". Restated to 102.3, 107.3 and 107.8 in 2020 releases"),
    "1Q20": (118.6, None, OWN), "2Q20": (111.5, None, OWN), "3Q20": (96.2, None, OWN), "4Q20": (84.4, None, OWN),
    "1Q21": (82.9, None, OWN + ". North America/Europe PC self-published from 25 Feb 2021; the release gives 20.0 billion of net bookings there for 25 Feb to 31 Mar"),
    "2Q21": (69.3, None, OWN), "3Q21": (70.9, None, OWN), "4Q21": (67.0, None, OWN), "1Q22": (70.9, None, OWN),
    "2Q22": (74.3, None, OWN),
    "3Q22": (76.6, 13408, "read from the 2Q23 release chart; the 3Q22 post has no attachment"),
    "4Q22": (71.2, 13408, "read from the 2Q23 release chart; the 4Q22 post has no attachment"),
    "1Q23": (67.5, 13408, "read from the 2Q23 release chart; the 1Q23 post has no attachment"),
    "2Q23": (56.5, None, OWN), "3Q23": (68.4, None, OWN), "4Q23": (60.1, None, OWN), "1Q24": (66.8, None, OWN),
    "2Q24": (60.0, None, OWN), "3Q24": (54.0, None, OWN),
    "4Q24": (69.2, 14399, "read from the 2Q25 release chart; the 4Q24 release itself gave only 'game' revenue of 91.1 (Black Desert plus EVE). Black Desert PC launched in China on 24 Oct 2024"),
    "1Q25": (63.0, 14399, "read from the 2Q25 release chart; the 1Q25 release itself gave only 'game' revenue of 83.5"),
    "2Q25": (54.9, None, OWN), "3Q25": (79.5, None, OWN),
    "4Q25": (63.0, 14789, "read from the 1Q26 earnings letter; press coverage of the 4Q25 release gave the same 63.0"),
    "1Q26": (61.6, None, OWN), "2Q26": (55.0, None, OWN), "3Q26": (61.0, None, OWN),
}
for q, (v, src, note) in BD.items():
    add(q, "black_desert_ip_revenue", v, "KRW billion", "no", B + str(src) if src else None, note)

# ---------------------------------------------------------------- EVE IP revenue (CCP Games; consolidated 23 Oct 2018 to 6 May 2026)
EVE = {
    "4Q18": (12.9, None, OWN + "; 70 days only (from 23 Oct 2018). Later decks show 12.8"),
    "1Q19": (14.5, None, OWN), "2Q19": (14.9, None, OWN), "3Q19": (14.6, None, OWN),
    "4Q19": (15.6, None, OWN + ". Restated to 12.4 in 2020 releases"),
    "1Q20": (14.3, None, OWN), "2Q20": (18.9, None, OWN), "3Q20": (21.3, None, OWN), "4Q20": (19.1, None, OWN),
    "1Q21": (17.6, None, OWN), "2Q21": (18.1, None, OWN), "3Q21": (18.8, None, OWN), "4Q21": (18.4, None, OWN),
    "1Q22": (18.2, None, OWN), "2Q22": (17.6, None, OWN),
    "3Q22": (19.4, 13408, "read from the 2Q23 release chart"), "4Q22": (17.3, 13408, "read from the 2Q23 release chart"),
    "1Q23": (16.9, 13408, "read from the 2Q23 release chart"),
    "2Q23": (20.2, None, OWN), "3Q23": (16.0, None, OWN), "4Q23": (19.9, None, OWN), "1Q24": (18.0, None, OWN),
    "2Q24": (21.6, None, OWN), "3Q24": (20.5, None, OWN),
    "4Q24": (22.0, 14399, "read from the 2Q25 release chart"), "1Q25": (20.5, 14399, "read from the 2Q25 release chart"),
    "2Q25": (24.2, None, OWN), "3Q25": (20.8, None, OWN),
}
for q, (v, src, note) in EVE.items():
    add(q, "eve_ip_revenue", v, "KRW billion", "no", B + str(src) if src else None, note)
add("4Q25", "eve_ip_revenue", 27.3, "KRW billion", "no",
    "https://www.ceoscoredaily.com/page/view/2026021213573398200",
    "from press coverage of the 12 Feb 2026 release (web-search summary of Korean reports); company PDF has no readable text (unverified). Last quarter reported with EVE")

# ---------------------------------------------------------------- Crimson Desert (launched 19 Mar 2026; paid game)
add("1Q26", "crimson_desert_revenue", 266.5, "KRW billion", "no", None,
    "13 days of sales (launch 19 Mar 2026). Console and PC about 50:50. Average revenue per copy about KRW 74 thousand (stated in the 2Q26 letter). Physical-copy revenue was booked below sell-through")
add("2Q26", "crimson_desert_revenue", 136.1, "KRW billion", "no", None,
    "2.11 million copies sold in the quarter; about KRW 63 thousand per copy. 20% of physical-distributor settlements held back as a refund reserve, to be booked over the second half of 2026")
add("3Q26", "crimson_desert_revenue", 40.6, "KRW billion", "no", None,
    "0.68 million copies sold in the quarter; about KRW 59 thousand per copy; first discount and Enhanced Edition in the quarter")
add("2Q26", "crimson_desert_units_sold", 2.11, "million copies in the quarter", "no", None,
    "digital 1.72 million (82%), physical 0.39 million (18%); all platforms")
add("3Q26", "crimson_desert_units_sold", 0.68, "million copies in the quarter", "no", None, "all platforms")

# ---------------------------------------------------------------- PC share of revenue (all games, own launcher + Steam + other PC stores together)
PC = {
    "1Q18": (45, 254, "read from the 4Q18 release chart (PC against mobile only)"),
    "2Q18": (27, 254, "read from the 4Q18 release chart"), "3Q18": (23, 254, "read from the 4Q18 release chart"),
    "4Q18": (38, None, OWN), "1Q19": (31, None, OWN), "2Q19": (27, None, OWN), "3Q19": (31, None, OWN),
    "4Q19": (36, None, OWN), "1Q20": (35, None, OWN), "2Q20": (44, None, OWN), "3Q20": (46, None, OWN),
    "4Q20": (49, None, OWN), "1Q21": (53, None, OWN), "2Q21": (65, None, OWN), "3Q21": (62, None, OWN),
    "4Q21": (67, None, OWN), "1Q22": (70, None, OWN), "2Q22": (72, None, OWN),
    "3Q22": (77, 13408, "read from the 2Q23 release chart"), "4Q22": (77, 13408, "read from the 2Q23 release chart"),
    "1Q23": (74, 13408, "read from the 2Q23 release chart"),
    "2Q23": (79, None, OWN), "3Q23": (81, None, OWN), "4Q23": (83, None, OWN), "1Q24": (69, None, OWN),
    "2Q24": (75, None, OWN), "3Q24": (76, None, OWN), "4Q24": (76, None, OWN),
    "1Q25": (81, 14399, "read from the 2Q25 release chart; the 1Q25 release text has no platform chart"),
    "2Q25": (85, None, OWN), "3Q25": (85, None, OWN),
    "4Q25": (76, 14789, "continuing-operations basis (without EVE), read from the 1Q26 letter; press coverage of the original 4Q25 release gave 82% including EVE"),
    "1Q26": (59, None, OWN + "; console 38%, mobile 3%"),
    "2Q26": (61, None, OWN + "; console 34%, mobile 5%"),
    "3Q26": (74, None, OWN + "; console 19%, mobile 7%"),
}
for q, (v, src, note) in PC.items():
    add(q, "pc_share_of_revenue_pct", v, "percent of revenue", "no", B + str(src) if src else None,
        "chart label, whole percent. PC = all PC channels (own launcher, Steam, other); to 4Q25 as first reported it includes EVE. " + note)

rows.sort(key=lambda r: (r[1], r[0]))
OUT.parent.mkdir(exist_ok=True)
with open(OUT, "w", newline="", encoding="utf-8") as fh:
    w = csv.writer(fh)
    w.writerow(["period_end", "figure_name", "reported_value", "unit", "release_date", "release_date_source",
                "derived", "source_url", "note"])
    w.writerows(rows)

from collections import Counter
c = Counter(r[1] for r in rows)
for k, v in c.items():
    print(f"{k}: {v} quarters")
# consistency check: games sum against total
tot = {r[0]: r[2] for r in rows if r[1] == "total_operating_revenue"}
for pe in sorted(tot):
    parts = sum(r[2] for r in rows if r[0] == pe and r[1] in ("black_desert_ip_revenue", "eve_ip_revenue", "crimson_desert_revenue"))
    if parts:
        print(pe, "total", tot[pe], "games", round(parts, 1), "other", round(tot[pe] - parts, 1))
