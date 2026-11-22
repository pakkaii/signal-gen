"""Write reported/paradox_releases_by_quarter.csv: what Paradox itself said it released each quarter
(new games, expansions, DLC), copied from the 'important events' lines of each quarterly report,
and reported/paradox_press_releases.csv: every press release title with its exact timestamp, which
gives the day of most game and DLC launches and of every sales-milestone notice.
"""
import csv, json, os, re
HERE = os.path.dirname(os.path.abspath(__file__))
P = os.path.join(HERE, "data", "paradox")
BASE = "https://www.paradoxinteractive.com"
items = json.load(open(os.path.join(P, "reports_list.json"), encoding="utf8"))["items"]
ENDS = {"march": "03-31", "june": "06-30", "september": "09-30"}
rows = []
for it in sorted(items, key=lambda x: x["date"]):
    s = it["slug"]
    if it["informationType"] not in ("RPT", "KMK") or "correction" in s:
        continue
    y = re.search(r"(20\d\d)", s).group(1)
    pe = y + "-12-31"
    for m, e in ENDS.items():
        if "january-" + m in s:
            pe = y + "-" + e
    t = open(os.path.join(P, "text", s + ".txt"), encoding="utf8").read().replace("\u00ad", "")
    body = t.split("\n", 4)[-1]
    # stop at the CEO comments so that only the events list is used
    cut = re.search(r"words from (the )?ceo|comments? (by|from) (the )?ceo|a word from", body, re.I)
    ev = body[:cut.start()] if cut else body[:4000]
    for line in ev.split("\n"):
        if re.search(r"released|early access|launched|Steam (Summer|Winter|Autumn|Spring) Sale|sale ", line, re.I) and \
                not re.search(r"^Revenues? ", line):
            rows.append([pe, line.strip(), it["date"][:10], BASE + it["href"]])
with open(os.path.join(HERE, "reported", "paradox_releases_by_quarter.csv"), "w", newline="", encoding="utf8") as f:
    w = csv.writer(f)
    w.writerow(["period_end", "company_statement", "report_date", "source_url"])
    w.writerows(rows)
print("release lines:", len(rows))

press = json.load(open(os.path.join(P, "press_list.json"), encoding="utf8"))
with open(os.path.join(HERE, "reported", "paradox_press_releases.csv"), "w", newline="", encoding="utf8") as f:
    w = csv.writer(f)
    w.writerow(["published_utc", "regulatory", "type", "title", "url"])
    for x in sorted(press, key=lambda x: x["date"]):
        w.writerow([x["date"][:16], "yes" if x["isRegulatory"] else "no", x["informationType"], x["title"], BASE + x["href"]])
print("press releases:", len(press))
