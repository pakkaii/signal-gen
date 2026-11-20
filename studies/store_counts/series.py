"""Turns the weekly All The Places panel into one clean store-count series per listed company.

Scrapers get renamed (for example cava -> cava_us), so each company maps to a list of spider
names; for each run the largest count among them is used. Weeks where a scraper returned
nothing, or fell by more than 30% and recovered within three weeks, are treated as scraper
breaks and dropped, not read as closures.

Writes data/series_weekly.csv and data/series_quarter_end.csv, and prints a quality summary.
"""
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent

COMPANIES = {
    # company: (ticker, [spider names])
    "Dutch Bros": ("BROS", ["dutch_bros", "dutchbros"]),
    "Cava Group": ("CAVA", ["cava", "cava_us"]),
    "Five Below": ("FIVE", ["five_below", "five_below_us"]),
    "Wingstop (US)": ("WING", ["wingstop"]),
    "Shake Shack": ("SHAK", ["shake_shack"]),
    "Dino Polska": ("DNP", ["dino_pl"]),
    "Action (3i Group)": ("III", ["action"]),
    "Chipotle Mexican Grill": ("CMG", ["chipotle"]),
    "Starbucks (US)": ("SBUX", ["starbucks_us"]),
    "Dollar General": ("DG", ["dollar_general"]),
    "Dollar Tree (US)": ("DLTR", ["dollar_tree", "dollar_tree_us"]),
    "Planet Fitness": ("PLNT", ["planet_fitness", "planet_fitness_us"]),
    "Sweetgreen": ("SG", ["sweetgreen", "sweetgreen_us"]),
    "Floor & Decor": ("FND", ["floor_and_decor", "floor_and_decor_us"]),
    "Texas Roadhouse (brand)": ("TXRH", ["texas_roadhouse"]),
    "Portillo's": ("PTLO", ["portillos"]),
    "Ulta Beauty": ("ULTA", ["ulta-beauty", "ulta_beauty_us"]),
    "Burlington Stores": ("BURL", ["burlington_us"]),
    "Tractor Supply": ("TSCO", ["tractor_supply"]),
    "Academy Sports": ("ASO", ["academy", "academy_us"]),
    "Warby Parker": ("WRBY", ["warby_parker"]),
    "Casey's General Stores": ("CASY", ["caseys_general_store", "caseys_general_store_us"]),
    "Murphy USA": ("MUSA", ["murphy_usa", "murphy_usa_us"]),
    "Zabka (Poland)": ("ZAB", ["zabka_pl"]),
    "Advance Auto Parts": ("AAP", ["advance_auto_parts_us"]),
    "O'Reilly Automotive": ("ORLY", ["oreilly", "oreilly_auto"]),
    "EVgo": ("EVGO", ["evgo", "evgo_us"]),
    "Fastned": ("FAST", ["fastned"]),
    "Lululemon": ("LULU", ["lululemon", "lululemon_ca_us"]),
    "Abercrombie & Fitch (brand)": ("ANF", ["abercrombie_and_fitch"]),
    "Bath & Body Works (US)": ("BBWI", ["bath_and_body_works_us"]),
    "Macy's (brand)": ("M", ["macys"]),
    "Krispy Kreme (US)": ("DNUT", ["krispy_kreme", "krispy_kreme_us"]),
    "Pop Mart": ("9992", ["pop_mart"]),
    "Greggs": ("GRG", ["greggs", "greggs_gb"]),
    # round 2 (added 20 Nov 2026)
    "Papa John's": ("PZZA", ["papa_johns"]),
    "Domino's (US)": ("DPZ", ["dominos_pizza_us"]),
    "Wendy's (US)": ("WEN", ["wendys"]),
    "Noodles & Company": ("NDLS", ["noodles_and_company", "noodles_and_company_us"]),
    "Applebee's": ("DIN", ["applebees"]),
    "IHOP": ("DIN", ["ihop"]),
    "Chili's": ("EAT", ["chilis"]),
    "Outback Steakhouse": ("BLMN", ["outback_steakhouse", "outbacksteakhouse"]),
    "El Pollo Loco": ("LOCO", ["el_pollo_loco"]),
    "Dave & Buster's (brand)": ("PLAY", ["dave_and_busters"]),
    "Firehouse Subs": ("QSR", ["firehouse_subs"]),
    "Cheesecake Factory (brand)": ("CAKE", ["the_cheesecake_factory"]),
    "Petco": ("WOOF", ["petco"]),
    "Natural Grocers": ("NGVC", ["natural_grocers_us"]),
    "Ross Dress for Less": ("ROST", ["ross_dress_for_less_us"]),
    "TJX": ("TJX", ["tjx"]),
    "Dick's Sporting Goods": ("DKS", ["dicks_sporting_goods"]),
    "Sprouts Farmers Market": ("SFM", ["sprouts_farmer_market", "sprouts_farmers_market"]),
    "Grocery Outlet": ("GO", ["grocery_outlet_us"]),
    "Leslie's": ("LESL", ["leslies_poolmart", "leslies_poolmart_us"]),
    "Sleep Number": ("SNBR", ["sleep_number_us"]),
    "Valvoline": ("VVV", ["valvoline_instant_oil_change", "valvoline_us"]),
    "Mister Car Wash": ("MCW", ["mister_car_wash", "mistercarwash"]),
    "Public Storage": ("PSA", ["public_storage_us"]),
    "IHG": ("IHG", ["ihg_hotels"]),
    "Accor": ("AC", ["accor"]),
    "Dollarama": ("DOL", ["dollarama"]),
    "Pepco (brand)": ("PCO", ["pepco"]),
    "Biedronka (Jeronimo Martins)": ("JMT", ["biedronka_pl"]),
    "Domino's Pizza Group (UK)": ("DOM", ["dominos_pizza_gb"]),
    "Lovisa": ("LOV", ["lovisa"]),
    "McDonald's Japan": ("2702", ["mcdonalds_jp"]),
    "B&M (UK)": ("BME", ["b_and_m", "b_and_m_gb"]),
    "The Gym Group": ("GYM", ["the_gym_group_gb"]),
    "J D Wetherspoon": ("JDW", ["j_d_wetherspoon"]),
    "Warby Parker ": ("WRBY", []),
}
COMPANIES.pop("Warby Parker ")

p = pd.read_csv(HERE / "data" / "panel.csv", parse_dates=["run_date"])
runs = pd.Index(sorted(p.run_date.unique()), name="run_date")

weekly = {}
quality = []
for name, (ticker, spiders) in COMPANIES.items():
    s = (p[p.spider.isin(spiders)].groupby("run_date").features.max()
         .reindex(runs).astype(float))
    raw_present = s.notna() & (s > 0)
    s[s <= 0] = float("nan")
    # drop one-to-three-week dips of more than 30% that recover
    med = s.rolling(9, center=True, min_periods=3).median()
    dips = s < 0.7 * med
    s[dips] = float("nan")
    weekly[name] = s
    first = s.first_valid_index()
    span = s.loc[first:] if first is not None else s.iloc[0:0]
    quality.append({
        "company": name, "ticker": ticker, "spiders": "+".join(spiders),
        "first_run": first.date() if first is not None else None,
        "runs_since_first": len(span), "usable_runs": int(span.notna().sum()),
        "dips_dropped": int(dips.sum()),
        "latest_count": int(s.dropna().iloc[-1]) if s.notna().any() else None,
    })

w = pd.DataFrame(weekly)
w.to_csv(HERE / "data" / "series_weekly.csv")

# quarter-end value: last usable run within 21 days before each calendar quarter end
qe = pd.date_range("2021-12-31", "2026-09-30", freq="QE")
rows = []
for d in qe:
    window = w.loc[(w.index <= d) & (w.index > d - pd.Timedelta(days=21))]
    rows.append(window.ffill().iloc[-1] if len(window) else pd.Series(index=w.columns, dtype=float))
q = pd.DataFrame(rows, index=qe)
q.index.name = "quarter_end"
q.to_csv(HERE / "data" / "series_quarter_end.csv")

qual = pd.DataFrame(quality)
qual["quarters_with_value"] = [int(q[c].notna().sum()) for c in qual.company]
pd.set_option("display.width", 200)
print(qual.to_string(index=False))
