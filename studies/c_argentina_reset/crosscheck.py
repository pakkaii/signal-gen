"""Second place for every segment figure: the segment note in the accounts of the same quarter must hold the same year to date and quarter."""
import csv, pathlib, re, subprocess
H = pathlib.Path(__file__).resolve().parent
for r in csv.DictReader(open(H / "figures.csv", encoding="utf-8")):
    f = H / f"data/ccu/fs_{r['quarter']}.pdf"
    if not f.exists():
        print(r["quarter"], "no accounts"); continue
    t = subprocess.run(["pdftotext", "-enc", "UTF-8", "-raw", str(f), "-"], capture_output=True).stdout.decode("utf-8", "replace")
    nums = {round(int(re.sub("[.,]", "", m)) / 1000) for m in re.findall(r"\d{1,3}(?:[.,]\d{3}){2}", t)}
    near = lambda v: any(v + k in nums for k in (-1, 0, 1))
    y, s = int(r["segment_ytd"]), int(r["segment_quarter"])
    print(r["quarter"], "year to date", "ok" if near(y) else "NOT FOUND", "| quarter", "ok" if near(s) else ("(year only in accounts)" if r["quarter"][5] == "4" else "NOT FOUND"))
