"""Looks up 11 bit studios' games on the Steam store (no key, no account) and writes
reported/11bit_games.csv: title, Steam app id, release date as the store shows it, price model,
developer, publisher, and the DLC list with each DLC's release date.

Run:  .venv/Scripts/python -I -X utf8 studies/f_steam_players/11bit_steam_apps.py

Uses the store's public JSON pages (store.steampowered.com/api/storesearch and /api/appdetails).
robots.txt of store.steampowered.com does not disallow /api/. One request at a time, 6 seconds apart;
answers are saved under data/11bit/steam/ and not fetched twice. Generic User-Agent, no personal details.
"""
import csv
import json
import pathlib
import time
import urllib.parse
import urllib.request

HERE = pathlib.Path(__file__).resolve().parent
RAW = HERE / "data" / "11bit" / "steam"
RAW.mkdir(parents=True, exist_ok=True)
UA = {"User-Agent": "research-script/1.0"}
PAUSE = 6

TITLES = ["Anomaly: Warzone Earth", "Anomaly 2", "Anomaly Korea", "Anomaly Defenders", "This War of Mine",
          "Frostpunk", "Frostpunk 2", "The Alters", "Frostpunk 1886", "SPACECOM", "Beat Cop", "Tower 57",
          "Moonlighter", "Children of Morta", "South of the Circle", "The Invincible", "The Thaumaturge",
          "INDIKA", "Creatures of Ava", "Moonlighter 2: The Endless Vault", "Death Howl", "Trainwatch",
          "Sleepwalker's Journey", "Vampire Survivors"]
SKIP = {"Vampire Survivors"}  # not an 11 bit title; left out


def get(name, url):
    f = RAW / name
    if not f.exists():
        req = urllib.request.Request(url, headers=UA)
        with urllib.request.urlopen(req, timeout=60) as r:
            f.write_bytes(r.read())
        time.sleep(PAUSE)
    return json.loads(f.read_text(encoding="utf8"))


def details(appid):
    d = get("app_%s.json" % appid, "https://store.steampowered.com/api/appdetails?appids=%s&cc=us&l=english" % appid)
    d = d.get(str(appid), {})
    return d.get("data") if d.get("success") else None


def main():
    rows = []
    for t in TITLES:
        if t in SKIP:
            continue
        key = "".join(c if c.isalnum() else "_" for c in t)
        s = get("search_%s.json" % key, "https://store.steampowered.com/api/storesearch/?term=%s&l=english&cc=us"
                % urllib.parse.quote(t))
        hit = None
        for it in s.get("items", []):
            if it.get("name", "").lower().replace("™", "").replace("®", "").strip() == t.lower():
                hit = it
                break
        if hit is None:
            rows.append([t, "", "", "", "", "", "", "not found by exact name; first hits: "
                         + "; ".join("%s (%s)" % (i.get("name"), i.get("id")) for i in s.get("items", [])[:4])])
            continue
        d = details(hit["id"])
        if not d:
            rows.append([t, hit["id"], "", "", "", "", "", "store gave no details"])
            continue
        model = "free to play" if d.get("is_free") else "paid"
        dlc = []
        for did in d.get("dlc", [])[:40]:
            dd = details(did)
            if dd:
                dlc.append("%s [%s] %s%s" % (dd.get("name"), did, dd.get("release_date", {}).get("date"),
                                             " free" if dd.get("is_free") else ""))
        rows.append([d.get("name"), hit["id"], d.get("release_date", {}).get("date"),
                     "coming soon" if d.get("release_date", {}).get("coming_soon") else "released", model,
                     "; ".join(d.get("developers", [])), "; ".join(d.get("publishers", [])), " | ".join(dlc)])
        print(rows[-1][:5], flush=True)
    out = HERE / "reported" / "11bit_games.csv"
    with open(out, "w", newline="", encoding="utf8") as fh:
        w = csv.writer(fh)
        w.writerow(["title", "steam_appid", "steam_release_date", "status", "business_model", "developer",
                    "publisher", "dlc_with_release_dates"])
        w.writerows(rows)
    print("wrote", out)


if __name__ == "__main__":
    main()
