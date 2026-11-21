"""SEC EDGAR helpers: list a foreign issuer's 6-K filings and read their documents as plain text."""
import html
import json
import re

import common as C


def filings(cik, form="6-K"):
    sub = json.loads(C.get(f"https://data.sec.gov/submissions/CIK{cik:010d}.json", cache=f"sec/sub_{cik}.json"))
    recs = [sub["filings"]["recent"]]
    for f in sub["filings"]["files"]:
        recs.append(json.loads(C.get("https://data.sec.gov/submissions/" + f["name"], cache="sec/" + f["name"])))
    out = []
    for r in recs:
        for i in range(len(r["form"])):
            if r["form"][i] == form:
                out.append((r["filingDate"][i], r["accessionNumber"][i], r["primaryDocument"][i]))
    return sorted(out)


def docs(cik, acc):
    """[(name, url)] of the .htm documents in a filing."""
    base = f"https://www.sec.gov/Archives/edgar/data/{cik}/{acc.replace('-', '')}/"
    try:
        idx = json.loads(C.get(base + "index.json", cache=f"sec/{cik}/{acc}_index.json"))
    except Exception as e:  # noqa: BLE001  (a filing the server will not list is skipped, and said so)
        print("  skipped filing", acc, repr(e)[:60])
        return []
    return [(d["name"], base + d["name"]) for d in idx["directory"]["item"] if d["name"].lower().endswith((".htm", ".html")) and "index" not in d["name"].lower()]


def text(cik, acc, name, url):
    try:
        raw = C.get(url, cache=f"sec/{cik}/{acc}_{name}").decode("utf-8", "replace")
    except Exception as e:  # noqa: BLE001
        print("  skipped document", url, repr(e)[:60])
        return ""
    raw = re.sub(r"(?is)<(script|style).*?</\1>", " ", raw)
    raw = re.sub(r"(?i)</(td|th)>", " | ", raw)
    raw = re.sub(r"(?i)</(tr|p|div)>|<br */?>", "\n", raw)
    t = html.unescape(re.sub(r"<[^>]+>", "", raw)).replace("\xa0", " ")
    t = re.sub(r"[ \t]+", " ", t)
    t = re.sub(r"(\| )+\|", "|", t)
    return re.sub(r"\n\s*\n+", "\n", t)
