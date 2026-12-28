"""Downloads the arm's notices from the Hong Kong exchange's site (permission reported by the owner, 21 December 2026), addresses from the
exchange's own title list saved by the scout. 10 s apart, stops for good at the first refusal. Can be stopped and started again."""
import html, json, pathlib, re, shutil, sys
import net
S = net.HERE.parent / "idea_scout" / "notes" / "round14" / "files" / "58_work"
r = json.loads(json.load(open(S / "l384.json", encoding="utf8"))["result"])
have = {"20141029": "z14o.pdf", "20180427": "z18a.pdf", "20261030": "z26o.pdf"}       # opened by the scout
n = 0
for x in r:
    if "Results of a Subsidiary" not in x["LONG_TEXT"]: continue
    d = x["DATE_TIME"]; day = d[6:10] + d[3:5] + d[:2]; dest = net.DATA / "arm" / f"{day}_{x['NEWS_ID']}.pdf"
    n += 1
    if dest.exists(): continue
    if day in have:
        dest.parent.mkdir(parents=True, exist_ok=True); shutil.copy(S / have[day], dest); continue
    s, h, b = net.fetch("https://www1.hkexnews.hk" + x["FILE_LINK"], dest)
    print(day, s, len(b), flush=True)
    if s != 200 or b[:4] != b"%PDF": print("STOP"); sys.exit(1)
print("notices", n)
