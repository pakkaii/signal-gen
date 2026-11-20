"""Round 2 of the store-count test (20 Nov 2026): 37 more chains.

Figures are read from studies/store_counts/data/summary.csv and the reported_*.csv files, so
rerunning the test (series.py, analyse.py) and rebuilding updates these rows.
"""
import csv
from pathlib import Path

D = Path(__file__).resolve().parent.parent / "studies" / "store_counts" / "data"


def band(x, cuts):
    return 1 + sum(x >= c for c in cuts)


def verdict(n, w, ef, en, lead):
    """Same rule for every round 2 chain."""
    if lead < 7:
        return "no lead: the company publishes its own count within days"
    if n < 8:
        return "promising but too few quarters to trust" if n and w / n >= 0.7 else "skip"
    if w / n >= 0.75 and ef < en:
        return "worth building"
    if (w / n >= 0.6 and ef < en) or (w / n >= 0.5 and ef <= 0.6 * en):
        return "build with caution"
    return "skip"


# test name: (row company name, industry, ticker and exchange, unit, release type, pitfall)
ROUND2 = {
    "Ross Dress for Less": ("Ross Stores (store count)", "Off-price clothing retail", "ROST, Nasdaq", "Ross Dress for Less stores", "Quarterly earnings release", "Openings come in two seasonal waves, so a quarter with few openings gives little to forecast; dd's DISCOUNTS stores are not in the store finder."),
    "Outback Steakhouse": ("Bloomin' Brands (Outback restaurant count)", "Casual dining", "BLMN, Nasdaq", "US Outback restaurants", "Quarterly earnings release", "The count moves by only about 2 a quarter (mostly closures), so it says little about revenue."),
    "B&M (UK)": ("B&M European Value Retail (store count)", "Discount retail", "BME, London Stock Exchange", "B&M UK stores", "Quarterly trading update or results", "B&M reports quickly (about 18 days), so the lead is short; Heron Foods and France are not covered."),
    "McDonald's Japan": ("McDonald's Holdings Japan (restaurant count)", "Quick-service restaurants", "2702, Tokyo Stock Exchange", "restaurants in Japan", "Quarterly results (a monthly store release may come earlier; unverified)", "If the monthly store release gives the count earlier, the real lead is much shorter than 40 days."),
    "Accor": ("Accor (hotel count)", "Hotels", "AC, Euronext Paris", "hotels in the network", "Quarterly revenue release or half-year results", "Hotels are lumpy (whole portfolios convert at once), and in Q3 2024 the reported count fell without explanation."),
    "Dollarama": ("Dollarama (store count)", "Discount retail", "DOL, Toronto Stock Exchange", "stores in Canada", "Quarterly results", "From 2025 the company total includes The Reject Shop in Australia; compare with the Canada-only figure."),
    "Lovisa": ("Lovisa (store count)", "Jewellery retail", "LOV, Australian Securities Exchange", "stores worldwide", "Half-year and full-year results, and trading updates", "Many counts are given as at the release date, and from 2025 Jewells trial stores are included."),
    "Papa John's": ("Papa John's (North America restaurant count)", "Pizza delivery", "PZZA, Nasdaq", "North America restaurants", "Quarterly earnings release", "The store finder sits about 3% below the reported count, so use the change, not the level."),
    "Chili's": ("Brinker International (Chili's restaurant count)", "Casual dining", "EAT, NYSE", "US Chili's restaurants", "Quarterly earnings release", "Net change is only about 2 a quarter; Chili's sales growth comes from existing restaurants, not openings."),
    "Firehouse Subs": ("Restaurant Brands International (Firehouse Subs count)", "Quick-service restaurants", "QSR, NYSE and Toronto Stock Exchange", "Firehouse Subs US and Canada restaurants", "Quarterly earnings release", "Firehouse is a small part of RBI, and RBI's scope changed from global to US and Canada in late 2022."),
    "Domino's (US)": ("Domino's Pizza (US store count)", "Pizza delivery", "DPZ, Nasdaq", "US stores", "Quarterly earnings release", "Only 11 quarters of store-finder data; its average miss is half the simple forecast's, but it won only 5 of 10 quarters."),
    "Ulta Beauty": ("Ulta Beauty (store count)", "Beauty retail", "ULTA, Nasdaq", "US Ulta Beauty stores", "Quarterly earnings release", "From 2025 the company total adds Space NK and international stores; compare with US Ulta Beauty stores only."),
    "El Pollo Loco": ("El Pollo Loco (restaurant count)", "Quick-service restaurants", "LOCO, Nasdaq", "US system restaurants", "Quarterly earnings release", "Openings are about 2 a quarter, so one restaurant early or late decides the result."),
    "Leslie's": ("Leslie's (store count)", "Pool supplies retail", "LESL, Nasdaq", "locations", "Quarterly filing (releases give only rounded counts)", "Several reported values are counts at the filing date, and the store finder sits about 9% below the reported count."),
    "Natural Grocers": ("Natural Grocers (store count)", "Grocery retail", "NGVC, NYSE", "stores", "Quarterly earnings release", "It opens about one store a quarter, so the count says almost nothing about revenue."),
    "Petco": ("Petco (pet care center count)", "Pet retail", "WOOF, Nasdaq", "US and Puerto Rico pet care centers", "Quarterly earnings release (exact count only from late 2025)", "Only 5 testable quarters because the company gave rounded counts before late 2025."),
    "Bath & Body Works (US)": ("Bath & Body Works (US store count)", "Specialty retail", "BBWI, NYSE", "US company-operated stores", "Quarterly earnings release", "Only 7 testable quarters (the store finder starts in mid-2024)."),
    "Dick's Sporting Goods": ("Dick's Sporting Goods (store count)", "Sporting goods retail", "DKS, NYSE", "DICK'S stores", "Quarterly earnings release", "Only 6 testable quarters; the store finder lists about 7% more stores than DICK'S reports, and Foot Locker is now part of the group."),
    "The Gym Group": ("The Gym Group (gym count)", "Gyms", "GYM, London Stock Exchange", "gyms open", "Half-year and full-year results, and trading updates", "Only 7 testable periods, and it opens only about 3 gyms a period."),
    "Sprouts Farmers Market": ("Sprouts Farmers Market (store count)", "Grocery retail", "SFM, Nasdaq", "stores", "Quarterly earnings release", "Beat the simple forecast in only 8 of 15 quarters."),
    "Applebee's": ("Dine Brands (Applebee's restaurant count)", "Casual dining", "DIN, NYSE", "Applebee's restaurants", "Quarterly earnings release", "From 2026 Dine reports only totals including international, which breaks the US series."),
    "IHOP": ("Dine Brands (IHOP restaurant count)", "Casual dining", "DIN, NYSE", "IHOP restaurants", "Quarterly earnings release", "The store-finder count jumped in 2024, and from 2026 Dine reports only totals including international."),
    "Wendy's (US)": ("Wendy's (US restaurant count)", "Quick-service restaurants", "WEN, Nasdaq", "US restaurants", "Quarterly earnings release or filing", "The store finder includes US territories and, from 2026, international restaurants, so its level runs 7% high and then jumps."),
    "Noodles & Company": ("Noodles & Company (restaurant count)", "Fast-casual restaurants", "NDLS, Nasdaq", "system restaurants", "Quarterly earnings release", "Beat the simple forecast in 7 of 15 quarters, though its average miss was lower."),
    "Cheesecake Factory (brand)": ("The Cheesecake Factory (restaurant count)", "Casual dining", "CAKE, Nasdaq", "company-owned Cheesecake Factory restaurants", "Quarterly earnings release", "It opens about one restaurant a quarter."),
    "TJX": ("TJX Companies (store count)", "Off-price clothing retail", "TJX, NYSE", "stores, all banners", "Quarterly earnings release", "The store finder added a whole region in late 2024, and its quarterly changes did not track reported openings."),
    "Valvoline": ("Valvoline (store count)", "Car services", "VVV, NYSE", "system-wide stores", "Quarterly earnings release", "The store finder sits 7.5% below the reported count, and the Breeze Autocare purchase added 200 stores at once."),
    "O'Reilly Automotive": ("O'Reilly Automotive (store count)", "Auto parts retail", "ORLY, Nasdaq", "stores", "Quarterly earnings release", "Beat the simple forecast in only 4 of 8 quarters."),
    "Warby Parker": ("Warby Parker (store count)", "Eyewear retail", "WRBY, NYSE", "retail stores", "Quarterly earnings release", "Beat the simple forecast in only 4 of 8 quarters; Target shop-in-shops may be counted from 2025."),
    "Public Storage": ("Public Storage (facility count)", "Self-storage", "PSA, NYSE", "self-storage facilities", "Quarterly filing", "Acquisitions add facilities in blocks, and the store finder includes managed sites the company does not own."),
    "Biedronka (Jeronimo Martins)": ("Jeronimo Martins (Biedronka store count)", "Grocery retail", "JMT, Euronext Lisbon", "Biedronka stores in Poland", "Quarterly results", "Beat the simple forecast in only 5 of 10 quarters; several reported values come from press coverage."),
    "Pepco (brand)": ("Pepco Group (Pepco store count)", "Discount retail", "PCO, Warsaw Stock Exchange", "Pepco brand stores", "Quarterly trading update", "The store finder's quarterly changes did not track reported openings (4 of 9), and Austria was dropped from the count in 2024."),
    "IHG": ("IHG Hotels & Resorts (hotel count)", "Hotels", "IHG, London Stock Exchange and NYSE", "hotels open", "Quarterly trading update or half-year results", "The store-finder count broke repeatedly; it beat the simple forecast in 1 of 6 periods."),
    "Grocery Outlet": ("Grocery Outlet (store count)", "Grocery retail", "GO, Nasdaq", "stores", "Quarterly earnings release", "Only 4 testable quarters; an acquisition and a closure programme broke the series."),
    "Domino's Pizza Group (UK)": ("Domino's Pizza Group (store count)", "Pizza delivery", "DOM, London Stock Exchange", "UK and Ireland stores", "Trading updates, which give the count as at the release day", "The company gives its own count on the day it reports, so there is no lead."),
}

# tests that apply to rows already in ideas.csv: test name -> exact company name in ideas.csv
EXISTING = {
    "Advance Auto Parts": "Advance Auto Parts",
    "Floor & Decor": "Floor & Decor",
    "J D Wetherspoon": "J D Wetherspoon",
}

# tested but no row added
NOT_ADDED = {
    "Sleep Number": "tested (5 of 7) but its assets were sold to Sleep Country Canada on 31 Jul 2026 and the shares delisted",
    "Mister Car Wash": "tested (3 of 6) but taken private by Leonard Green on 19 May 2026",
    "Abercrombie & Fitch (brand)": "not testable: only 1 quarter in step; the store finder seems to count franchise stores the company leaves out",
    "Dave & Buster's (brand)": "not testable: only 3 quarters with a brand-level reported count",
}


def load():
    summary = {r["company"]: r for r in csv.DictReader(open(D / "summary.csv", encoding="utf-8"))}
    latest = {}
    for f in sorted(D.glob("reported_*.csv")):
        for r in csv.DictReader(open(f, encoding="utf-8")):
            if r["reported_count"] and (r["company"] not in latest or r["period_end"] > latest[r["company"]][0]):
                latest[r["company"]] = (r["period_end"], r["reported_count"], f.name)
    return summary, latest


def stats(summary, name):
    s = summary[name]
    w, n = (int(x) for x in s["finder_beats_naive"].split(" of "))  # "wins of tested"
    return dict(n=n, w=w, ef=float(s["mean_abs_error_finder"]), en=float(s["mean_abs_error_naive"]),
                lead=float(s["median_lead_days"]), instep=int(s["periods_in_step"]),
                ratio=float(s["median_level_ratio"]))


def result_line(st, prefix):
    v = verdict(st["n"], st["w"], st["ef"], st["en"], st["lead"])
    return (prefix + f"{v} (round 2). Beat the simple forecast in {st['w']} of {st['n']} quarters; average miss "
            f"{st['ef']:g} locations against {st['en']:g} for the simple forecast; store-finder level {st['ratio']:.0%} "
            f"of reported; known about {st['lead']:.0f} days before the company reports.")


def apply_round2(test_result, new_rows, store_row, prefix):
    summary, latest = load()
    for name, (row, ind, tick, unit, rel, pit) in ROUND2.items():
        st = stats(summary, name)
        pe, cnt, fname = latest[name]
        lead_txt = f"About {st['lead']:.0f}" if st["lead"] >= 7 else "About 0: the company publishes within days"
        new_rows.append(store_row(
            ind, row, tick, f"{int(float(cnt)):,} {unit} at {pe}",
            f"{rel}, a median of {st['lead']:.0f} days after period end.",
            lead_txt, f"{st['instep']} in step (tested)", pit,
            (band(st["lead"], [7, 21, 41, 71]), 5, band(st["instep"], [4, 8, 16, 32]), 4, 4),
            f"https://github.com/alltheplaces/alltheplaces ; see studies/store_counts/data/{fname} for the company sources"))
        test_result[row] = result_line(st, prefix)
    for name, row in EXISTING.items():
        extra = "" if row == "Advance Auto Parts" else " This tests the store count only, not the sales figure."
        test_result[row] = result_line(stats(summary, name), prefix) + extra
