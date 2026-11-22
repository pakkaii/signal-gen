"""Writes the hand-collected CSVs (release dates, operators' own figures used to check Eurostat, Eurocontrol's
publication dates, scope changes). Every row has a source. Collected 22 November 2026."""
import csv
import pathlib

HERE = pathlib.Path(__file__).resolve().parent
AIA = "https://media.aia.gr/assets/aiaportal/media/root/corporate/statistics/passengers-traffic-new/passenger-traffic-{}-en.pdf"
VIE = "https://viennaairport.com/jart/prj3/news_press/uploads/db-con_def-uploads/va-news/{}"
ADP = "https://echanges.dila.gouv.fr/OPENDATA/AMF/ECO/{}"
FRA = "https://www.fraport.com/en/newsroom/press-releases/2026/traffic-figures/{}"
HDR = "date in the Last-Modified header of the file"

release = [  # operator, month, release date, source, how the date was read
    ("athens", "2025-03", "2025-04-07", AIA.format("march-2025"), HDR),
    ("athens", "2026-03", "2026-04-06", AIA.format("march-2026"), HDR),
    ("athens", "2026-04", "2026-05-07", AIA.format("april-2026"), HDR),
    ("athens", "2026-05", "2026-06-05", AIA.format("may-2026"), HDR),
    ("athens", "2026-06", "2026-07-06", AIA.format("june-2026"), HDR),
    ("athens", "2026-07", "2026-08-05", AIA.format("july-2026"), HDR),
    ("athens", "2026-09", "2026-10-06", AIA.format("september-2026"), HDR),
    ("athens", "2026-10", "2026-11-05", AIA.format("october-2026"), HDR),
    ("aena", "2026-05", "2026-06-12", "https://www.aena.es/doc/pressdetail/260612-aena-estadisticas-mayoen.pdf", "date in the file name"),
    ("aena", "2026-06", "2026-07-14", "https://www.aena.es/doc/pressdetail/260714-aena-estadisticas-junioen.pdf", "date in the file name"),
    ("aena", "2026-10", "2026-11-12", "https://www.aena.es/en/press/aena-group-airports-recorded-36.6-million-passengers-in-october.html", "date on the release"),
    ("fraport", "2026-02", "2026-03-12", FRA.format("fraport-traffic-figures---february-2026--winter-weather-and-indu.html"), "date reported by a web search of the release"),
    ("fraport", "2026-04", "2026-05-15", FRA.format("fraport-traffic-figures---april-2026--passenger-and-cargo-traffi.html"), "date on the release"),
    ("fraport", "2026-06", "2026-07-13", FRA.format("fraport-traffic-figures---june-and-first-half-of-2026.html"), "date reported by a web search of the release"),
    ("fraport", "2026-07", "2026-08-13", FRA.format("fraport-traffic-figures---july-2026--passenger-numbers-and-freig.html"), "date reported by a web search of the release"),
    ("fraport", "2026-08", "2026-09-11", "https://www.fraport.com/en/newsroom/pressreleases.html", "date in the press list of the company, via web search"),
    ("fraport", "2026-10", "2026-11-12", "https://www.fraport.com/en/newsroom/pressreleases.html", "date given in ideas.csv"),
    ("vienna", "2026-01", "2026-02-12", VIE.format("PA2026/08_2026.pdf"), HDR),
    ("vienna", "2026-02", "2026-03-12", VIE.format("PA2026/12_2026.pdf"), HDR),
    ("vienna", "2026-03", "2026-04-16", VIE.format("14_2026.pdf"), HDR),
    ("vienna", "2026-04", "2026-05-18", VIE.format("PA2026/18_2026.pdf"), HDR),
    ("vienna", "2026-05", "2026-06-16", VIE.format("PA2026/23_2026.pdf"), HDR),
    ("vienna", "2026-06", "2026-07-14", VIE.format("PA2026/E-37_2026.pdf"), HDR),
    ("zurich", "2026-05", "2026-06-10", "https://newsroom.flughafen-zuerich.ch/download/c6845080-54f8-4b38-8be2-8f05d4dcf523/keyfiguresmay2026pdf.pdf", HDR),
    ("zurich", "2026-10", "2026-11-11", "https://newsroom.flughafen-zuerich.ch/en/key-traffic-figures-october-2026/", "date on the release"),
    ("copenhagen", "2026-04", "2026-05-04", "https://www.cph.dk/en/about-cph/press/news/2026/05/more international travellers at copenhagen airport", "date reported by a web search of the release (the site refuses scripts)"),
    ("adp", "2026-01", "2026-02-16", ADP.format("2026/02/FCECO080955_20260216.pdf"), "date in the file name at the regulator"),
    ("adp", "2026-02", "2026-03-16", ADP.format("2026/03/FCECO081256_20260316.pdf"), "date in the file name at the regulator"),
    ("adp", "2026-03", "2026-04-16", ADP.format("2026/04/FCECO081624_20260416.pdf"), "date in the file name at the regulator"),
    ("adp", "2026-06", "2026-07-16", ADP.format("2026/07/FCECO082632_20260716.pdf"), "date in the file name at the regulator"),
]
own = [  # operator, month, passengers in the operator's own release, source
    ("aena", "2026-06", 31639672, "https://www.aena.es/doc/pressdetail/260714-aena-estadisticas-junioen.pdf (Spanish network; via web search)"),
    ("vienna", "2026-01", 1910186, VIE.format("PA2026/08_2026.pdf") + " (Vienna site; via web search)"),
    ("vienna", "2026-03", 2269047, VIE.format("14_2026.pdf") + " (via web search)"),
    ("vienna", "2026-04", 2578674, VIE.format("PA2026/18_2026.pdf") + " (via web search)"),
    ("vienna", "2026-05", 2743817, VIE.format("PA2026/23_2026.pdf") + " (via web search)"),
    ("vienna", "2026-06", 2832434, VIE.format("PA2026/E-37_2026.pdf") + " (via web search)"),
    ("vienna", "2026-09", 2910597, "ideas.csv row for Flughafen Wien (its verification links)"),
]
euro = [  # release date of the monthly Eurocontrol performance data; each covers data to the end of the month before
    ("2021-08-16", "August 2021 Release"), ("2021-09-17", "202109 release"), ("2021-10-18", "October 2021 Release"),
    ("2021-11-16", "Nov 2021 release"), ("2021-12-15", "December 2021 Release"), ("2022-01-18", "January 2022 Release"),
    ("2022-02-17", "Feb 2022 release"), ("2022-03-18", "March 2022 Release"), ("2022-04-11", "202204 release"),
    ("2022-05-17", "202205 release"), ("2022-06-15", "202206 release"), ("2022-07-14", "202207 release"),
    ("2022-08-12", "202208 release"), ("2022-09-16", "202209 release"), ("2022-10-17", "202210 release"),
    ("2022-11-18", "202211 release"), ("2022-12-15", "202212 release"), ("2023-01-18", "202301 release"),
    ("2023-02-16", "202302 release"), ("2023-03-20", "March 2023 Release"), ("2023-04-21", "preparation for release"),
]
scope = [
    ("aena", "London Luton (majority-owned) and the Brazilian airports are in the group figure but not in this test: the figure tested is the Spanish network, 83% of group passengers (30.5 of 36.6 million in October 2026)", "excluded"),
    ("aena", "Murcia: San Javier (LELC) closed and Corvera (LEMI) opened in January 2019; only airports present in both sources for every month are summed, so both drop out", "excluded from both sides"),
    ("aena", "Small Spanish airports below the Eurostat reporting threshold (Badajoz, Leon, Salamanca and others) are in the Aena figure but not in the tested sum", "excluded"),
    ("athens", "One airport is the whole company; listed only since February 2024, but the airport figures go back further", "none"),
    ("fraport", "Only Frankfurt is tested (its own monthly file). Group airports abroad (Greece, Brazil, Lima, Antalya, Ljubljana, Bulgaria) are excluded: Frankfurt was 4.8 of 12.2 million group passengers in April 2026", "excluded"),
    ("vienna", "Only the Vienna site is tested: Malta and Kosice are excluded (Vienna is about 30.5 of 42.5 million group passengers forecast for 2026)", "excluded"),
    ("zurich", "Only Zurich airport; the foreign concessions of the group (Brazil, Chile, India) are excluded", "excluded"),
    ("copenhagen", "Only Copenhagen (Kastrup); Roskilde is excluded", "excluded"),
    ("adp", "Only Paris-Charles de Gaulle plus Paris-Orly; TAV Airports, GMR and other holdings are excluded (Paris was 8.3 of 27.8 million group passengers in March 2026)", "excluded"),
]


def w(name, header, rows):
    with open(HERE / name, "w", newline="", encoding="utf-8") as f:
        c = csv.writer(f)
        c.writerow(header)
        c.writerows(rows)


w("release_dates.csv", ["operator", "month", "release_date", "source_url", "how_read"], release)
w("own_figures_check.csv", ["operator", "month", "own_passengers", "source"], own)
w("eurocontrol_release_dates.csv", ["release_date", "note", "source_url"],
  [(d, m, "https://api.github.com/repos/euctrl-pru/portal/commits (the public code repository behind ansperformance.eu)") for d, m in euro]
  + [("2026-11-16", "Last-Modified header of airport_traffic_2026.csv (the Excel version: 2026-11-13); data to 31 October 2026",
      "https://www.eurocontrol.int/performance/data/download/csv/airport_traffic_2026.csv")])
w("own_ytd_check.csv", ["operator", "period", "own_passengers", "source"], [
    ("zurich", "2026-01 to 2026-05", 12870095, "https://newsroom.flughafen-zuerich.ch/download/c6845080-54f8-4b38-8be2-8f05d4dcf523/keyfiguresmay2026pdf.pdf (via web search)"),
    ("vienna", "2026-01 to 2026-06", 14267744, VIE.format("PA2026/E-37_2026.pdf") + " (via web search)"),
])
w("scope_changes.csv", ["operator", "what", "treatment"], scope)
