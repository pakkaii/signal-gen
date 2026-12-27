"""Five guesses at file names of the 2018 and 2019 reports, following the known Q4_2019 name (the site no longer lists them). Stops at the first miss of a kind other than 404."""
from net import fetch, DATA
for q in ("Q3_2019", "Q2_2019", "Q1_2019", "Q4_2018", "Q3_2018"):
    s, h, b = fetch(f"https://maximpowercorp.com/wp-content/uploads/{q}_FinancialStatements.pdf", DATA / f"pdf/{q}_FinancialStatements.pdf")
    print(q, s, len(b), next((v for k, v in h.items() if k.lower() == "last-modified"), ""), flush=True)
    if s not in (200, 404): break
