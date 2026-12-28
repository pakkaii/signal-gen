"""Downloads the solvency notices and the results announcements of the three insurers from the Hong Kong exchange's site (permission
reported by the owner, 21 December 2026). Addresses come from the exchange's own title lists saved by the scout. 10 s apart, stops for
good at the first refusal; can be stopped and started again. Files stay in data/ (not in git)."""
import html, json, re, sys
import net
net.DEFAULT_GAP = 10.5
S = net.HERE.parent / "idea_scout" / "notes" / "round14" / "files" / "57_work"
NOT = {"tai": r"^SOLVENCY REPORT OF", "re": r"MAIN (SOLVENCY INDICATORS|INDICATORS OF SOLVENCY)", "za": r"KEY SOLVENCY-RELATED"}
RES = r"(ANNUAL|INTERIM) RESULTS"
jobs = []
for c in NOT:
    for x in json.loads(json.load(open(S / f"list_{c}.json", encoding="utf8"))["result"]):
        t = re.sub(r"\s+", " ", html.unescape(x["TITLE"])).strip(); lt = html.unescape(x["LONG_TEXT"]); d = x["DATE_TIME"]; day = d[6:10] + d[3:5] + d[:2]
        if "Cancelled" in lt or not x["FILE_LINK"].lower().endswith(".pdf"): continue
        if re.search(NOT[c], t, re.I): jobs.append((0, day, c, "notices", x))
        elif re.search(RES, t, re.I) and re.search(r"Final Results|Interim Results", lt) and not re.search("SUPPLEMENTAL", t): jobs.append((1, day, c, "results", x))
jobs.sort(key=lambda j: j[:3])
if "--only" in sys.argv: jobs = [j for j in jobs if j[0] == 1 and j[1][:4] in sys.argv[-1].split(",") and int(j[1][4:6]) == 3]
print("notices", sum(j[0] == 0 for j in jobs), "results", sum(j[0] == 1 for j in jobs), flush=True)
if "--list" in sys.argv:
    for j in jobs: print(j[1], j[2], j[3], j[4]["TITLE"][:90])
    sys.exit()
for k, day, c, kind, x in jobs:
    dest = net.DATA / kind / f"{c}_{day}_{x['NEWS_ID']}.pdf"
    if dest.exists(): continue
    s, h, b = net.fetch("https://www1.hkexnews.hk" + x["FILE_LINK"], dest)
    print(day, c, kind, s, len(b), flush=True)
    if s != 200 or b[:4] != b"%PDF": print("STOP"); sys.exit(1)
print("done")
