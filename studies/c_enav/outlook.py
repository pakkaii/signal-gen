"""Prints sentences that may hold a traffic number for the future, or for part of a quarter, from ENAV's reports and slides."""
import glob, re, subprocess, sys
sys.stdout.reconfigure(encoding="utf-8")
for f in sorted(glob.glob("data/enav/*.[pP][dD][fF]")):
    if not re.search(sys.argv[1], f): continue
    t = subprocess.run(["pdftotext", "-enc", "UTF-8", f, "-"], capture_output=True).stdout.decode("utf-8", "replace"); print("##", f.split("enav")[-1][1:] if 0 else f[10:]); seen = set()
    for i, p in enumerate(t.split("\f"), 1):
        p = re.sub(r"\s+", " ", p)
        for x in re.split(r"(?<=[a-z%)])\. (?=[A-Z])", p):
            if re.search(r"traffic|service unit", x, re.I) and re.search(r"%", x) and re.search(r"forecast|estimat|expect|outlook|STATFOR|(in|of|since) (January|February|April|July|October)|first months?|next year|for (the year )?20(17|18|19|20)\b|summer season", x) and x not in seen:
                seen.add(x); print(f"  p{i}: {x[:600]}")
