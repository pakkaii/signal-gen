"""Prints every line about en-route revenue in ENAV's reports, with its page (raw text order)."""
import glob, re, subprocess, sys
sys.stdout.reconfigure(encoding="utf-8")
for f in sorted(glob.glob("data/enav/*.pdf")):
    if not re.search(sys.argv[1], f): continue
    t = subprocess.run(["pdftotext", "-raw", "-enc", "UTF-8", f, "-"], capture_output=True).stdout.decode("utf-8", "replace")
    print("##", f)
    for i, p in enumerate(t.split("\f"), 1):
        for l in p.splitlines():
            if re.search(sys.argv[2], l, re.I): print(f"  p{i}: {l[:220]}")
