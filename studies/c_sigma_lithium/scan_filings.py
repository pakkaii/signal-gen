"""Turn every downloaded Sigma Lithium EDGAR document into plain text and list the sentences
that mention tonnes together with shipping, sales, production or the suspension.

Writes data/filing_text/<filing>__<doc>.txt and mentions.csv (filing date, accession, document,
sentence). Used to build reported.csv and the interim-disclosure list by hand-checked rules in
build_reported.py.
"""
import csv
import glob
import html
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
EDG = os.path.join(HERE, "data", "edgar")
TXT = os.path.join(HERE, "data", "filing_text")
os.makedirs(TXT, exist_ok=True)

KEY = re.compile(r"(tonnes|\bt\b|\bkt\b|metric tons|wmt|dmt)", re.I)
TOPIC = re.compile(r"ship|sold|sale|sell|deliver|produc|suspen|halt|injunction|vessel|cargo",
                   re.I)


def text_of(b):
    t = b.decode("utf-8", "ignore")
    t = re.sub(r"(?is)<(script|style).*?</\1>", " ", t)
    t = re.sub(r"<[^>]+>", " ", t)
    t = html.unescape(t).replace("\xa0", " ")
    return re.sub(r"\s+", " ", t)


def main():
    out = []
    for folder in sorted(glob.glob(os.path.join(EDG, "*"))):
        date, acc = os.path.basename(folder).split("_", 1)
        for p in sorted(glob.glob(os.path.join(folder, "*.htm*"))):
            doc = os.path.basename(p)
            t = text_of(open(p, "rb").read())
            with open(os.path.join(TXT, f"{date}_{acc}__{doc}.txt"), "w", encoding="utf-8") as f:
                f.write(t)
            for s in re.split(r"(?<=[.;])\s+(?=[A-Z(•])", t):
                if KEY.search(s) and TOPIC.search(s) and re.search(r"\d", s) and len(s) < 1500:
                    out.append((date, acc, doc, s.strip()))
    with open(os.path.join(HERE, "mentions.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["filing_date", "accession", "document", "sentence"])
        w.writerows(out)
    print(len(out), "sentences")


if __name__ == "__main__":
    main()
