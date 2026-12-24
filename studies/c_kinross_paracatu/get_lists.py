"""Kinross's own list of news releases, title and time only, one request a year (robots file allows all, 10 s apart)."""
import json, net
U = ("https://www.kinross.com/feed/PressRelease.svc/GetPressReleaseList?LanguageId=1&bodyType=0&pressReleaseDateFilter=3"
     "&categoryId=1cb807d2-208f-4bc3-9133-6a9ad45ac3b0&pageSize=-1&pageNumber=0&tagList=&includeTags=true&year={}&excludeSelection=1")
for y in range(2014, 2027):
    s, h, b = net.fetch(U.format(y), net.DATA / f"list_{y}.json")
    if s != 200:
        raise SystemExit(f"stopped at {y}: {s}")
    for r in reversed(json.loads(b)["GetPressReleaseListResult"]):
        print(r["PressReleaseDate"], "|", r["Headline"].strip(), "|", r["LinkToDetailPage"].split("/")[-2])
