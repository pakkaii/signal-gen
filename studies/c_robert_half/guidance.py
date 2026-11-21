"""Robert Half's own guidance and early-quarter trends, typed from its earnings-call prepared
remarks, and written to data/guidance.csv.

Why typed by hand: the guidance is NOT in the 8-K exhibits after early 2014. It is in the
"prepared remarks" PDFs on roberthalf.com, whose terms of use forbid robots and systematic
downloading, so they were not fetched. The figures below were read from the call transcripts
in the Quartr connector (paragraph search, one call at a time); each call's prepared remarks
on roberthalf.com (Investor Center > Quarterly Conference Calls) carry the same numbers.
Quartr has no transcripts before the Q1 2021 call, so guidance is available for Q2 2021 onward.

Columns (growth in %, year on year, "as adjusted" = same billing days, constant currency):
  call_date        date of the call (= the earnings release date)
  target_q         quarter the guidance is for
  rev_lo, rev_hi   total company revenue guidance, $ millions
  total_adj_mid    company's stated adjusted growth of total revenue at the midpoint
  ts_lo, ts_hi     guided adjusted growth for staffing (2021 calls) or Talent Solutions
                   (contract + permanent placement, from the Q1 2022 call)
  exit_month       contract staffing growth in the last month of the quarter just reported
  first_weeks      contract staffing growth in the first weeks of target_q
  weeks            how many weeks first_weeks covers
"""
import csv
import os

HERE = os.path.dirname(os.path.abspath(__file__))
Q = "https://web.quartr.com/m/events/"
#        call_date     target_q      rev_lo rev_hi total ts_lo ts_hi exit  first weeks event
ROWS = [
    ("2021-04-21", "2021-06-30", 1435, 1515, 31.0, 23, 26, -12.5, 9.0, 2, 5090),
    ("2021-07-22", "2021-09-30", 1610, 1690, 37.0, 33, 35, 34.0, 35.0, 2, 4551),
    ("2021-10-21", "2021-12-31", 1655, 1735, 30.0, 27, 30, 36.0, 35.0, 2, 8312),
    ("2022-01-27", "2022-03-31", 1755, 1835, 30.0, 32, 34, 31.0, 40.2, 2, 18208),
    ("2022-04-26", "2022-06-30", 1855, 1935, 22.0, 25, 27, 28.0, 29.0, 3, 19841),
    ("2022-07-21", "2022-09-30", 1870, 1950, 14.0, 16, 19, 18.0, 16.0, 1, 27904),
    ("2022-10-20", "2022-12-31", 1695, 1775, 1.7, -1, 4, 6.0, 5.0, 1, 39142),
    ("2023-01-26", "2023-03-31", 1685, 1765, -5.4, -12, -7, -6.0, -7.0, 2, 39143),
    ("2023-04-26", "2023-06-30", 1655, 1735, -9.0, -16, -11, -9.0, -11.0, 2, 51042),
    ("2023-07-25", "2023-09-30", 1480, 1580, -16.0, -22, -17, -15.0, -15.0, 2, 65023),
    ("2023-10-24", "2023-12-31", 1415, 1515, -15.0, -20, -15, -17.0, -17.0, 2, 84949),
    ("2024-01-30", "2024-03-31", 1440, 1540, -13.0, -19, -14, -17.0, -17.0, 3, 124230),
    ("2024-04-25", "2024-06-30", 1450, 1550, -9.0, -14, -10, -16.0, -16.0, 2, 163761),
    ("2024-07-24", "2024-09-30", 1390, 1490, -9.0, -16, -12, -13.0, -14.0, 2, 188748),
    ("2024-10-22", "2024-12-31", 1340, 1440, -7.0, -13, -9, -14.0, -12.0, 2, 215492),
    ("2025-01-29", "2025-03-31", 1350, 1450, -3.0, -10, -7, -11.0, -14.0, 3, 239712),
    ("2025-04-23", "2025-06-30", 1310, 1410, -7.0, -14, -10, -13.0, -12.0, 2, 310650),
    # Q2 2025 call: the transcript reads "Revenues for the July were down 10%" (first weeks garbled)
    ("2025-07-23", "2025-09-30", 1310, 1410, -8.0, -13, -9, -11.0, -10.0, 2, 338367),
    ("2025-10-22", "2025-12-31", 1245, 1345, -7.0, -11, -8, -10.0, -9.7, 2, 366284),
    ("2026-01-29", "2026-03-31", 1260, 1360, -5.0, -8, -4, -8.9, -6.6, 2, 401872),
    ("2026-04-23", "2026-06-30", 1275, 1375, -4.0, -4, 0, -5.0, -1.0, 2, 548670),
    ("2026-07-23", "2026-09-30", 1310, 1410, 0.0, 1, 5, -2.0, -1.0, 2, 653918),
    ("2026-10-22", "2026-12-31", 1285, 1385, 3.0, 1, 5, 1.0, 2.0, 2, 714255),
]

if __name__ == "__main__":
    os.makedirs(os.path.join(HERE, "data"), exist_ok=True)
    with open(os.path.join(HERE, "data", "guidance.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["call_date", "target_q", "rev_lo", "rev_hi", "total_adj_mid", "ts_lo", "ts_hi",
                    "exit_month", "first_weeks", "weeks", "source_url"])
        for r in ROWS:
            w.writerow(list(r[:10]) + [Q + str(r[10])])
    print("guidance rows", len(ROWS))
