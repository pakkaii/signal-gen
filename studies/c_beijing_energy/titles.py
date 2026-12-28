"""Prints the saved HKEXnews title lists. titles.py beh|kongsun regex [from yyyymmdd]"""
import json, re, sys, pathlib
H = pathlib.Path(__file__).resolve().parent
def load(c):
    out = []
    for x in json.loads(json.load(open(H / "data" / f"list_{c}.json", encoding="utf8"))["result"]):
        d = x["DATE_TIME"]
        out.append((d[6:10] + d[3:5] + d[:2], d[11:], re.sub(r"\s+", " ", x["TITLE"]).strip(), x["FILE_LINK"], re.sub(r"<[^>]+>|\s+", " ", x.get("LONG_TEXT", ""))))
    return sorted(out)
if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf8")
    for a in load(sys.argv[1]):
        if re.search(sys.argv[2], a[2] + " | " + a[4], re.I) and a[0] >= (sys.argv[3] if len(sys.argv) > 3 else "0"):
            print(a[0], a[1], a[2][:130], "|", a[3].split("/sehk/")[-1])
