"""Reads the month-by-month table (passengers, seats flown) from an easyJet statement PDF by script and adds
periods missing from the hand-typed easyjet_reported.csv. Prints checks only (no figures): the three months must
add up to the quarter printed beside them, and the quarter must agree with the value already in the CSV.
Added in the second sitting for: July to September 2024 (full-year 2024 statement, 27 November 2024) and
January to March 2025 (second copy of the half-year 2025 statement, 22 May 2025).
    .venv/Scripts/python -I studies/f_airlines/easyjet_extract.py
"""
import csv
import pathlib
import re
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "f_korea_exporters"))
import pdftext  # noqa: E402

JOBS = [  # file, months, quarter, first release date
    ("2023_q4_FY23-Trading-Update-RNS-Final.pdf", ["2023-07", "2023-08", "2023-09"], "2023Q3", "2023-10-12"),   # self-test on a typed file
    ("2024_q4_FY24-RNS-Combined-FINAL.pdf", ["2024-07", "2024-08", "2024-09"], "2024Q3", "2024-11-27"),
    ("2025_q2_HY25-RNS-Front-Back-Half_FINAL-1.pdf", ["2025-01", "2025-02", "2025-03"], "2025Q1", "2025-05-22"),
]


def cells(text, start, stops):
    """Numbers in the table row that begins with `start`. Cells are separated by an empty cell marker
    ("|    |") in the PDF reader's output; a number broken into fragments inside one cell is joined."""
    out = []
    for m in re.finditer(re.escape(start), text):
        seg = text[m.end():m.end() + 400]
        for s in stops:
            j = seg.find(s)
            if j > 0:
                seg = seg[:j]
        parts = re.split(r"\|\s{3,}\||\n\s*\n", seg)
        nums = []
        for p in parts:
            c = re.sub(r"[\s|]+", "", p)
            if re.fullmatch(r"\d{1,3}(,\d{3})+|\d{4,6}", c):
                nums.append(int(c.replace(",", "")))
        out.append(nums)
    return out


def main():
    rows = list(csv.DictReader(open(HERE / "easyjet_reported.csv", encoding="utf-8")))
    have = {r["period"]: r for r in rows}
    fields = list(rows[0].keys())
    added = 0
    for f, months, q, rel in JOBS:
        text = "".join(pdftext.extract(str(HERE / "data/easyjet" / f)))
        pa = [c for c in cells(text, "Passengers", ["Seats flown", "Load factor"]) if len(c) >= 4]
        se = [c for c in cells(text, "Seats flown", ["Load factor", "Passengers"]) if len(c) >= 4]
        print(f, "| passenger rows found:", len(pa), "| seat rows found:", len(se))
        if not pa or not se:
            print("   no month table read")
            continue
        # several rows can start with "Passengers": take the first pair whose three months add up to the quarter
        pairs = [(a, b) for a in pa for b in se if abs(sum(a[:3]) - a[3]) <= 2 and abs(sum(b[:3]) - b[3]) <= 2]
        p, s = pairs[0] if pairs else (pa[0], se[0])
        ok_sum = bool(pairs)
        qrow = have.get(q)
        ok_q = qrow is not None and abs(int(qrow["passengers_thousand"]) - p[3]) <= 2 and abs(int(qrow["seats_thousand"]) - s[3]) <= 2
        print("   months add up to the quarter:", ok_sum, "| quarter agrees with the CSV:", ok_q)
        for i, m in enumerate(months):
            if m in have:
                same = int(have[m]["passengers_thousand"]) == p[i] and int(have[m]["seats_thousand"]) == s[i]
                print("   ", m, "already typed; script reading agrees:", same)
            elif ok_sum and ok_q:
                r = dict.fromkeys(fields, "")
                r.update({"period": m, "freq": "M", "seats_thousand": s[i], "passengers_thousand": p[i],
                          "first_document": f, "first_release_date": rel, "read_from": f,
                          "note": "read by script (easyjet_extract.py), second sitting"})
                rows.append(r)
                have[m] = r
                added += 1
        if ok_sum and ok_q and qrow is not None and not qrow["first_release_date"]:
            qrow["first_release_date"] = rel
            qrow["note"] = (qrow["note"] + "; first release date set from " + f).strip("; ")
            print("   first release date of", q, "set to", rel)
    if added or True:
        with open(HERE / "easyjet_reported.csv", "w", newline="", encoding="utf-8") as fh:
            w = csv.DictWriter(fh, fieldnames=fields)
            w.writeheader()
            w.writerows(rows)
    print("rows added:", added)


if __name__ == "__main__":
    main()
