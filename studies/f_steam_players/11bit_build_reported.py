"""Builds reported/11bit_reported.csv from the regulatory notices saved by 11bit_get_data.py.

Run:  .venv/Scripts/python -I -X utf8 studies/f_steam_players/11bit_build_reported.py

Each periodic notice (quarterly, half-year, annual) carries a "selected financial data" table with
revenue from the start of the year to the period end. Standalone quarters are worked out here:
Q2 = half-year minus Q1, Q3 = nine months minus half-year, Q4 = full year minus nine months.
11 bit publishes no separate Q2 or Q4 report, so those two quarters are always derived.
Nothing is estimated: every value is read from a saved notice, and the release date is the time the
exchange recorded for that notice.
"""
import csv
import html
import pathlib
import re

HERE = pathlib.Path(__file__).resolve().parent
DATA = HERE / "data" / "11bit"
URL = "https://www.gpw.pl/komunikat?geru_id="

# (year, cumulative period, notice id, which column: 0 = this year, 1 = last year's comparative)
# 2015 Q1-Q3 were filed on the NewConnect market (EBI system), not saved here, so 2015 is read from the
# comparative column of the 2016 notices. 2015-2017 are consolidated (group) figures; from 2018 the
# company has no subsidiaries and files one set of accounts.
NOTICES = [
    (2015, "Q1", "256589", 1), (2015, "H1", "264291", 1), (2015, "9M", "268514", 1), (2015, "FY", "251969", 0),
    (2016, "Q1", "256589", 0), (2016, "H1", "264291", 0), (2016, "9M", "268514", 0), (2016, "FY", "277557", 0),
    (2017, "Q1", "280962", 0), (2017, "H1", "290805", 0), (2017, "9M", "295453", 0), (2017, "FY", "303203", 0),
    (2018, "Q1", "306714", 0), (2018, "H1", "314391", 0), (2018, "9M", "318783", 0), (2018, "FY", "325793", 0),
    (2019, "Q1", "329361", 0), (2019, "H1", "337167", 0), (2019, "9M", "341355", 0), (2019, "FY", "348591", 0),
    (2020, "Q1", "351785", 0), (2020, "H1", "358884", 0), (2020, "9M", "363739", 0), (2020, "FY", "373099", 0),
    (2021, "Q1", "374276", 0), (2021, "H1", "381132", 0), (2021, "9M", "385924", 0), (2021, "FY", "392986", 0),
    (2022, "Q1", "397285", 0), (2022, "H1", "405120", 0), (2022, "9M", "407406", 0), (2022, "FY", "416358", 0),
    (2023, "Q1", "420700", 0), (2023, "H1", "426025", 0), (2023, "9M", "430979", 0), (2023, "FY", "438891", 0),
    (2024, "Q1", "441586", 0), (2024, "H1", "451421", 0), (2024, "9M", "455507", 0), (2024, "FY", "464177", 0),
    (2025, "Q1", "466151", 0), (2025, "H1", "472804", 0), (2025, "9M", "477112", 0), (2025, "FY", "486042", 0),
    (2026, "Q1", "489177", 0), (2026, "H1", "495924", 0),
]
# Earlier company disclosure of the same cumulative figure (preliminary results by current report).
PRELIM = {
    (2017, "H1"): ("2017-08-31 17:00", "289365", "preliminary H1 2017 revenue PLN 8.67m (parent company only) given in current report 33/2017"),
    (2022, "H1"): ("2022-09-23 17:01", "404679", "preliminary H1 2022 revenue PLN 45.77m given in current report 29/2022"),
}
CONSOLIDATED = {2015, 2016, 2017}
END = {"Q1": "-03-31", "H1": "-06-30", "9M": "-09-30", "FY": "-12-31"}

# By-game and by-segment revenue. The company gives this split in its quarterly reports, but the report
# files themselves could not be read by script (see 11bit_get_data.py). The rows below come from a free
# broker note on the Q3 2025 results, written for the exchange's analyst-coverage programme and quoting the
# company's report. They are a THIRD-PARTY reading, in PLN million to one decimal, and are marked as such.
BROKER = "https://biznes.pap.pl/download/attachment/52937645/DOC.20251121.52937645.20251121_0956_11B_EN_AW.pdf"
BROKER_NOTE = ("third-party: Bank Millennium brokerage note of 2025-11-21 quoting the company's 9M 2025 report; "
               "not checked against the company's own document (unverified); the note says Q3 2025 revenue came "
               "mainly from Game Pass payments for Frostpunk 2 and The Alters")
EXTRA = [
    ("2025-03-31", "revenue_frostpunk2_quarter", 4800, "2025-05-15 17:37"),
    ("2025-06-30", "revenue_frostpunk2_quarter", 8300, "2025-08-28 19:46"),
    ("2025-09-30", "revenue_frostpunk2_quarter", 18900, "2025-11-20 06:05"),
    ("2025-06-30", "revenue_the_alters_quarter", 20400, "2025-08-28 19:46"),
    ("2025-09-30", "revenue_the_alters_quarter", 16600, "2025-11-20 06:05"),
    ("2025-03-31", "revenue_back_catalogue_frostpunk1_twom_quarter", 6800, "2025-05-15 17:37"),
    ("2025-06-30", "revenue_back_catalogue_frostpunk1_twom_quarter", 5600, "2025-08-28 19:46"),
    ("2025-09-30", "revenue_back_catalogue_frostpunk1_twom_quarter", 4000, "2025-11-20 06:05"),
    ("2025-09-30", "revenue_own_games_segment_quarter", 39600, "2025-11-20 06:05"),
    ("2025-09-30", "revenue_publishing_segment_quarter", 4500, "2025-11-20 06:05"),
    ("2024-09-30", "revenue_publishing_segment_quarter", 11600, "2024-11-14 17:00"),
]


def text_of(s):
    s = re.sub(r"(?s)<script.*?</script>|<style.*?</style>", "", s)
    t = html.unescape(re.sub(r"<[^>]+>", "|", s))
    t = re.sub(r"[ \t\r\n\xa0]+", " ", t)
    return re.sub(r"(\| ?)+", "|", t)


def num(x):
    x = x.strip().replace(" ", "")
    if "," in x:
        x = x.split(",")[0]
    v = float(x)
    # some notices give zloty, most give thousands of zloty; revenue has never reached PLN 1bn
    return v / 1000.0 if v > 1_000_000 else v


def main():
    idx = {r["geru_id"]: r for r in csv.DictReader(open(DATA / "index_e.csv", encoding="utf8"))}
    cum = {}
    for year, per, gid, col in NOTICES:
        t = text_of((DATA / "notice" / (gid + ".html")).read_text(encoding="utf8", errors="replace"))
        seg = t[t.rfind("WYBRANE DANE FINANSOWE"):][:1500]
        m = re.search(r"Przychody[^|]*\|([^|]*)\|([^|]*)\|", seg)
        cum[(year, per)] = (num(m.group(1 + col)), idx[gid]["filed"][:16], gid, col)

    rows = []
    prev = {"H1": "Q1", "9M": "H1", "FY": "9M"}
    qname = {"Q1": "Q1", "H1": "Q2", "9M": "Q3", "FY": "Q4"}
    for year, per, gid, col in NOTICES:
        v, filed, gid, col = cum[(year, per)]
        scope = "consolidated group" if year in CONSOLIDATED else "company (no subsidiaries)"
        note = "revenue, %s; " % scope
        if per == "Q1":
            q, derived = v, "no"
        else:
            pv = cum[(year, prev[per])][0]
            q = v - pv
            derived = "yes: %s cumulative %.3f minus %s cumulative %.3f" % (per, v, prev[per], pv)
        if col == 1:
            release, rsrc = "", "unknown"
            note += ("read from the year-earlier column of the %d notice filed %s; the original 2015 report was "
                     "filed on NewConnect and its date was not retrieved (unverified); " % (year + 1, filed))
        else:
            release, rsrc = filed, "exact"
            note += "exchange filing time of the %s notice; " % per
        if (year, per) in PRELIM:
            pd, pg, ptxt = PRELIM[(year, per)]
            note += "EARLIER DISCLOSURE %s: %s (%s%s); " % (pd, ptxt, URL, pg)
        if year == 2017 and per in ("H1", "9M", "FY"):
            note += "group included Games Republic (online shop) until its sale on 11 Apr 2017; "
        rows.append(["%d%s" % (year, END[per]), "revenue_quarter", "%.3f" % q, "PLN thousand", release, rsrc,
                     derived, URL + gid, note.strip()])
        rows.append(["%d%s" % (year, END[per]), "revenue_cumulative_" + per, "%.3f" % v, "PLN thousand", release,
                     rsrc, "no", URL + gid, note.strip()])
    rows.sort(key=lambda r: (r[1] != "revenue_quarter", r[0]))
    for pe, name, val, rel in EXTRA:
        rows.append([pe, name, "%.3f" % val, "PLN thousand", rel, "exact (date of the company report the note quotes)",
                     "no (rounded to PLN 0.1m by the note)", BROKER, BROKER_NOTE])
    out = HERE / "reported" / "11bit_reported.csv"
    with open(out, "w", newline="", encoding="utf8") as fh:
        w = csv.writer(fh)
        w.writerow(["period_end", "figure_name", "reported_value", "unit", "release_date", "release_date_source",
                    "derived", "source_url", "note"])
        w.writerows(rows)
    for r in rows:
        if r[1] == "revenue_quarter":
            print(r[0], r[2].rjust(11), r[4], "|", r[6][:60])
    print(sum(r[1] == "revenue_quarter" for r in rows), "quarters ->", out)


if __name__ == "__main__":
    main()
