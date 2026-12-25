"""view.py DATE...: Shuttle revenue and vehicle rows of the saved releases, compact."""
import json, re, subprocess, sys
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
for d in sys.argv[1:]:
    for f, k in json.load(open("data/checked.json")).items():
        if k == "revenue en" and d in f:
            t = subprocess.run(["pdftotext", "-table", "data/pdf/" + f, "-"], capture_output=True).stdout.decode("utf-8", "replace")
            L = [re.sub(r"\s{2,}", "  ", x.strip()) for x in t.splitlines() if x.strip()]
            print("=====", f, "|", " / ".join(L[:6])[:130]); n = 0
            for l in L:
                if re.search(r"^\W*((eurotunnel )?shuttles?( services| revenue)?|truck shuttles?|trucks|cars|coaches|passenger shuttles?|passenger vehicles)\W.*\d[\d,.]*\s+\d", l, re.I) or (len(l) < 75 and re.search(r"^\W*(revenues?|traffic|eurotunnel traffic|fixed link traffic|first|second|third|1st|2nd|3rd|year to date|half)\b", l, re.I) and re.search("quarter|half|nine|year", l, re.I)):
                    print("   ", l[:110]); n += 1
                if n > 26: break
