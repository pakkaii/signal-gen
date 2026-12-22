"""Writes the four extraction CSVs for the Genmab test from figures read by hand (sources in each row) and the ECB file on disk; then runs sum checks."""
import csv, io, pathlib, zipfile
H = pathlib.Path(__file__).resolve().parent; X = H / "extraction"; X.mkdir(exist_ok=True)
S = "https://web.quartr.com/m/sources/"
q = lambda s: S + s if s[0] == "s" and s[1:].isdigit() else s
SRCH = "Running total seen only in a web search summary of a republished copy of Genmab's own release, not opened."
WEB = {
 "16a": "https://1stoncology.com/blog/?p=22211",
 "16b": "https://www.biospace.com/genmab-a-s-announces-financial-results-for-the-first-half-of-2016-and-improves-2016-financial-guidance",
 "16c": "https://www.biospace.com/genmab-a-s-announces-financial-results-for-the-first-nine-months-of-2016-and-improves-2016-financial-guidance",
 "17a": "https://www.benzinga.com/node/9438259", "17b": "https://www.benzinga.com/node/9902305", "17c": "https://benzinga.com/z/10747226",
 "18a": "https://econotimes.com/Interim-Report-First-Quarter-2018-1299187",
 "18b": "https://www.santelog.com/actualites-sante-nasdaq/genmab-announces-financial-results-first-half-2018",
 "18c": "https://www.santelog.com/actualites-sante-nasdaq/genmab-announces-financial-results-first-nine-months-2018",
 "19a": "https://www.santelog.com/actualites-sante-nasdaq/genmab-announces-financial-results-first-quarter-2019",
 "19c": "https://www.biospace.com/genmab-announces-financial-results-for-the-first-nine-months-of-2019"}

# year: (dates Q1..Q4, first-printed running totals Q1,H1,9M,FY, sources, extra notes)
G = {
 2016: ("2016-05-10 2016-08-09 2016-11-02 2017-02-22", (83, 168, 298, 458), (WEB["16a"], WEB["16b"], WEB["16c"], "s51481562984"), (SRCH, SRCH, SRCH, "Year total read in the 2016 annual report; nine-month total only from a web search summary.")),
 2017: ("2017-05-10 2017-08-09 2017-11-08 2018-02-21", (211, 454, 707, 1013), (WEB["17a"], WEB["17b"], WEB["17c"], "s68576679270"), (SRCH, SRCH, SRCH, "Year total read in the 2017 annual report; nine-month total only from a web search summary.")),
 2018: ("2018-05-08 2018-08-08 2018-11-14 2019-02-20", (310, 695, 1111, 1708), (WEB["18a"], WEB["18b"], WEB["18c"], "s83812693914"), (SRCH + " Agrees with DKK 309.8m given as a comparative in the July 2019 F-1/A (" + S + "s46984276023).", SRCH, SRCH, "Year total read in the 2018 annual report; nine-month total only from a web search summary.")),
 2019: ("2019-05-08 2019-08-14 2019-11-06 2020-02-19", (502, 1169, 2033, 3132), (WEB["19a"], "s84032417688", WEB["19c"], "s47057053086"), (SRCH + " Agrees with DKK 502.2m in the July 2019 F-1/A (" + S + "s46984276023), read directly.", "Link is the first-half 2020 report, where 1,169 is a comparative (read directly); a web search summary of the original 14 Aug 2019 release gives the same 1,169, so it is taken as first printed.", SRCH + " Same 2,033 read as a comparative in the nine-month 2020 report (" + S + "s79868072902).", "Year total read in the 2019 annual report; nine-month total first seen in a web search summary, confirmed as a 2020 comparative.")),
 2020: ("2020-05-06 2020-08-12 2020-11-04 2021-02-23", (775, 1652, 2898, 4419), ("s44198991803", "s84032417688", "s79868072902", "s52257509420"), ("", "First quarter with Halozyme share taken off (see notes).", "", "")),
 2021: ("2021-05-05 2021-08-11 2021-11-10 2022-02-16", (984, 2360, 4167, 6135), ("s64595283439", "s63667837622", "s67966820914", "s70217678414"), ("", "", "Later printed alone as a comparative: 1,807.", "Year first printed 6,135; revised to 6,070 in the 2023 annual report. First print used.")),
 2022: ("2022-05-11 2022-08-10 2022-11-09 2023-02-22", (1501, 4024, 7073, 10056), ("s59026199408", "s75953410171", "s59218962299", "s71514207185"), ("", "Later printed alone as a comparative: 2,523.", "Printed alone in the report: 3,049; same as the difference.", "Year first printed 10,056; revised to 9,966 in the 2023 annual report. First print used.")),
 2023: ("2023-05-10 2023-08-03 2023-11-07 2024-02-14", (1952, 4904, 8081, 11265), ("s68668106876", "s73262875036", "s43919568919", "s58340977050"), ("Later restated to 1,932.", "Printed alone. Later restated to 2,923.", "Printed alone. Later restated to 3,145.", "MIXED BASIS: year total (11,265) is after the January 2024 patent correction, nine months (8,081) before it. With the later restated nine months (8,000) the quarter would be 3,265.")),
 2024: ("2024-05-02 2024-08-08 2024-11-06 2025-02-12", (2382, 6113, 9899, 13922), ("s85352119149", "s49421771123", "s74187209094", "s60424866072"), ("Later shown as US$ 347m.", "Printed alone. Later shown as US$ 538m.", "Printed alone: 3,787; difference of running totals is 3,786 (rounding).", "Nine months as printed 9,899.")),
 2025: ("2025-05-08 2025-08-07 2025-11-06 2026-02-17", (450, 1088, 1744, 2443), ("s83423417570", "s68145337544", "s44231813870", "s78246032474"), ("First quarter reported in US$.", "Printed alone.", "Printed alone.", "")),
 2026: ("2026-05-07 2026-08-06 2026-11-05", (562, 1306, 2057), ("s46416498063", "s79927468833", "s61591196010"), ("", "Printed alone.", "Printed alone.")),
}
ALONE = {"2022Q3": 3049, "2023Q2": 2952, "2023Q3": 3177, "2024Q2": 3731, "2024Q3": 3787, "2025Q2": 638, "2025Q3": 656, "2026Q2": 744, "2026Q3": 751}
rows = []
for y, (d, c, s, n) in G.items():
    for i, (dd, cc, ss, nn) in enumerate(zip(d.split(), c, s, n)):
        k = f"{y}Q{i+1}"; diff = cc - (c[i-1] if i else 0); v = ALONE.get(k, diff)
        assert abs(v - diff) <= 1, k
        der = i > 0 and k not in ALONE
        nt = (f"{cc:,} less {c[i-1]:,} (first-printed running totals). " if der else "") + nn
        rows.append([k, dd, "USD" if y >= 2025 else "DKK", v, "yes" if der else "no", "yes", q(ss), nt.strip()])
def out(name, head, rs):
    with open(X / name, "w", newline="", encoding="utf-8") as f: w = csv.writer(f); w.writerow(head); w.writerows(rs)
out("genmab_reported.csv", ["quarter", "results_date", "currency", "darzalex_royalty_m", "derived_from_cumulative", "first_printed", "source_url", "note"], rows)

J = """2016Q1|2016-04-19|101|s43689420566|c
2016Q2|2016-07-19|108|s75385223972|c
2016Q3|2016-10-18|163|s79919998786|c
2016Q4|2017-01-24|200|s78545586094|
2017Q1|2017-04-18|255|s43689420566|
2017Q2|2017-07-18|299|s75385223972|
2017Q3|2017-10-17|317|s79919998786|
2017Q4|2018-01-23|371|s77209433370|
2018Q1|2018-04-17|432|s62092021377|
2018Q2|2018-07-17|511|s81291204251|
2018Q3|2018-10-16|498|s84931941011|
2018Q4|2019-01-22|584|s66645271498|
2019Q1|2019-04-16|629|s64553036969|
2019Q2|2019-07-16|774|s83619527746|
2019Q3|2019-10-15|765|s80967261827|
2019Q4|2020-01-22|830|s67938103738|
2020Q1|2020-04-14|937|s43778732288|
2020Q2|2020-07-16|901|s82580419051|Date is the filing date of the release; the event date shown by Quartr (27 Jun 2020) is wrong.
2020Q3|2020-10-13|1099|s72008320365|
2020Q4|2021-01-26|1253|s60712310778|
2021Q1|2021-04-20|1365|s58984172535|
2021Q2|2021-07-21|1433|s83574769711|
2021Q3|2021-10-19|1580|s82735812342|
2021Q4|2022-01-25|1645|s81414659585|
2022Q1|2022-04-19|1856|s77873450482|
2022Q2|2022-07-19|1986|s81183573344|
2022Q3|2022-10-18|2052|s67318930499|
2022Q4|2023-01-24|2083|s55769240283|
2023Q1|2023-04-18|2264|s49375274948|
2023Q2|2023-07-20|2431|s48067262462|
2023Q3|2023-10-17|2499|s45404937936|
2023Q4|2024-01-23|2550|s65320216942|
2024Q1|2024-04-16|2692|s49044540869|
2024Q2|2024-07-17|2878|s58937050641|Quartr event date; the filing itself shows 16 Jul 2024.
2024Q3|2024-10-15|3016|s46385454894|
2024Q4|2025-01-22|3084|s64744957989|x
2025Q1|2025-04-15|3237|s51225323753|
2025Q2|2025-07-16|3539|s63227198482|
2025Q3|2025-10-14|3672|s68417074978|t
2025Q4|2026-01-21|3903|s64744957989|
2026Q1|2026-04-14|3964|s69028913781|
2026Q2|2026-07-15|4207|s80561533033|
2026Q3|2026-10-13|4239|s74061754425|"""
N = {"c": "Comparative in the release one year later. The 2016 Q2 and Q3 release tables have no DARZALEX line (it sat in Other Oncology); none was found for Q1.",
     "x": "Quartr's copy of the release lacks the product table. Value is the comparative in the Q4 2025 release; it equals the printed 2024 year (11,670, annual report) less the first-printed nine months (8,586).",
     "t": "Quartr's copy of the release lacks the product table. Value is from J&J's own quarterly filing (10-Q) for the same quarter, not the release itself."}
FP = {"c": "no", "x": "no", "t": "no"}
jr = []
for l in J.splitlines():
    k, d, v, s, n = l.split("|"); nn = N.get(n, n)
    if k == "2016Q1": nn += " Genmab's own May 2016 report gave US$ 101.9m for the same quarter (web search summary)."
    jr.append([k, d, v, FP.get(n, "yes"), q(s), nn])
out("jnj_darzalex.csv", ["quarter", "jnj_results_date", "darzalex_ww_usd_m", "first_printed", "source_url", "note"], jr)

SS = "Seen only in a web search summary. "
FR = "https://financialreports.eu/filings/genmab/"
P = [  # given_on, year, low, high, mid, cur, src, note
 ("2016-02-17", 2016, 200, 250, None, "DKK", "s47636075568", "On DARZALEX sales of US$ 250-300m. 2015 annual report."),
 ("2016-04-20", 2016, 300, 350, None, "DKK", FR + "earnings-release/2016/1539523/", SS + "On sales of US$ 400-450m."),
 ("2016-05-10", 2016, 300, 350, None, "DKK", WEB["16a"], SS + "Guidance of 20 Apr 2016 kept; the range itself was not restated in the summary."),
 ("2016-08-09", 2016, "", "", "", "DKK", WEB["16b"], SS + "Total guidance raised; DARZALEX royalty range not found, left blank."),
 ("2016-11-02", 2016, "", "", "", "DKK", WEB["16c"], SS + "Nine-month report. Total guidance raised; DARZALEX royalty range not found, left blank. The 21 Nov 2016 release says royalties 'remain' at 400-450."),
 ("2016-11-21", 2016, 400, 450, None, "DKK", "https://www.biospace.com/genmab-a-s-announces-u-s-fda-approval-of-darzalex-daratumumab-for-relapsed-multiple-myeloma-and-updates-financial-guidance", SS + "Royalties to 'remain' in this range, on sales of US$ 500-550m."),
 ("2016-12-20", 2016, 400, 450, None, "DKK", "https://www.biospace.com/genmab-a-s-announces-submission-of-regulatory-application-for-daratumumab-in-relapsed-refractory-multiple-myeloma-in-japan-and-updates-financial-guida", SS + "Royalties to 'remain' in this range, on sales of US$ 500-550m. Latest before J&J's January 2017 results."),
 ("2017-02-06", 2016, "", "", "", "DKK", "https://www.biospace.com/genmab-a-s-announces-updated-2016-financial-guidance", SS + "After J&J's January results. Total revenue range raised to DKK 1,790-1,840m, partly for DARZALEX royalties; no royalty range found."),
 ("2017-02-22", 2017, 930, 1100, None, "DKK", "s63308873499", "On sales of US$ 1,100-1,300m. 2016 annual report."),
 ("2017-08-09", 2017, 930, 1100, None, "DKK", WEB["17b"], SS + "On sales of US$ 1,100-1,300m."),
 ("2017-11-08", 2017, 930, 1100, None, "DKK", WEB["17c"], SS + "Nine-month report keeps the guidance of 22 Feb 2017; the royalty range itself was not restated in the summary."),
 ("2017-11-14", 2017, 930, 1100, None, "DKK", "https://www.biospace.com/genmab-achieves-25m-milestone-for-first-commercial-sale-of-darzalex-daratumumab-in-japan-and-updates-financial-guidance", SS + "Royalties to 'remain' in this range, on sales of US$ 1,100-1,300m."),
 ("2017-11-29", 2017, 930, 1100, None, "DKK", "https://www.benzinga.com/node/10848684", SS + "Royalties to 'remain' in this range. The 2017 annual report names 29 Nov 2017 as the latest guidance."),
 ("2018-02-21", 2018, "", "", 1750, "DKK", "s66514834379", "Printed as 'approximately DKK 1,750 million', no range; on sales of US$ 2.0-2.3bn. 2017 annual report."),
 ("2018-05-08", 2018, "", "", 1750, "DKK", "https://statementdog.com/analysis/GMAB/earnings_calls/94521", SS + "Call transcript: around DKK 1.75bn."),
 ("2018-08-08", 2018, "", "", 1750, "DKK", WEB["18b"], SS + "Guidance of 21 Feb 2018 kept."),
 ("2018-11-14", 2018, "", "", 1750, "DKK", WEB["18c"], SS + "Nine-month report keeps the guidance of 21 Feb 2018; the royalty figure itself was not restated in the summary. The 2018 annual report (" + S + "s83812693914, read) also names 21 Feb 2018 as the latest guidance."),
 ("2019-02-20", 2019, "", "", 2685, "DKK", "s48734344670", "Single figure, no range; on sales of US$ 3.0bn. 2018 annual report."),
 ("2019-05-08", 2019, "", "", 2685, "DKK", WEB["19a"], SS + "Guidance of 20 Feb 2019 kept; the royalty figure itself was not restated in the summary."),
 ("2019-08-14", 2019, "", "", 2885, "DKK", "https://www.globenewswire.com/news-release/2019/08/14/1901928/0/en/Genmab-Announces-Financial-Results-for-the-First-Half-of-2019-and-Updates-2019-Financial-Guidance.html", SS + "Page not opened (barred site). Single figure; on sales of US$ 3.0bn."),
 ("2019-11-06", 2019, "", "", 3000, "DKK", "https://www.globenewswire.com/news-release/2019/11/06/1942406/0/en/Genmab-Announces-Financial-Results-for-the-First-Nine-Months-of-2019.html", SS + "Page not opened (barred site). Nine-month report. Single figure, up 115 for the exchange rate; on sales of US$ 3.0bn. The 2019 annual report names 6 Nov 2019 as the latest guidance."),
 ("2020-02-19", 2020, 4075, 4475, None, "DKK", "s62667308283", "On sales of US$ 3.9-4.2bn. 2019 annual report."),
 ("2020-05-06", 2020, 4075, 4475, None, "DKK", "s43555896827", "Kept."),
 ("2020-06-10", 2020, 4075, 4475, None, "DKK", "s76723134442", "AbbVie release; royalty part unchanged."),
 ("2020-08-12", 2020, 4075, 4475, None, "DKK", "s77034367034", "Kept."),
 ("2020-11-04", 2020, 4075, 4475, None, "DKK", "s65630815429", "Nine-month report. On sales of US$ 3.9-4.2bn. Totals were last changed on 20 Aug 2020, for a Novartis payment."),
 ("2021-02-23", 2021, 4900, 5300, None, "DKK", "s75720962930", "On sales of US$ 5.2-5.6bn; rate 6.0. 2020 annual report."),
 ("2021-05-05", 2021, 4900, 5300, None, "DKK", "s82672166486", "Kept."),
 ("2021-08-11", 2021, 5300, 5700, None, "DKK", "s69803346673", "On sales of US$ 5.6-5.9bn (slide " + S + "s78377146267)."),
 ("2021-11-10", 2021, 5800, 6200, None, "DKK", "s76189763954", "Nine-month report. On sales of US$ 5.9-6.2bn."),
 ("2022-02-16", 2022, 7700, 8500, None, "DKK", "s64645334782", "On sales of US$ 7.3-8.0bn. 2021 annual report."),
 ("2022-05-11", 2022, 8000, 8500, None, "DKK", "s51690447711", "On sales of US$ 7.5-8.0bn; rate 6.4."),
 ("2022-08-10", 2022, 8800, 9300, None, "DKK", "s45894379316", "On sales of US$ 7.8-8.2bn; rate 6.8. Totals were pre-released on 8 Aug 2022."),
 ("2022-11-09", 2022, 10000, 10300, None, "DKK", "s66968099511", "Nine-month report. On sales of US$ 8.0-8.2bn; rate 7.2."),
 ("2023-02-22", 2023, 10400, 11100, None, "DKK", "s66540195035", "On sales of US$ 9.4-10.0bn; rate 6.8. 2022 annual report."),
 ("2023-05-10", 2023, 10400, 11100, None, "DKK", "s59717874022", "Kept (results slides)."),
 ("2023-07-28", 2023, "", "", "", "DKK", "s47110141054", "Update given as net sales (US$ 9.8-10.0bn) and total revenue; no DARZALEX royalty range in the text seen. Dated in the first-half 2023 report."),
 ("2023-08-03", 2023, 11100, 11400, None, "DKK", "s60825534973", "Results slides ('~'); the report itself gives only net sales of US$ 9.8-10.0bn."),
 ("2023-11-07", 2023, 11300, 11500, None, "DKK", "s54065032536", "Nine-month report. On sales of US$ 9.8-10.0bn; rate 6.8. Set before the January 2024 patent correction."),
 ("2024-01-10", 2023, 11300, 11500, None, "DKK", "s51104128396", "Same range repeated in a conference deck."),
 ("2024-02-14", 2024, 12600, 13300, None, "DKK", "s81312436964", "On sales of US$ 10.9-11.5bn; rate 6.8. 2023 annual report."),
 ("2024-05-02", 2024, 12600, 13300, None, "DKK", "s69721265331", "Kept."),
 ("2024-08-08", 2024, 13300, 13800, None, "DKK", "s46645008888", "On sales of US$ 11.4-11.8bn."),
 ("2024-11-06", 2024, 13700, 14000, None, "DKK", "s55395471527", "Nine-month report. On sales of US$ 11.6-11.8bn."),
 ("2025-02-12", 2025, "", "", 2200, "USD", "s46348512705", "Printed as 'approximately USD 2.2 billion at the midpoint', no range; on sales of US$ 12.6-13.4bn; rate 7.2. 2024 annual report."),
 ("2025-05-08", 2025, "", "", 2200, "USD", "s53501134746", "Kept."),
 ("2025-08-07", 2025, 2300, 2400, None, "USD", "s56264725195", "On sales of US$ 13.7-14.1bn. Printed to one decimal of a billion."),
 ("2025-11-06", 2025, 2300, 2400, None, "USD", "s69712620970", "Nine-month report. Kept. Printed to one decimal of a billion."),
 ("2026-02-17", 2026, "", "", 2700, "USD", "s84655410018", "Printed as 'approximately $2.7 billion at the midpoint', no range; on sales of US$ 15.6-16.4bn. 2025 annual report."),
 ("2026-05-07", 2026, "", "", 2700, "USD", "s72926410491", "Kept."),
 ("2026-08-06", 2026, "", "", 2830, "USD", "s73785783748", "Printed as 'approximately $2.83 billion at the midpoint', no range; on sales of US$ 16.50-16.90bn."),
 ("2026-11-05", 2026, "", "", 2830, "USD", "s71955556997", "Nine-month report. Kept."),
]
gr = [[a, y, lo, hi, (lo + hi) / 2 if m is None else m, c, q(s), n] for a, y, lo, hi, m, c, s, n in P]
out("genmab_guidance.csv", ["given_on", "year", "low_m", "high_m", "midpoint_m", "currency", "source_url", "note"], gr)

z = zipfile.ZipFile(H.parent / "c_airbus/data/eurofxref-hist.zip"); acc = {}
for r in csv.DictReader(io.StringIO(z.read(z.namelist()[0]).decode("utf-8-sig"))):
    d = r["Date"].strip()
    if "2015-01-01" <= d <= "2026-09-30": acc.setdefault(f"{d[:4]}Q{(int(d[5:7])+2)//3}", []).append(float(r["DKK"]) / float(r["USD"]))
fx = [[k, f"{sum(v)/len(v):.6f}", len(v)] for k, v in sorted(acc.items())]
out("usd_dkk.csv", ["quarter", "avg_usd_dkk", "n_days"], fx)

print(len(rows), "Genmab,", len(jr), "J&J,", len(gr), "guidance,", len(fx), "FX rows")
for y, (_, c, _, _) in G.items():
    s = sum(r[3] for r in rows if r[0].startswith(str(y))); print("Genmab", y, s, "printed", c[-1], "diff", s - c[-1])
JY = {2016: 572, 2017: 1242, 2018: 2025, 2019: 2998, 2020: 4190, 2021: 6023, 2022: 7977, 2023: 9744, 2024: 11670, 2025: 14351, 2026: 12410}
for y, t in JY.items(): s = sum(int(r[2]) for r in jr if r[0].startswith(str(y))); print("J&J", y, s, "printed", t, "diff", s - t)
print(all(r[1] > j[1] and r[0] == j[0] for r, j in zip(rows, jr)), "report dates all after J&J dates")
print(fx[0], fx[-1], min(int(f[2]) for f in fx))
for r in rows: print(r[0], r[1], r[2], r[3], r[4], r[5])
