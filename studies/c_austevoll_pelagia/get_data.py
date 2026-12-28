"""Downloads the yearly landing files (Kilde: Fiskeridirektoratet, NLOD) into data/raw. 10 s apart,
stops for good at the first answer that is not 200. Files already there are not asked for again."""
import sys
import zipfile
import net
YEARS = [int(a) for a in sys.argv[1:]] or [2014, 2015, 2017, 2018, 2020, 2021, 2022, 2023, 2025]
for y in YEARS:
    dest = net.DATA / "raw" / f"fangst_{y}.zip"
    s, h, b = net.fetch(f"https://register.fiskeridir.no/uttrekk/fangstdata_{y}.csv.zip", dest)
    print(y, s, len(b), h.get("Last-Modified", ""), flush=True)
    if s != 200:
        sys.exit("stopped: " + str(s))
    zipfile.ZipFile(dest).infolist()
