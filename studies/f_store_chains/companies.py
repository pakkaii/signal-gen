"""The panel for the store-and-restaurant-chain deep test: one row per listed company.

ticker: (name, type, store-count columns in studies/store_counts/data/series_weekly.csv,
         Wikipedia article titles (views are summed), main web domain, Census category, first period used)

Census categories are the "advance" monthly retail kinds of business (MARTS):
  441 motor vehicles and parts, 442 furniture, 444 building materials and garden,
  445 food and beverage stores, 446 health and personal care, 447 gasoline stations,
  448 clothing, 451 sporting goods and hobby, 452 general merchandise,
  453 miscellaneous store retailers, 722 food services and drinking places (restaurants).
"""

COMPANIES = {
    # ---- retail
    "ROST": ("Ross Stores", "retail", ["Ross Dress for Less"], ["Ross_Stores"], "rossstores.com", "448", None),
    "BURL": ("Burlington Stores", "retail", ["Burlington Stores"], ["Burlington_(department_store)", "Burlington_Coat_Factory"], "burlington.com", "448", None),
    "TJX": ("TJX", "retail", ["TJX"], ["TJX_Companies", "TJ_Maxx"], "tjx.com", "448", None),
    "ANF": ("Abercrombie & Fitch", "retail", ["Abercrombie & Fitch (brand)"], ["Abercrombie_&_Fitch"], "abercrombie.com", "448", None),
    "LULU": ("Lululemon", "retail", ["Lululemon"], ["Lululemon", "Lululemon_Athletica"], "lululemon.com", "448", None),
    "DG": ("Dollar General", "retail", ["Dollar General"], ["Dollar_General"], "dollargeneral.com", "452", None),
    "FIVE": ("Five Below", "retail", ["Five Below"], ["Five_Below"], "fivebelow.com", "452", None),
    "DLTR": ("Dollar Tree", "retail", ["Dollar Tree (US)"], ["Dollar_Tree"], "dollartree.com", "452", None),
    "M": ("Macy's", "retail", ["Macy's (brand)"], ["Macy's"], "macys.com", "452", None),
    "ULTA": ("Ulta Beauty", "retail", ["Ulta Beauty"], ["Ulta_Beauty"], "ulta.com", "446", None),
    # Bath & Body Works was L Brands (with Victoria's Secret) until August 2021: earlier quarters are another business
    "BBWI": ("Bath & Body Works", "retail", ["Bath & Body Works (US)"], ["Bath_&_Body_Works"], "bathandbodyworks.com", "446", "2021-08-01"),
    "WRBY": ("Warby Parker", "retail", ["Warby Parker"], ["Warby_Parker"], "warbyparker.com", "446", None),
    "DKS": ("Dick's Sporting Goods", "retail", ["Dick's Sporting Goods"], ["Dick's_Sporting_Goods"], "dickssportinggoods.com", "451", None),
    "ASO": ("Academy Sports", "retail", ["Academy Sports"], ["Academy_Sports_+_Outdoors"], "academy.com", "451", None),
    "ORLY": ("O'Reilly Automotive", "retail", ["O'Reilly Automotive"], ["O'Reilly_Auto_Parts"], "oreillyauto.com", "441", None),
    "AAP": ("Advance Auto Parts", "retail", ["Advance Auto Parts"], ["Advance_Auto_Parts"], "advanceautoparts.com", "441", None),
    "VVV": ("Valvoline", "retail", ["Valvoline"], ["Valvoline"], "valvoline.com", "441", None),
    "MCW": ("Mister Car Wash", "retail", ["Mister Car Wash"], ["Mister_Car_Wash"], "mistercarwash.com", "441", None),
    "FND": ("Floor & Decor", "retail", ["Floor & Decor"], ["Floor_&_Decor"], "flooranddecor.com", "444", None),
    "TSCO": ("Tractor Supply", "retail", ["Tractor Supply"], ["Tractor_Supply_Company"], "tractorsupply.com", "444", None),
    "SFM": ("Sprouts Farmers Market", "retail", ["Sprouts Farmers Market"], ["Sprouts_Farmers_Market"], "sprouts.com", "445", None),
    "GO": ("Grocery Outlet", "retail", ["Grocery Outlet"], ["Grocery_Outlet"], "groceryoutlet.com", "445", None),
    "NGVC": ("Natural Grocers", "retail", ["Natural Grocers"], ["Natural_Grocers"], "naturalgrocers.com", "445", None),
    "LESL": ("Leslie's", "retail", ["Leslie's"], ["Leslie's_Poolmart", "Leslie's"], "lesliespool.com", "453", None),
    "WOOF": ("Petco", "retail", ["Petco"], ["Petco"], "petco.com", "453", None),
    "SNBR": ("Sleep Number", "retail", ["Sleep Number"], ["Sleep_Number"], "sleepnumber.com", "442", None),
    "MUSA": ("Murphy USA", "fuel", ["Murphy USA"], ["Murphy_USA"], "murphyusa.com", "447", None),
    "CASY": ("Casey's General Stores", "fuel", ["Casey's General Stores"], ["Casey's", "Casey's_General_Stores"], "caseys.com", "447", None),
    # ---- restaurants
    "CMG": ("Chipotle", "restaurant", ["Chipotle Mexican Grill"], ["Chipotle_Mexican_Grill"], "chipotle.com", "722", None),
    "SHAK": ("Shake Shack", "restaurant", ["Shake Shack"], ["Shake_Shack"], "shakeshack.com", "722", None),
    "SG": ("Sweetgreen", "restaurant", ["Sweetgreen"], ["Sweetgreen"], "sweetgreen.com", "722", None),
    "WING": ("Wingstop", "restaurant", ["Wingstop (US)"], ["Wingstop"], "wingstop.com", "722", None),
    "BROS": ("Dutch Bros", "restaurant", ["Dutch Bros"], ["Dutch_Bros"], "dutchbros.com", "722", None),
    "CAVA": ("Cava", "restaurant", ["Cava Group"], ["Cava_Group", "Cava_(restaurant)"], "cava.com", "722", None),
    "PTLO": ("Portillo's", "restaurant", ["Portillo's"], ["Portillo's_Restaurants", "Portillo's"], "portillos.com", "722", None),
    "NDLS": ("Noodles & Company", "restaurant", ["Noodles & Company"], ["Noodles_&_Company"], "noodles.com", "722", None),
    "LOCO": ("El Pollo Loco", "restaurant", ["El Pollo Loco"], ["El_Pollo_Loco"], "elpolloloco.com", "722", None),
    "CAKE": ("Cheesecake Factory", "restaurant", ["Cheesecake Factory (brand)"], ["The_Cheesecake_Factory"], "thecheesecakefactory.com", "722", None),
    "EAT": ("Brinker (Chili's)", "restaurant", ["Chili's"], ["Chili's"], "chilis.com", "722", None),
    "DIN": ("Dine Brands (Applebee's, IHOP)", "restaurant", ["Applebee's", "IHOP"], ["Applebee's", "IHOP"], "applebees.com", "722", None),
    "PZZA": ("Papa John's", "restaurant", ["Papa John's"], ["Papa_John's", "Papa_Johns", "Papa_John's_Pizza"], "papajohns.com", "722", None),
    "DPZ": ("Domino's", "restaurant", ["Domino's (US)"], ["Domino's", "Domino's_Pizza"], "dominos.com", "722", None),
    "WEN": ("Wendy's", "restaurant", ["Wendy's (US)"], ["Wendy's"], "wendys.com", "722", None),
    "BLMN": ("Bloomin' Brands (Outback)", "restaurant", ["Outback Steakhouse"], ["Outback_Steakhouse"], "outback.com", "722", None),
    "PLAY": ("Dave & Buster's", "restaurant", ["Dave & Buster's (brand)"], ["Dave_&_Buster's"], "daveandbusters.com", "722", None),
    "SBUX": ("Starbucks", "restaurant", ["Starbucks (US)"], ["Starbucks"], "starbucks.com", "722", None),
    "TXRH": ("Texas Roadhouse", "restaurant", ["Texas Roadhouse (brand)"], ["Texas_Roadhouse"], "texasroadhouse.com", "722", None),
    "DNUT": ("Krispy Kreme", "restaurant", ["Krispy Kreme (US)"], ["Krispy_Kreme"], "krispykreme.com", "722", None),
}

# In the store-count list but left out, with the reason (also in deep_results.md)
DROPPED = {
    "Planet Fitness": "a gym chain: its revenue is membership fees and no Census retail category matches",
    "EVgo": "a charging network, not a store or restaurant chain",
    "Public Storage": "a property company; revenue is rent",
    "Firehouse Subs": "a small part of Restaurant Brands International, a Canadian company",
    "non-US chains (Dino Polska, Action/3i, Zabka, Greggs, Fastned, Pop Mart, IHG, Accor, Dollarama, Pepco, Biedronka, Domino's UK, Lovisa, McDonald's Japan, B&M, The Gym Group, Wetherspoon)":
        "do not file 10-Q/10-K with the SEC, so no uniform XBRL revenue",
}

CENSUS_NAMES = {"441": "motor vehicles and parts", "442": "furniture", "444": "building materials and garden",
                "445": "food and beverage stores", "446": "health and personal care", "447": "gasoline stations",
                "448": "clothing", "451": "sporting goods and hobby", "452": "general merchandise",
                "453": "miscellaneous store retailers", "722": "restaurants and bars"}
