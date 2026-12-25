"""Does each typed lag figure (and volume) stand on the slide page named in lag.csv? Prints those that do not."""
import csv, re, subprocess, unicodedata
bad = 0
for r in csv.DictReader(open("lag.csv", encoding="utf-8")):
    k = r["release"].replace("-", ""); kind = "detail" if "from the figure tables;" in r["note"] else "slides"
    raw = subprocess.run(["pdftotext", "-layout", "-enc", "UTF-8", f"data/og/{k}_{kind}.pdf", "-"], capture_output=True).stdout.decode("utf8", "replace")
    P = [unicodedata.normalize("NFKC", p) for p in raw.split("\f")]
    n = r["lag"].lstrip("-"); pat = rf"(?<![\d,.]){n}(?![\d,.])"
    on = [i + 1 for i, p in enumerate(P) if re.search(pat, p) and re.search("差損|差益|タイムラグ|スライド", p)]
    v = f"{int(r['vol']):,}"; von = [i + 1 for i, p in enumerate(P) if v in p]
    if int(r["page"]) not in on or not von:
        bad += 1; print(r["release"], "lag", r["lag"], "page", r["page"], "found on", on, "| volume", v, "found on", von)
print("not found as typed:", bad, "of 66")
