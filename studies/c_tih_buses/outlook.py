"""Sentences in the results announcements that look ahead and mention fares, patronage or revenue (search for guidance)."""
import pathlib, re, subprocess
for f in sorted(pathlib.Path("data/results").glob("*.pdf")):
    t = re.sub(r"\s+", " ", subprocess.run(["pdftotext", "-enc", "UTF-8", str(f), "-"], capture_output=True).stdout.decode("utf8", "replace"))
    for s in t.split(". "):
        if len(s) < 900 and re.search(r"(?i)\b(expect|forecast|anticipat|look forward|outlook|looking ahead|will (increase|decrease|rise|grow|improve|decline))", s) and re.search(r"(?i)fare|patronage|ridership|passenger|revenue", s) and re.search(r"\d", s): print(f.stem, "|", s[:450])
