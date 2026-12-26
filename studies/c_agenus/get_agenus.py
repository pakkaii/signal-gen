"""Agenus (CIK 1098972): filing dates and total revenue from data.sec.gov. The royalty line is not in these files."""
from net import fetch, DATA
for u, d in (("https://data.sec.gov/submissions/CIK0001098972.json", "subs.json"), ("https://data.sec.gov/api/xbrl/companyconcept/CIK0001098972/us-gaap/Revenues.json", "rev.json"), ("https://data.sec.gov/api/xbrl/companyconcept/CIK0001098972/us-gaap/RevenueFromContractWithCustomerExcludingAssessedTax.json", "rev2.json")):
    s, h, b = fetch(u, DATA / d); print(d, s, len(b), flush=True)
    if s not in (200, 404): break
