"""Operators' own traffic releases that a script can read (used for release dates and to check Eurostat).
Called from get_data.py.  Athens: one PDF per month on media.aia.gr; the server's Last-Modified date is the
publication date, and each PDF carries the monthly table for the year so far and the year before."""
import calendar

AIA = ("https://media.aia.gr/assets/aiaportal/media/root/corporate/statistics/passengers-traffic-new/"
       "passenger-traffic-{m}-{y}-en.pdf")


def download(fetch, DATA):
    # only these names exist on the server (the other months of 2024-2026 answer "not found")
    for y, i in ((2025, 3), (2026, 3), (2026, 4), (2026, 5), (2026, 6), (2026, 7), (2026, 9), (2026, 10)):
        if True:
            fetch(AIA.format(m=calendar.month_name[i].lower(), y=y), DATA / "athens" / f"passenger-traffic-{y}-{i:02d}.pdf", pause=3)


FRA_BASE = "https://www.fraport.com/content/dam/fraport-company/documents/investoren/"
FRA = {
    "fraport/fra_monthly_2026.xlsx": "eng/financial-and-traffic-figures/traffic-figures/fra/2026/Monthly%20Traffic%20Figures,%20basic%20values.xlsx/_jcr_content/renditions/original.media_file.download_attachment.file/Monthly%20Traffic%20Figures,%20basic%20values.xlsx",
    "fraport/group_monthly_2026.xlsx": "eng/financial-and-traffic-figures/traffic-figures/group/2026/Monthly%20Group%20Traffic%20Figures.xlsx/_jcr_content/renditions/original.media_file.download_attachment.file/Monthly%20Group%20Traffic%20Figures.xlsx",
    "fraport/archive_2017_2025.zip": "finanz--und-verkehrszahlen/verkehrszahlen/archiv/Fraport%20Traffic%20Figures%202017-2025.zip/_jcr_content/renditions/original.media_file.download_attachment.file/Fraport%20Traffic%20Figures%202017-2025.zip",
}


def download_fraport(fetch, DATA):
    for dest, path in FRA.items():
        fetch(FRA_BASE + path, DATA / dest, pause=5)
