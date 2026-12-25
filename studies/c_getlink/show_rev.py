"""show_rev.py [part of name]: the lines of each saved revenue release that hold the Shuttle line, the vehicles and the rate."""
import json, re, subprocess, sys
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
for f, k in sorted(json.load(open("data/checked.json")).items(), key=lambda x: x[0][-12:]):
    if k == "revenue en" and (len(sys.argv) < 2 or any(a in f for a in sys.argv[1:])):
        t = subprocess.run(["pdftotext", "-table", "data/pdf/" + f, "-"], capture_output=True).stdout.decode("utf-8", "replace")
        L = [re.sub(r"\s{2,}", "  ", x.strip()) for x in t.splitlines() if x.strip()]
        print("=====", f); print("  ", " / ".join(L[:7])[:260])
        n = 0
        for l in L:
            if re.search(r"myferrylink|trafi. mfl", l, re.I): n = 4
            if re.search(r"^\W*(eurotunnel shuttles|shuttle services|truck shuttles?|trucks|cars|coaches|passenger shuttles?|passenger vehicles|shuttle)\b.*\d", l, re.I) or re.search(r"quarter|half|nine months|full year|average exchange|year to date|published|recalculated|restated", l, re.I) and len(l) < 110 and re.search(r"\d|quarter|year|half", l, re.I):
                print("    |", l[:140]); n += 1
            if n > 30: break
