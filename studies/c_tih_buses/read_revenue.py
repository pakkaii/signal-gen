"""Lists every sentence on fare revenue and the revenue note's line in the results announcements, with its page."""
import pathlib, re, subprocess, sys
sys.stdout.reconfigure(encoding="utf-8")
for f in sorted(pathlib.Path("data/results").glob("*.pdf")):
    print("\n####", f.stem)
    pages = subprocess.run(["pdftotext", "-layout", "-enc", "UTF-8", str(f), "-"], capture_output=True).stdout.decode("utf8", "replace").split("\f")
    for i, p in enumerate(pages, 1):
        for l in p.splitlines():
            if re.search(r"Fare revenue from franchised", l): print(f"  p{i} NOTE", re.sub(r"\s+", " ", l))
        t = re.sub(r"\s+", " ", p)
        for m in re.finditer(r"((LWB|KMB)[’']s f|\bF)are revenue for .{0,330}", t): print(f"  p{i}", m[0][:330])
