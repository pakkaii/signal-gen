"""Write reported.csv (Sigma Lithium's quarterly tonnes of lithium oxide concentrate sold, first
release) and interim_disclosures.csv (shipment, sale, preview and suspension announcements).

Every value below was read from the EDGAR documents saved by get_data.py (searched with
scan_filings.py; the sentence is in mentions.csv or in data/filing_text/). The check at the end
confirms that each number appears in the cited document's text.
"""
import csv
import glob
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
TXT = os.path.join(HERE, "data", "filing_text")
BASE = "https://www.sec.gov/Archives/edgar/data/1848309/{}/{}"

# period_end, tonnes sold, first release date, accession, document, note
REPORTED = [
    ("2023-09-30", 38000, "2023-11-15", "0001104659-23-118437", "tm2328909d3_ex99-1.htm",
     "First sales quarter (first shipment 27 Jul 2023). Concentrate only; 32.5 kt of by-products sold in 2023 are excluded."),
    ("2023-12-31", 64670, "2024-04-01", "0001104659-24-041611", "tm2410318d1_ex99-1.htm",
     "Unaudited 4Q23 figures in the FID release."),
    ("2024-03-31", 52857, "2024-05-16", "0001104659-24-062340", "tm2414712d1_ex99-1.htm",
     "Includes 8,700 t sold FOB at the port and shipped in April."),
    ("2024-06-30", 52572, "2024-08-16", "0001104659-24-090455", "tm2420213d3_ex99-1.htm",
     "Includes 17,270 t sold FOB at the port on 30 June and shipped in July."),
    ("2024-09-30", 57483, "2024-11-15", "0001104659-24-119452", "tm2423880d1_ex99-1.htm",
     "MD&A 15 Nov; results release 18 Nov."),
    ("2024-12-31", 73900, "2025-03-31", "0001171843-25-001824", "exh_991.htm",
     "The 31 Dec 2024 release already said about 240,000 t of FY24 sales (implying about 77 kt for 4Q)."),
    ("2025-03-31", 61584, "2025-05-08", "0001171843-25-002951", "exh_991.htm",
     "1Q25 preview; full results 15 May 2025. Cut-off on 30 Mar before a 29,000 t vessel."),
    ("2025-06-30", 40350, "2025-08-15", "0001171843-25-005445", "exh_991.htm",
     "Product withheld from the market."),
    ("2025-09-30", 48626, "2025-11-14", "0001292814-25-003982", "ex99-1.htm",
     "Mining paused for restructuring from early September 2025."),
    ("2025-12-31", 0, "2026-03-30", "0001292814-26-001908", "ex99-2.htm",
     "No high-grade sales (table shows 0.0 kt); mine paused Sep-Dec 2025."),
    ("2026-03-31", 23600, "2026-05-15", "0001292814-26-003065", "ex99-1.htm",
     "BASIS CHANGE: includes low-grade fines, shown as high-grade (5% Li2O) equivalent tonnes. The results release says 23,000 t."),
    ("2026-06-30", 24400, "2026-08-14", "0001292814-26-004250", "ex99-1.htm",
     "High-grade equivalent basis, as 1Q26."),
    ("2026-09-30", 15300, "2026-11-13", "0001292814-26-005298", "ex99-1.htm",
     "High-grade equivalent basis. Operations halted from the week of 17 Jul to 21 Aug and 30 Sep to 5 Oct 2026; 7,293 t produced."),
]

# date public (wire date if stated in the release, else EDGAR filing date), EDGAR filing date,
# accession, document, kind, concentrate tonnes announced as loaded/shipped/sold (blank if none),
# quarter it refers to, summary
INTERIM = [
    ("2023-07-26", "2023-07-26", "0001104659-23-084131", "tm2322132d1_ex99-1.htm", "shipment", 15000, "2023Q3",
     "Maiden shipment: 15,000 t concentrate plus 15,000 t by-products, FOB Vitoria."),
    ("2023-09-01", "2023-09-01", "0001104659-23-097716", "tm2324411d3_ex99-1.htm", "shipment", "", "2023Q3",
     "2Q23 results; second shipment of 15,000 t at Vitoria port awaiting departure (same cargo as 21 Sep)."),
    ("2023-09-21", "2023-09-21", "0001104659-23-102689", "tm2326655d1_ex99-1.htm", "shipment", 22500, "2023Q3",
     "Shipment of 22,500 t to Glencore."),
    ("2023-10-17", "2023-10-17", "0001104659-23-109442", "tm2328424d2_ex99-1.htm", "shipment", 20000, "2023Q4",
     "Third shipment of 20,000 t ready at port by 20 Oct (completed 9 Nov at 21,000 t)."),
    ("2023-11-27", "2023-11-27", "0001104659-23-121145", "tm2331549d1_ex99-1.htm", "shipment", 22000, "2023Q4",
     "Loading 22,000 t to Glencore at Vitoria in the week of 27 Nov."),
    ("2023-12-27", "2024-01-31", "0001104659-24-008623", "tm244719d2_ex99-1.htm", "shipment", 22000, "2023Q4",
     "Release dated 27 Dec 2023 (filed on EDGAR 31 Jan 2024): loading one last 22,000 t shipment of 2023."),
    ("2024-02-07", "2024-02-07", "0001104659-24-011174", "tm245394d1_ex99-1.htm", "shipment", 22000, "2024Q1",
     "Completing loading of 22,000 t."),
    ("2024-03-08", "2024-03-08", "0001104659-24-032278", "tm248335d1_ex99-1.htm", "shipment", 22000, "2024Q1",
     "Loading 22,000 t to Glencore (seventh shipment)."),
    ("2024-03-28", "2024-03-28", "0001104659-24-039861", "tm2410041d1_ex99-1.htm", "price", "", "2024Q2",
     "Final price for the 8th shipment of 22,000 t, for delivery within 2 weeks."),
    ("2024-04-15", "2024-04-15", "0001104659-24-047078", "tm2411852d1_ex99-1.htm", "shipment", 22000, "2024Q2",
     "Commenced loading 8th shipment, 22,000 t."),
    ("2024-05-22", "2024-05-22", "0001104659-24-064125", "tm2415279d1_ex99-1.htm", "shipment", 22000, "2024Q2",
     "Loading 9th shipment, 22,000 t, to LX International."),
    ("2024-07-01", "2024-07-01", "0001104659-24-076770", "tm2418653d1_ex99-1.htm", "shipment", 17200, "2024Q2",
     "On 30 June concluded a FOB sale at the Vitoria warehouse of 17,200 t (4,800 t balance shipped in July)."),
    ("2024-08-13", "2024-08-13", "0001104659-24-088695", "tm2421517d1_ex99-1.htm", "shipment", 22000, "2024Q3",
     "22,000 t loaded at the port."),
    ("2024-09-17", "2024-09-17", "0001104659-24-100456", "tm2424208d1_ex99-1.htm", "shipment", 22000, "2024Q3",
     "Shipping 22,000 t (12th vessel) to Mitsubishi."),
    ("2024-10-25", "2024-10-25", "0001104659-24-111503", "tm2426720d1_ex99-1.htm", "shipment", 22000, "2024Q4",
     "Shipping 22,000 t to IRH; 3Q production above 60,000 t."),
    ("2024-12-03", "2024-12-03", "0001104659-24-125076", "tm2430046d1_ex99-1.htm", "shipment", 27500, "2024Q4",
     "Loading a record 27,500 t to IRH."),
    ("2024-12-23", "2024-12-23", "0001104659-24-131107", "tm2431804d2_ex99-1.htm", "shipment", 22650, "2024Q4",
     "Shipment this week of 22,650 t to IRH."),
    ("2024-12-31", "2024-12-31", "0001104659-24-132630", "tm2432270d1_ex99-1.htm", "preview", "", "2024Q4",
     "About 75,000 t produced in 4Q24 and about 240,000 t of production and sales for FY24."),
    ("2025-02-24", "2025-02-24", "0001171843-25-001019", "exh_991.htm", "preview", "", "2024Q4",
     "FY24 preview: 4Q24 production 77,000 t (no sales tonnes)."),
    ("2025-04-04", "2025-04-07", "0001171843-25-002041", "exh_991.htm", "shipment", 47000, "2025Q1",
     "Release dated 4 Apr: 1Q25 production 68,300 t; on 4 Mar shipped and sold 47,000 t; loading 29,000 t in the week of 7 Apr."),
    ("2025-05-08", "2025-05-08", "0001171843-25-002951", "exh_991.htm", "preview", "", "2025Q1",
     "1Q25 preview gives sales of 61,584 t, a week before results."),
    ("2025-10-06", "2025-10-06", "0001171843-25-006286", "exh_991.htm", "operations", "", "2025Q4",
     "Upgrading mining operations (mining paused for restructuring Sep-Dec 2025)."),
    ("2026-01-13", "2026-01-13", "0001292814-26-000094", "ex99-1.htm", "fines", "", "2026Q1",
     "Sold 100,000 t of high-purity lithium fines stored at Vitoria."),
    ("2026-01-23", "2026-01-23", "0001292814-26-000162", "ex99-1.htm", "fines", "", "2026Q1",
     "Sold a further 100,000 t of fines stored at Vitoria."),
    ("2026-02-02", "2026-02-02", "0001292814-26-000215", "ex99-1.htm", "operations", "", "2026Q1",
     "Mining resumed at Mine 1."),
    ("2026-02-13", "2026-02-13", "0001292814-26-000373", "ex99-1.htm", "fines", "", "2026Q1",
     "Sold 150,000 t of fines at US$140/t on delivery at Vitoria, option for 350,000 t more."),
    ("2026-03-20", "2026-03-20", "0001292814-26-001560", "ex99-1.htm", "preview", "", "2026Q1",
     "Expects 1Q26 gross revenue equivalent to about 28,000 t of high-grade; sold 400,000 t of fines ex-works."),
    ("2026-05-18", "2026-05-18", "0001292814-26-003103", "ex99-1.htm", "suspension", "", "2026Q2",
     "Appealing a 17 May local court decision (Aracuai)."),
    ("2026-06-09", "2026-06-09", "0001292814-26-003377", "ex99-1.htm", "suspension", "", "2026Q2",
     "State appeals judge overturns the local decision."),
    ("2026-07-09", "2026-07-09", "0001292814-26-003719", "ex99-1.htm", "preview", "", "2026Q2",
     "2Q26 production 35,000 t (no sales tonnes)."),
    ("2026-07-22", "2026-07-22", "0001292814-26-003854", "ex99-1.htm", "suspension", "", "2026Q3",
     "Negotiating a TAC with Minas Gerais after a SUPRAM notification and partial suspension (mine and plant halted from the week of 17 Jul)."),
    ("2026-08-21", "2026-08-24", "0001292814-26-004316", "ex99-1.htm", "suspension", "", "2026Q3",
     "TAC signed; full resumption of operations."),
    ("2026-09-08", "2026-09-08", "0001292814-26-004491", "ex99-1.htm", "suspension", "", "2026Q3",
     "Says operations unaffected by a preliminary federal ruling (Teofilo Otoni) suspending its licences."),
    ("2026-10-01", "2026-10-01", "0001292814-26-004782", "ex99-1.htm", "suspension", "", "2026Q3",
     "All mining and industrial production suspended on 30 Sep pending the federal appeal; fines sales continue."),
    ("2026-10-06", "2026-10-06", "0001292814-26-004858", "ex99-1.htm", "suspension", "", "2026Q4",
     "Federal Court of Appeals upholds licences; operations resume."),
    ("2026-10-23", "2026-10-23", "0001292814-26-004998", "ex99-1.htm", "preview", "", "2026Q4",
     "7,090 t produced since the restart."),
    ("2026-11-02", "2026-11-02", "0001292814-26-005112", "ex99-1.htm", "preview", "", "2026Q3",
     "3Q26 preview: production 7,293 t; no sales tonnes (sales 15,300 t came on 13 Nov)."),
]


def text(acc, doc, date=None):
    pat = os.path.join(TXT, f"*_{acc}__{doc}.txt")
    files = glob.glob(pat)
    return open(files[0], encoding="utf-8").read() if files else None


def fmt_variants(n):
    n = int(n)
    out = {f"{n:,}", f"{n/1000:.1f}", f"{n/1000:.0f},{n % 1000:03d}"}
    if n % 1000 == 0:
        out.add(f"{n // 1000:,}")
    return out


def main():
    bad = 0
    with open(os.path.join(HERE, "reported.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["period_end", "reported_value", "release_date", "source_url", "note"])
        for pe, v, rd, acc, doc, note in REPORTED:
            t = text(acc, doc)
            if v and (t is None or not any(x in t for x in fmt_variants(v))):
                print("CHECK FAILED", pe, v, doc)
                bad += 1
            w.writerow([pe, v, rd, BASE.format(acc.replace("-", ""), doc), note])
    with open(os.path.join(HERE, "interim_disclosures.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["date_public", "edgar_filing_date", "kind", "concentrate_tonnes", "quarter",
                    "summary", "source_url"])
        for dp, fd, acc, doc, kind, t_, q, s in INTERIM:
            t = text(acc, doc)
            if t is None:
                print("MISSING DOC", fd, acc, doc)
                bad += 1
            elif t_ and not any(x in t for x in fmt_variants(t_)):
                print("CHECK FAILED", fd, t_, doc)
                bad += 1
            w.writerow([dp, fd, kind, t_, q, s, BASE.format(acc.replace("-", ""), doc)])
    print(len(REPORTED), "quarters;", len(INTERIM), "interim disclosures;", bad, "check failures")


if __name__ == "__main__":
    main()
