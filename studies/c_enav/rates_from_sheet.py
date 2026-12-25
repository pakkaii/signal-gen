"""rates.csv: Italy's national en-route unit rate and planned service units, from the sheet behind Eurocontrol's dashboard."""
import csv
rows = [r for r in csv.DictReader(open("data/unit_rates_sheet.csv", encoding="utf-8")) if r["Entity_Name"] == "Italy" and r["Entity_Type"] == "ECZ" and int(r["Year"]) >= 2018]
with open("rates.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["year", "unit_rate_eur", "planned_service_units", "table_it_comes_from"])
    for r in rows:
        w.writerow([r["Year"], round(float(r["Unit_Rate_EUR"]), 2), round(float(r["SU_UR"])), r["Source"]])
print(open("rates.csv").read())
