"""First-printed exports (all vehicles) and registrations of cars + light vans in the makers' letters against today's central bank series. Signal only."""
import csv, pathlib, re, subprocess
H = pathlib.Path(__file__).resolve().parent
C = {r["month"]: r for r in csv.DictReader(open(H / "counts.csv"))}
num = r"(\d{1,3}(?:[.,]\d)) ?mil"
for f in sorted((H / "data" / "letters").glob("*.pdf")):
    t = subprocess.run(["pdftotext", "-layout", "-enc", "UTF-8", "-l", "3", str(f), "-"], capture_output=True).stdout.decode("utf8", "replace")
    y, m = int(f.name[:4]), int(f.name[5:7]) - 1
    if m == 0: y, m = y - 1, 12
    c = C[f"{y}-{m:02d}"]; rows = [re.findall(num, l) for l in t.splitlines() if re.search(num, l)][:14]
    print(f.name, "today: exports", int(c["exports"]) / 1000, "cars", int(c["cars"]) / 1000, "vans", int(c["light_vans"]) / 1000, "| letter:", rows[:6])
