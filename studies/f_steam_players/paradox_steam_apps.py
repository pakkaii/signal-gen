"""Looks up Paradox Interactive's main games on the Steam store (no key, no account) and writes
reported/paradox_games.csv: title, Steam app id, release date as the store shows it, free or paid,
developer, publisher, number of DLC listed.

Run:  .venv/Scripts/python -I -X utf8 studies/f_steam_players/paradox_steam_apps.py

Uses the store's public JSON pages (/api/storesearch and /api/appdetails); robots.txt of
store.steampowered.com does not disallow /api/. One request at a time, 6 seconds apart, at most
two requests per game; answers are saved under data/paradox/steam/ and not fetched twice.
DLC release dates are NOT looked up here (several hundred requests); they come from the company's
own press-release list instead (paradox_get_press_list.py).
"""
import csv, json, pathlib, time, urllib.parse, urllib.request

HERE = pathlib.Path(__file__).resolve().parent
RAW = HERE / "data" / "paradox" / "steam"
RAW.mkdir(parents=True, exist_ok=True)
UA = {"User-Agent": "research-script/1.0"}
PAUSE = 6

TITLES = ["Europa Universalis IV", "Europa Universalis V", "Crusader Kings II", "Crusader Kings III",
          "Hearts of Iron IV", "Stellaris", "Cities: Skylines", "Cities: Skylines II", "Victoria 3",
          "Age of Wonders 4", "Age of Wonders: Planetfall", "Imperator: Rome", "Surviving Mars",
          "Surviving Mars: Relaunched", "Surviving the Aftermath", "Prison Architect", "BATTLETECH",
          "Tyranny", "Pillars of Eternity", "Steel Division: Normandy 44", "Empire of Sin", "Millennia",
          "The Lamplighters League", "Star Trek: Infinite", "Vampire: The Masquerade - Bloodlines 2",
          "FOUNDRY", "Mechabellum", "Across the Obelisk", "Transport Fever 3", "Magicka 2", "Victoria II",
          "Stellaris Nexus"]


def norm(s):
    return "".join(c for c in s.lower() if c.isalnum())


def get(name, url):
    f = RAW / name
    if not f.exists():
        req = urllib.request.Request(url, headers=UA)
        with urllib.request.urlopen(req, timeout=60) as r:
            f.write_bytes(r.read())
        time.sleep(PAUSE)
    return json.loads(f.read_text(encoding="utf8"))


rows = []
for t in TITLES:
    s = get("search_%s.json" % norm(t), "https://store.steampowered.com/api/storesearch/?term=%s&l=english&cc=us"
            % urllib.parse.quote(t))
    hit = None
    for it in s.get("items", []):
        if norm(it.get("name", "")) == norm(t):
            hit = it
            break
    if not hit:
        rows.append([t, "", "", "", "", "", "", "no exact match in store search: " +
                     "; ".join(i.get("name", "") for i in s.get("items", [])[:4])])
        print("NO MATCH", t)
        continue
    d = get("app_%s.json" % hit["id"], "https://store.steampowered.com/api/appdetails?appids=%s&cc=us&l=english" % hit["id"])
    d = d.get(str(hit["id"]), {})
    d = d.get("data") if d.get("success") else None
    if not d:
        rows.append([t, hit["id"], "", "", "", "", "", "appdetails gave no data"])
        continue
    rd = d.get("release_date", {})
    rows.append([d.get("name"), hit["id"], rd.get("date", ""), "coming soon" if rd.get("coming_soon") else "released",
                 "free to play" if d.get("is_free") else "paid", "; ".join(d.get("developers", [])),
                 "; ".join(d.get("publishers", [])), "DLC listed: %d" % len(d.get("dlc", []))])
    print(rows[-1])

out = HERE / "reported" / "paradox_games.csv"
with open(out, "w", newline="", encoding="utf8") as f:
    w = csv.writer(f)
    w.writerow(["title", "steam_appid", "store_release_date", "status", "business_model", "developers", "publishers", "note"])
    w.writerows(rows)
print("wrote", out)
