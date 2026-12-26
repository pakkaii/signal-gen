"""Opens the news pages that date the plant stops (found by web search), one at a time, and prints only sentences about stopping or restarting."""
import re, sys, net
sys.stdout.reconfigure(encoding="utf-8")
U = """https://propakistani.pk/2024/08/09/bolan-castings-ltd-to-halt-production-for-5-days-next-week/
https://mettisglobal.news/millat-tractors-to-shut-down-its-manufacturing-plant-for-annual-maintenance
https://profit.pakistantoday.com.pk/2025/07/11/bolan-castings-to-resume-production-on-july-14-after-positive-developments-in-tractor-market/
https://propakistani.pk/2024/08/23/bolan-castings-limited-halts-production-until-further-notice/
https://mettisglobal.news/millat-tractors-extends-the-date-to-restart-its-manufacturing-plant
https://propakistani.pk/2024/09/16/bolan-castings-ltd-resumes-production-after-3-weeks/
https://profit.pakistantoday.com.pk/2020/04/14/millat-tractors-to-resume-production-operations-from-tomorrow
https://propakistani.pk/2024/09/03/millat-tractors-to-resume-production-tomorrow/
https://mettisglobal.news/millat-tractors-resumes-production-operations-after-halt-of-15-days/
https://propakistani.pk/2023/01/13/pakistans-biggest-tractor-manufacturer-to-resume-operations-next-week/
https://propakistani.pk/2025/05/23/bolan-castings-extends-production-shutdown/
https://profit.pakistantoday.com.pk/?p=172200
https://profit.pakistantoday.com.pk/?p=148611""".split()
for i, u in enumerate(U):
    s, h, b = net.fetch(u, net.DATA / f"stops/{i:02d}.html"); print("\n##", s, u)
    if s != 200: continue
    t = re.sub(r"\s+", " ", re.sub("<[^>]+>", " ", re.sub(r"(?s)<(script|style).*?</\1>", "", b.decode("utf8", "replace"))))
    for x in re.split(r"(?<=[.!?]) ", t):
        if re.search(r"(?i)(resum|halt|suspen|shut|clos|restart|stop)", x) and re.search(r"(?i)\b(jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\b", x) and re.search("(?i)millat|bolan|plant|company|production", x):
            print(" -", re.sub(r"\d[\d,]*\.\d+|\d+,\d+", "#", x)[:330])
