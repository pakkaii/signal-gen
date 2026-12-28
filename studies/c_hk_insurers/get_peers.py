"""Downloads the first- and third-quarter reports of five large insurers (rivals) from the exchange's site, addresses from its own title lists."""
import html, json, re, sys
import net
net.DEFAULT_GAP = 10.5
N = {"02628": "China Life", "02601": "China Pacific", "01336": "New China Life", "02318": "Ping An", "01339": "PICC"}
jobs = {}
for c in N:
    for x in json.loads(json.load(open(net.DATA / "lists" / f"l{c}.json", encoding="utf8"))["result"]):
        t = re.sub(r"\s+", " ", html.unescape(x["TITLE"])).strip(); d = x["DATE_TIME"]; m = d[3:5]; y = int(d[6:10])
        if m not in ("04", "10") or not 2017 <= y or (y, m) == (2026, "10") or not x["FILE_LINK"].lower().endswith(".pdf"): continue
        if not re.search(r"(first|third) quarter(ly)? (report|results)|quarter(ly)? report|unaudited results for the (three|nine) months", t, re.I) or re.search(r"voluntary|overseas|presentation|bank|convening|briefing|solvency|board|property and casualty|indicator|estimated", t, re.I): continue
        jobs.setdefault((y, m, c), (d, x))                           # newest first in the list; the one printed latest before the month's end is kept
order = sorted(jobs, key=lambda k: (2020 <= k[0] <= 2023, k))
print(len(order), "reports; missing:", [(y, m, N[c]) for y in range(2017, 2027) for m in ("04", "10") for c in N if (y, m, c) not in jobs and (y, m) != (2026, "10")], flush=True)
if "--list" in sys.argv: [print(k, jobs[k][0], jobs[k][1]["TITLE"][:70]) for k in order if k[2] == "01339"]; sys.exit()
for k in order:
    d, x = jobs[k]; dest = net.DATA / "peers" / f"{k[2]}_{d[6:10]}{d[3:5]}{d[:2]}.pdf"
    if dest.exists(): continue
    s, h, b = net.fetch("https://www1.hkexnews.hk" + x["FILE_LINK"], dest)
    print(k, s, len(b), flush=True)
    if s != 200 or b[:4] != b"%PDF": print("STOP"); sys.exit(1)
print("done")
