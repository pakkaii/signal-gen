"""Writes bmw_reported.csv and renault_reported.csv, and adds four earlier quarters to polestar_reported.csv.

Run:  .venv/Scripts/python -I studies/f_car_registrations/make_reported_quartr.py

Every number below was read from the company's own documents through the owner's Quartr connection on
22 November 2026 (one Quartr page link per printed figure). Nothing is estimated: a quarter is either a printed
figure or printed running totals subtracted from each other, and the note says which. Release dates not found
in the documents are filled with the company's usual gap and marked release_estimated.
"""
import pathlib

import pandas as pd

HERE = pathlib.Path(__file__).resolve().parent
Q = "https://web.quartr.com/m/sources/"
COLS = ["period_end", "reported_value", "release_date", "release_estimated", "source_url", "note"]


def qend(y, q):
    return (pd.Period(f"{y}Q{q}", freq="Q").end_time.normalize()).strftime("%Y-%m-%d")


def plus(d, days):
    return (pd.Timestamp(d) + pd.Timedelta(days=days)).strftime("%Y-%m-%d")


# ------------------------------------------------------------------ BMW Group: battery-electric (BEV) deliveries, worldwide
# Running totals from January, as printed in "BMW Group - deliveries of electrified models" (quarterly statements,
# half-year reports, annual reports). (value, Quartr page, which document's column)
BMW_CUM = {
    (2020, 1): (6457, "s44301929307", "Q1 2021 statement, prior-year column (footnoted as adjusted)"),
    (2020, 2): (12712, "s51515745410", "half-year report 2021, prior-year column (footnoted as adjusted)"),
    (2020, 3): (26957, "s49753668768", "Q3 2021 statement, prior-year column (footnoted as adjusted)"),
    (2020, 4): (44541, "s75206659317", "annual report 2020"),
    (2021, 1): (14161, "s44301929307", "Q1 2021 statement"),
    (2021, 2): (36087, "s51515745410", "half-year report 2021"),
    (2021, 3): (59688, "s49753668768", "Q3 2021 statement"),
    (2021, 4): (103854, "s74328295465", "annual report 2021"),
    (2022, 1): (35289, "s50591505208", "Q1 2022 statement"),
    (2022, 2): (75890, "s44230187695", "half-year report 2022"),
    (2022, 3): (128195, "s68519576238", "Q3 2022 statement"),
    (2022, 4): (215752, "s54466773223", "annual report 2022"),
    (2023, 1): (64647, "s68420905903", "Q1 2023 statement"),
    (2023, 2): (152936, "s67981223899", "half-year report 2023"),
    (2023, 3): (246867, "s67947333109", "Q3 2023 statement"),
    (2023, 4): (375716, "s65505515770", "annual report 2023"),
    (2024, 1): (82689, "s62745736694", "Q1 2025 statement, prior-year column"),
    (2024, 2): (190614, "s85859898202", "half-year report 2024"),
    (2024, 3): (294052, "s59072173536", "Q3 2025 statement, prior-year column"),
    (2024, 4): (426536, "s46105387645", "annual report 2024"),
    (2025, 1): (109513, "s62745736694", "Q1 2025 statement"),
    (2025, 2): (220583, "s53008241672", "half-year report 2025"),
    (2025, 3): (323447, "s74258361448", "sales release of 7 October 2025 (the Q3 2026 statement later shows 323,437)"),
    (2025, 4): (442059, "s64653043278", "annual report 2025"),
    (2026, 1): (87488, "s73865562000", "Q1 2026 statement"),
    (2026, 2): (204295, "s76785684687", "half-year report 2026"),
    (2026, 3): (314552, "s45922894999", "Q3 2026 statement"),
}
BMW_RELEASE = {(2025, 3): "2025-10-07", (2026, 3): "2026-10-13"}     # found: Quartr event date; ideas.csv row 295
BMW_EXTRA = {(2026, 3): " The Q3 2026 statement also prints the quarter itself: 110,257 (Q3 2025: 102,854) at " + Q + "s59609647516; "
                        "total deliveries 551,075 in its media release (" + Q + "s54546785920).",
             (2025, 4): " Total deliveries 2025: 2,463,681 (2024: 2,450,854), same page."}


def bmw():
    rows = []
    for (y, q), (cum, src, doc) in sorted(BMW_CUM.items()):
        if q == 1:
            val, how = cum, f"Printed for the quarter: {cum:,} ({doc})."
        else:
            pc, psrc, pdoc = BMW_CUM[(y, q - 1)]
            val = cum - pc
            how = (f"Running total to the end of the quarter {cum:,} ({doc}) minus the running total one quarter earlier "
                   f"{pc:,} ({pdoc}, {Q}{psrc}) = {val:,}.")
        rel = BMW_RELEASE.get((y, q))
        rows.append({"period_end": qend(y, q), "reported_value": val, "release_date": rel or plus(qend(y, q), 13),
                     "release_estimated": rel is None, "source_url": Q + src,
                     "note": "BMW Group battery-electric deliveries, worldwide. " + how + BMW_EXTRA.get((y, q), "")
                             + ("" if rel else " Release date not in the documents: set to 13 days after quarter end, BMW's usual gap.")})
    pd.DataFrame(rows)[COLS].to_csv(HERE / "bmw_reported.csv", index=False)
    return pd.DataFrame(rows)


# ------------------------------------------------------------------ Renault Group: worldwide sales (cars and vans)
# Scope: from 2022 the group reports without Renault Russia and AVTOVAZ (Lada). Rows marked scope=current are on
# that basis and are the ones the test uses. Rows marked scope=old include Russia and are kept for the record only.
P = {  # printed figures on the current scope: (value, Quartr page, document)
    "q3_2021r": (492942, "s59367077570", "Q3 2022 revenue release, 2021 column restated without Russia"),
    "q3_2022_first": (481263, "s59367077570", "Q3 2022 revenue release (preliminary)"),
    "q1_2022r": (468971, "s64986827646", "Q1 2023 revenue release, 2022 column restated without Russia"),
    "q1_2023": (535012, "s64986827646", "Q1 2023 revenue release"),
    "q3_2022": (481381, "s43175556757", "Q3 2023 revenue release, prior-year column"),
    "q3_2023": (510751, "s43175556757", "Q3 2023 revenue release"),
    "9m_2022": (1482443, "s43175556757", "Q3 2023 revenue release, prior-year column"),
    "9m_2023": (1644313, "s43175556757", "Q3 2023 revenue release"),
    "fy_2022": (2051174, "s65913234782", "universal registration document 2023, prior-year column"),
    "fy_2023": (2235345, "s65913234782", "universal registration document 2023"),
    "q1_2024": (549099, "s70887522192", "Q1 2024 revenue release"),
    "q3_2024": (482438, "s52586013718", "Q3 2025 revenue release, prior-year column"),
    "9m_2024": (1637320, "s52586013718", "Q3 2025 revenue release, prior-year column"),
    "fy_2024": (2264815, "s68467789044", "universal registration document 2024"),
    "q1_2025": (564980, "s64713887826", "Q1 2025 revenue release"),
    "q3_2025": (529486, "s52586013718", "Q3 2025 revenue release"),
    "9m_2025": (1698964, "s52586013718", "Q3 2025 revenue release"),
    "fy_2025": (2336807, "s64396884450", "sales release of 20 January 2026"),
    "q1_2026": (546183, "s47724626169", "Q1 2026 revenue release"),
    "q3_2026": (497799, "s47896783915", "Q3 2026 revenue release"),
    "9m_2026": (1662222, "s47896783915", "Q3 2026 revenue release"),
}
REN_TU = {(2022, 1): "2022-04-22", (2022, 3): "2022-10-21", (2023, 1): "2023-04-20", (2023, 3): "2023-10-19", (2024, 1): "2024-04-23",
          (2024, 3): "2024-10-24", (2025, 1): "2025-04-24", (2025, 3): "2025-10-23", (2026, 1): "2026-04-23", (2026, 3): "2026-10-29",
          (2021, 3): "2021-10-22"}                      # Quartr event dates of the quarterly revenue releases
REN_SALES_RELEASE = {(2023, 4): "2024-01-17", (2025, 4): "2026-01-20"}   # full-year sales releases found in the documents
REN_OLD = [  # scope=old (including Russia / Lada): first-release figures, for the record
    (2019, 3, 852198, "s76144827582", "2019-10-25", "Q3 2019 revenue release"),
    (2020, 1, 672962, "s52070811700", "2020-04-23", "Q1 2020 revenue release"),
    (2020, 3, 806320, "s76911385405", "2020-10-23", "Q3 2020 revenue release (the Q3 2021 release restates it to 771,076)"),
    (2021, 1, 665038, "s51379879434", "2021-04-22", "Q1 2021 revenue release"),
    (2021, 3, 599027, "s52090131682", "2021-10-22", "Q3 2021 revenue release"),
    (2022, 1, 552000, "s75657077866", "2022-04-22", "Q1 2022 revenue release, rounded in the text, still including Russia"),
]


def renault():
    v = {k: x[0] for k, x in P.items()}
    u = {k: Q + x[1] for k, x in P.items()}
    d = {k: x[2] for k, x in P.items()}
    rows = []

    def add(y, q, val, key, how, extra=""):
        rel = REN_TU.get((y, q)) if q in (1, 3) else REN_SALES_RELEASE.get((y, q))
        est = rel is None
        if est:
            rel = plus(qend(y, q), 18)
            extra += (" Release date not in the documents: Renault publishes half-year and full-year sales in a separate release in"
                      " mid-January and mid-July (17 January 2024 and 20 January 2026 are documented); set to 18 days after quarter end.")
        rows.append({"period_end": qend(y, q), "reported_value": val, "release_date": rel, "release_estimated": est,
                     "source_url": u[key], "scope": "current", "note": "Renault Group worldwide sales, cars and vans, without Russia. " + how + extra})

    add(2021, 3, v["q3_2021r"], "q3_2021r", f"Printed: {v['q3_2021r']:,} ({d['q3_2021r']}). Used only as the year-ago base for Q3 2022; the"
        " figure first released on this date was 599,027 including Russia.")
    for y in (2022, 2023, 2024, 2025, 2026):
        k1 = "q1_2022r" if y == 2022 else f"q1_{y}"
        add(y, 1, v[k1], k1, f"Printed: {v[k1]:,} ({d[k1]})." + (" The figure first released on this date was 552,000 including Russia." if y == 2022 else "")
            + (" Europe: 391,490." if y == 2024 else " Europe: 402,413." if y == 2025 else ""))
        k9, k3 = f"9m_{y}", f"q3_{y}"
        q2 = v[k9] - v[k3] - v[k1]
        add(y, 2, q2, k9, f"Nine months {v[k9]:,} ({d[k9]}) minus third quarter {v[k3]:,} (same table) minus first quarter {v[k1]:,} "
            f"({d[k1]}, {u[k1]}) = {q2:,}.")
        add(y, 3, v[k3], k3, f"Printed: {v[k3]:,} ({d[k3]})." + (f" First released as {v['q3_2022_first']:,} (preliminary, {u['q3_2022_first']})." if y == 2022 else "")
            + (" The Q3 2026 release restates it to 529,298." if y == 2025 else ""))
        if f"fy_{y}" in v:
            kf = f"fy_{y}"
            q4 = v[kf] - v[k9]
            add(y, 4, q4, kf, f"Full year {v[kf]:,} ({d[kf]}) minus nine months {v[k9]:,} ({d[k9]}, {u[k9]}) = {q4:,}."
                + (" The 2024 document later revises 2023 to 2,235,558." if y == 2023 else "")
                + (" Europe (ACEA countries) 2024: 1,599,051; 2023: 1,544,651 (" + Q + "s48067966124)." if y == 2024 else ""))
    for y, q, val, src, rel, doc in REN_OLD:
        rows.append({"period_end": qend(y, q), "reported_value": val, "release_date": rel, "release_estimated": False, "source_url": Q + src,
                     "scope": "old", "note": f"Old scope, including Russia (Lada, Renault Russia): {val:,} ({doc}). Not used in the test."})
    r = pd.DataFrame(rows).sort_values(["scope", "period_end"])
    r[COLS + ["scope"]].to_csv(HERE / "renault_reported.csv", index=False)
    return r


# ------------------------------------------------------------------ Polestar: retail sales (definition used from January 2025)
POLE = [
    ("2023-12-31", 11640, "s44579245985", "Retail sales Q4 2023 on the new definition, printed as the comparison in the Q4 2024 retail sales release"
     " (also there: full year 2023 52,796; full year 2024 44,851)."),
    ("2024-03-31", 6975, "s46491083590", "Retail sales Q1 2024 on the new definition, printed as the comparison in the Q1 2025 results release."),
    ("2024-06-30", 13072, "s50076414533", "Nine months 2024 retail sales 32,595 (Q3 2025 results release) minus Q3 2024 12,548 (same release, "
     + Q + "s75817412320) minus Q1 2024 6,975 (" + Q + "s46491083590) = 13,072."),
    ("2024-09-30", 12548, "s75817412320", "Retail sales Q3 2024 on the new definition, printed as the comparison in the Q3 2025 results release."
     " The first release for this quarter said 11,900 deliveries on the old definition."),
]


def polestar():
    path = HERE / "polestar_reported.csv"
    old = pd.read_csv(path, dtype=str)
    old = old[~old.period_end.isin([p for p, *_ in POLE])]
    if "release_estimated" not in old:
        old.insert(3, "release_estimated", "False")
    new = pd.DataFrame([{"period_end": p, "reported_value": str(v), "release_date": plus(p, 9), "release_estimated": "True",
                         "source_url": Q + s, "note": n + " Read through the owner's Quartr connection. These are restated figures published"
                         " a year later; the release date is set to 9 days after quarter end, Polestar's usual gap, and the quarter is"
                         " used only as a year-ago base."} for p, v, s, n in POLE])
    pd.concat([new, old], ignore_index=True)[COLS].to_csv(path, index=False)


if __name__ == "__main__":
    b = bmw()
    r = renault()
    polestar()
    print(b[["period_end", "reported_value", "release_date", "release_estimated"]].to_string(index=False))
    print(r[["period_end", "reported_value", "release_date", "release_estimated", "scope"]].to_string(index=False))
    print(pd.read_csv(HERE / "polestar_reported.csv")[["period_end", "reported_value", "release_date", "release_estimated"]].to_string(index=False))
