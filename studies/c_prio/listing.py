"""Lists the saved catalogue; numbers in titles masked (years and one- and two-digit numbers kept)."""
import json, re, sys, collections
sys.stdout.reconfigure(encoding="utf8")
M = json.load(open("data/catalogue.json", encoding="utf8"))["data"]["document_metas"]
if __name__ == "__main__":
    print(len(M), collections.Counter((d["category_internal_name"], d["file_year"]) for d in M if 0) , sorted(M[0]))
    pat = sys.argv[1]
    for d in sorted(M, key=lambda d: d["file_date"]):
        t = d.get("file_title") or d["file_name_original"] or ""
        if re.search(pat, d["category_internal_name"] + " " + t, re.I):
            print(d["file_date"][:10], d["file_year"], d.get("file_quarter"), d["category_internal_name"][8:20], re.sub(r"(?<!\d)(?!20[12]\d(?!\d))\d[\d.,]{2,}", "#", t)[:110], (d["file_url"] or "")[8:16], d["file_size"])
