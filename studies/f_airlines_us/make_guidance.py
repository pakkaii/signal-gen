"""Southwest's own capacity guidance for each quarter, typed from the results release that came
before that quarter's results (the last word the company gave before reporting). Writes guidance.csv.

Capacity = available seat miles (seats x miles flown), year on year, percent. "about X" is typed as
low = high = X. Information only: no named forecaster uses it.
Rows for quarters ending 2024-12-31 or later were typed AFTER the choices were frozen
(frozen_choices.json), from a scan that printed only sentences about expected capacity.
"""
import csv
import pathlib

HERE = pathlib.Path(__file__).resolve().parent
BASE = "https://www.sec.gov/Archives/edgar/data/92380/"
# quarter end, low, high, release it was given in (filing date, accession, document), wording
ROWS = [
    ("2019-03-31", 3.5, 4.0, "2019-01-24", "0000092380-19-000004", "er-12312018xerdoc.htm",
     "First quarter 2019 year-over-year capacity growth is expected to be in the 3.5 to 4 percent range"),
    ("2019-06-30", -3.0, -2.0, "2019-04-25", "0000092380-19-000046", "er-3312019xerdoc.htm",
     "expects its second quarter 2019 ASMs to decrease in the 2 to 3 percent range"),
    ("2019-09-30", -3.0, -2.0, "2019-07-25", "0000092380-19-000075", "er-6302019xerdoc.htm",
     "expects third quarter 2019 ASMs to decrease in the 2 to 3 percent range"),
    ("2019-12-31", -1.0, -0.5, "2019-10-24", "0000092380-19-000083", "er-9302019xerdoc.htm",
     "For fourth quarter 2019, the Company expects ASMs to decrease in the range of 0.5 to 1 percent"),
    ("2024-03-31", 10.0, 10.0, "2024-01-25", "0000092380-24-000003", "er-12312023xerdoc.htm",
     "now expects first quarter 2024 capacity to increase approximately 10 percent"),
    ("2024-06-30", 8.0, 9.0, "2024-04-25", "0000092380-24-000053", "er-3312024xerdoc.htm",
     "estimates second quarter 2024 capacity to increase in the range of 8 percent to 9 percent"),
    ("2024-09-30", 2.0, 2.0, "2024-07-25", "0000092380-24-000108", "er-6302024xerdoc.htm",
     "estimates third quarter 2024 capacity to increase approximately 2 percent"),
    ("2024-12-31", -4.0, -4.0, "2024-10-24", "0000092380-24-000145", "er-9302024xerdoc.htm",
     "estimates fourth quarter 2024 capacity to decrease approximately 4 percent"),
    # Rows below were typed after the freeze, from the outlook table of each release (row "ASMs, year-over-year").
    ("2025-03-31", -3.0, -2.0, "2025-01-30", "0000092380-25-000007", "er-12312024xerdoc.htm",
     "1Q 2025 estimation table: ASMs, year-over-year, Down 2% to 3%"),
    ("2025-06-30", 1.0, 2.0, "2025-04-23", "0000092380-25-000079", "er-3312025xerdoc.htm",
     "2Q 2025 estimation table: ASMs, year-over-year, Up 1% to 2%"),
    ("2025-09-30", 0.0, 0.0, "2025-07-23", "0000092380-25-000131", "er-6302025xerdoc.htm",
     "3Q 2025 estimation table: ASMs, year-over-year, ~Flat"),
    ("2025-12-31", 6.0, 6.0, "2025-10-22", "0000092380-25-000138", "er-9302025xerdoc.htm",
     "4Q 2025 estimation table: ASMs, year-over-year, Up ~6%"),
    ("2026-03-31", 1.0, 2.0, "2026-01-28", "0000092380-26-000002", "er-12312025xerdoc.htm",
     "outlook table, first of two ASM rows (taken as the quarter; the second, Up 2% to 3%, as the year): Up 1% to 2%"),
    ("2026-06-30", 0.0, 1.0, "2026-04-22", "0000092380-26-000044", "er-3312026xerdoc.htm",
     "outlook table: ASMs, year-over-year, Flat to up 1.0%"),
    ("2026-09-30", -1.0, 0.0, "2026-07-22", "0000092380-26-000074", "er-6302026xerdoc.htm",
     "outlook table: ASMs, year-over-year, -1% to flat"),
    # No capacity figure for the fourth quarter of 2026 was found in the release of 21 October 2026.
]

with open(HERE / "guidance.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["company", "period_end", "asm_growth_low", "asm_growth_high", "given_on", "source_url", "wording"])
    for pe, lo, hi, d, acc, doc, words in ROWS:
        w.writerow(["LUV", pe, lo, hi, d, BASE + acc.replace("-", "") + "/" + doc, words])
print(len(ROWS), "rows written to guidance.csv")
