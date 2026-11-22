"""Writes samyang_overseas.csv and apr_reported.csv: the two companies' own reported figures, read by hand
from their reports and results decks through the owner's Quartr connection on 22 November 2026.

Run: .venv/Scripts/python -I studies/f_korea_exporters/write_reported_quartr.py

Nothing here is estimated. A value is either printed on the cited page or is the difference of two printed
figures (said in the note). Units: KRW million. Each row carries one Quartr page link.
Release date = the Quartr event date (the day the report or deck came out), or quarter end + 45 days when
that is earlier or the document is not in Quartr (release_estimated = True): the company gives its overseas
figure with its preliminary results about 44 days after quarter end, before the full report is filed.
The last four columns of the Samyang file keep the 12 rows of the first test exactly as they were
(company-site decks), so the chip makers' pooled panel does not change.
"""
import csv
import datetime as dt
import pathlib

HERE = pathlib.Path(__file__).resolve().parent
Q = "https://web.quartr.com/m/sources/"


def qe(y, q):
    return dt.date(y + (q == 4), (q * 3) % 12 + 1, 1) - dt.timedelta(days=1)


# ------------------------------------------------------------------ Samyang Foods (Quartr company 23892)
R1, R2, R3, R4 = Q + "s60622976226", Q + "s81992407033", Q + "s52700118375", Q + "s61171887323"
D24Q1, D25Q1, D26Q2 = Q + "s46361866274", Q + "s76076931720", Q + "s70435665728"
T26Q1, T26Q2, T26Q3 = Q + "s85755977602", Q + "s77782222197", Q + "s67525193646"
SAMYANG = [
    # (year, quarter, overseas, total, Quartr event date or None, source, note)
    (2022, 1, 132879, 202169, None, R2,
     "Half-year 2023 report, note 5.3 (sales by region), prior-year columns: first half 2022 overseas 316,206,176 thousand minus "
     "second quarter 2022 overseas 183,326,996 thousand; total 457,496,347 - 255,327,675. The Q1 2023 report's own prior-year "
     f"column prints 113,126,679 thousand for overseas ({R1}); the half-year report's figures are used because its two columns "
     "add up across quarters. No 2022 document is in Quartr"),
    (2022, 2, 183327, 255328, None, R2, "Half-year 2023 report, note 5.3, prior-year three-month column (183,326,996 and 255,327,675 thousand)"),
    (2022, 3, 134505, 211533, None, R3, "Q3 2023 report, note 5.3, prior-year three-month column (134,505,146 and 211,532,850 thousand)"),
    (2022, 4, 155033, 240008, None, R4,
     "FY2023 annual report, management discussion: overseas sales rose 203,596 to 809,340 million, so 2022 was 605,744; total rose "
     f"283,878 to 1,192,915, so 2022 was 909,037. Less nine months 2022 (450,711 and 669,029 million, Q3 2023 report {R3})"),
    (2023, 1, 157932, 245562, "2023-05-15", R1, "Q1 2023 report, note 5.3 (157,931,614 and 245,561,864 thousand)"),
    (2023, 2, 189899, 285361, "2023-08-11", R2, "Half-year 2023 report, note 5.3, three-month column (189,899,452 and 285,360,761 thousand)"),
    (2023, 3, 239756, 335247, "2023-11-14", R3, "Q3 2023 report, note 5.3, three-month column (239,755,708 and 335,246,631 thousand)"),
    (2023, 4, 221753, 326746, "2024-03-20", R4,
     "FY2023 annual report: overseas 809,340 and total 1,192,915 million, less nine months 2023 (587,587 and 866,169 million, "
     f"Q3 2023 report {R3}). The Q1 2024 deck prints 2,217 and 3,267 (KRW 100 million) for the quarter ({D24Q1})"),
    (2024, 1, 289000, 385700, "2024-05-16", D24Q1, "Q1 2024 deck, highlight page: overseas 2,890 and revenue 3,857 (KRW 100 million)"),
    (2024, 2, 332100, 424400, "2024-08-14", D25Q1, "Q1 2025 deck, quarterly revenue table: 3,321 and 4,244 (KRW 100 million)"),
    (2024, 3, 340900, 439000, "2024-11-14", D25Q1, "Q1 2025 deck, quarterly revenue table: 3,409 and 4,390 (KRW 100 million)"),
    (2024, 4, 373900, 478900, "2025-03-18", D25Q1, "Q1 2025 deck, quarterly revenue table: 3,739 and 4,789 (KRW 100 million)"),
    (2025, 1, 424000, 529000, "2025-05-15", D25Q1, "Q1 2025 deck, quarterly revenue table: 4,240 and 5,290 (KRW 100 million)"),
    (2025, 2, 440200, 553100, "2025-08-14", D26Q2, "Q2 2026 deck, quarterly revenue table: 4,402 and 5,531 (KRW 100 million)"),
    (2025, 3, 510500, 632000, "2025-11-14", D26Q2, "Q2 2026 deck, quarterly revenue table: 5,105 and 6,320 (KRW 100 million)"),
    (2025, 4, 509100, 637700, "2026-03-18", D26Q2, "Q2 2026 deck, quarterly revenue table: 5,091 and 6,377 (KRW 100 million)"),
    (2026, 1, 584995, 714406, "2026-05-13", T26Q1, "Q1 2026 report, sales table: export subtotal 584,995 and total sales 714,406 million (deck: 5,850 and 7,144)"),
    (2026, 2, 645845, 770309, "2026-08-14", T26Q2,
     f"Half-year 2026 report, sales table: export subtotal 1,230,840 and total 1,484,715 million, less Q1 ({T26Q1}); deck: 6,458 and 7,703"),
    (2026, 3, 660786, 791845, "2026-11-06", T26Q3,
     f"Q3 2026 report, sales table: nine-month export subtotal 1,891,626 and total 2,276,560 million, less the half year ({T26Q2})"),
]
OLD = {  # the first test's 12 rows, unchanged: period -> (KRW 100 million, deck posted, url, note)
    r["period_end"]: r for r in [
        dict(zip(("period_end", "v", "posted", "url", "note"), t)) for t in [
            ("2023-09-30", 2398, "2024-11-29", "https://www.samyangfoods.com/upload/ir/20241129/20241129145227748022.pdf", "year-ago column of the Q3 2024 deck; no deck for the quarter itself"),
            ("2024-03-31", 2890, "2025-05-26", "https://www.samyangfoods.com/upload/ir/20250526/20250526180739071194.pdf", "revenue table of the Q1 2025 deck (the Q1 2024 deck is an image)"),
            ("2024-06-30", 3321, "2024-11-29", "https://www.samyangfoods.com/upload/ir/20241129/20241129145227748022.pdf", "previous-quarter column of the Q3 2024 deck"),
            ("2024-09-30", 3409, "2024-11-29", "https://www.samyangfoods.com/upload/ir/20241129/20241129145227748022.pdf", "highlight page"),
            ("2024-12-31", 3739, "2025-05-26", "https://www.samyangfoods.com/upload/ir/20250526/20250526180739071194.pdf", "revenue table of the Q1 2025 deck; no Q4 2024 deck was posted"),
            ("2025-03-31", 4240, "2025-05-26", "https://www.samyangfoods.com/upload/ir/20250526/20250526180739071194.pdf", "revenue table"),
            ("2025-06-30", 4402, "2025-08-19", "https://www.samyangfoods.com/upload/ir/20250819/20250819165904470263.pdf", "highlight page"),
            ("2025-09-30", 5105, "2025-11-19", "https://www.samyangfoods.com/upload/ir/20251119/20251119143447305296.pdf", "highlight page"),
            ("2025-12-31", 5091, "2026-03-27", "https://www.samyangfoods.com/upload/ir/20260327/20260327160721746400.pdf", "revenue table of the full-year 2025 deck"),
            ("2026-03-31", 5850, "2026-05-15", "https://www.samyangfoods.com/upload/ir/20260515/20260515170956143461.pdf", "highlight page"),
            ("2026-06-30", 6458, "2026-08-14", "https://www.samyangfoods.com/upload/ir/20260814/20260814163740667560.pdf", "highlight page"),
            ("2026-09-30", 6608, "2026-11-06", "https://www.samyangfoods.com/upload/ir/20261106/20261106163220235008.pdf", "highlight page"),
        ]]}

# ------------------------------------------------------------------ APR Corp (Quartr company 24100)
A24Q1, A24Q2, A24Q3, A24Q4 = Q + "s64947872326", Q + "s66178591718", Q + "s84767457847", Q + "s75767499724"
A25Q1, A25Q2, A25Q3, A25Q4 = Q + "s49401858347", Q + "s84075707028", Q + "s46433436025", Q + "s55522756748"
A26Q1, A26Q2, A26Q3 = Q + "s79781965533", Q + "s50621675830", Q + "s57312083140"
APR = [
    # (year, quarter, overseas, total, event date or None, source, note, regions KRW million or None)
    (2023, 1, 38122, 122179, None, A24Q1, "Q1 2024 deck, sales by region, year-ago column: total 122,179 less Korea 84,057. Before the February 2024 listing; no release of its own",
     {"us": 8358, "japan": 8464, "china": 7199, "hongkong": 6456}),
    (2023, 2, 44468, 127673, None, A24Q2, "Q2 2024 deck, sales by region, year-ago column: total 127,673 less Korea 83,205. Before the listing",
     {"us": 11942, "japan": 8326, "china": 7078, "hongkong": 8960}),
    (2023, 3, 56139, 121939, None, A24Q3, "Q3 2024 deck, domestic/overseas chart, year-ago column (overseas 56,139, domestic 65,799; table total 121,939). Before the listing",
     {"us": 17727, "japan": 8509, "china": 13038, "hongkong": 8517}),
    (2023, 4, 66480, 152019, None, A24Q4, "Q4 2024 deck, domestic/overseas chart, year-ago column (overseas 66,480, domestic 85,540; table total 152,019). Before the listing",
     {"us": 29905, "japan": 7873, "china": 9535, "hongkong": 8542}),
    (2024, 1, 66136, 148928, "2024-05-02", A24Q1, f"Q1 2024 deck, sales by region: total 148,928 less Korea 82,792. The Q1 2025 deck prints 66,136 ({A25Q1})",
     {"us": 24770, "japan": 9825, "china": 7643, "hongkong": 10101}),
    (2024, 2, 77063, 155494, "2024-07-31", A24Q2, f"Q2 2024 deck, sales by region: total 155,494 less Korea 78,431 (the deck's text says overseas KRW 77bn). Restated to 77,216 in the Q2 2025 deck ({A25Q2}); the first figure is kept",
     {"us": 24931, "japan": 9421, "china": 9984, "hongkong": 13193}),
    (2024, 3, 100255, 174117, "2024-11-06", A24Q3, "Q3 2024 deck, domestic/overseas chart", {"us": 39593, "japan": 15199, "china": 5302, "hongkong": 16451}),
    (2024, 4, 156191, 244215, "2025-02-10", A24Q4, "Q4 2024 deck, domestic/overseas chart", {"us": 68998, "japan": 17712, "china": 4611, "hongkong": 20718}),
    (2025, 1, 189276, 266033, "2025-05-08", A25Q1, f"Q1 2025 deck, domestic/overseas chart. Restated to 188,670 in the Q1 2026 deck ({A26Q1}); the first figure is kept", None),
    (2025, 2, 254528, 327734, "2025-08-06", A25Q2, f"Q2 2025 deck, domestic/overseas chart. Restated to 253,685 in the Q2 2026 deck ({A26Q2}); the first figure is kept", None),
    (2025, 3, 309913, 385943, "2025-11-06", A25Q3, f"Q3 2025 deck, domestic/overseas chart. Restated to 307,697 in the Q3 2026 deck ({A26Q3}); the first figure is kept", None),
    (2025, 4, 474566, 547635, "2026-02-04", A25Q4, "Q4 2025 deck, domestic/overseas chart", None),
    (2026, 1, 528065, 593356, "2026-05-07", A26Q1, "Q1 2026 deck, domestic/overseas chart (overseas 528,065 plus domestic 65,291)", None),
    (2026, 2, 704219, 767533, "2026-08-05", A26Q2, "Q2 2026 deck, domestic/overseas chart", None),
    (2026, 3, 722871, 773115, "2026-10-30", A26Q3, "Q3 2026 deck, domestic/overseas chart (overseas 93.5% of revenue)", None),
]


def release(y, q, event):
    end = qe(y, q)
    assumed = end + dt.timedelta(days=45)
    if event is None:
        return assumed.isoformat(), True
    ev = dt.date.fromisoformat(event)
    return (ev.isoformat(), False) if ev <= assumed else (assumed.isoformat(), True)


def main():
    with open(HERE / "samyang_overseas.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["period_end", "reported_value", "release_date", "release_estimated", "source_url", "note", "total_sales",
                    "first_test_value_krw_100m", "first_test_deck_posted", "first_test_source_url", "first_test_note"])
        for y, q, ov, tot, ev, src, note in SAMYANG:
            pe = qe(y, q).isoformat()
            rd, est = release(y, q, ev)
            if est:
                note += ("; release date assumed = quarter end + 45 days" + (f" (Quartr holds the report dated {ev})" if ev else " (no document for the quarter in Quartr)"))
            o = OLD.get(pe)
            w.writerow([pe, ov, rd, est, src, "Overseas sales, KRW million. " + note, tot] + ([o["v"], o["posted"], o["url"], o["note"]] if o else ["", "", "", ""]))
    with open(HERE / "apr_reported.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["period_end", "reported_value", "release_date", "release_estimated", "source_url", "note", "total_sales",
                    "us", "japan", "china", "hongkong"])
        for y, q, ov, tot, ev, src, note, reg in APR:
            reg = reg or {}
            w.writerow([qe(y, q).isoformat(), ov, ev or "", False if ev else "", src, "Overseas revenue, KRW million. " + note, tot] +
                       [reg.get(k, "") for k in ("us", "japan", "china", "hongkong")])
    print("wrote samyang_overseas.csv", len(SAMYANG), "rows; apr_reported.csv", len(APR), "rows")
    # validation against the first test's rows and the idea rows
    for y, q, ov, tot, *_ in SAMYANG:
        o = OLD.get(qe(y, q).isoformat())
        if o:
            print(f"  Samyang {y}Q{q}: Quartr {ov / 100:8.1f}  first test {o['v']:5d}  difference {ov / 100 - o['v']:+.1f} (KRW 100 million)")
    print(f"  Samyang Q3 2026: {SAMYANG[-1][2] / 1000:.1f} of {SAMYANG[-1][3] / 1000:.1f} bn (idea row: about 660.8 of 791.8)")
    print(f"  APR Q3 2026: overseas {APR[-1][2] / APR[-1][3]:.1%} of revenue (idea row: 94%)")


if __name__ == "__main__":
    main()
