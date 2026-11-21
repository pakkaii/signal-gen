"""Alternative and tourism data for the pooled Macau test (called from get_data.py).

wiki  Wikimedia pageviews REST API (free, CC0 data): monthly views by people (agent=user) of
      each property's article in English and Chinese, July 2015 on. Titles in WIKI below;
      old and new names of a renamed property are both fetched and summed.
hk    Hong Kong Immigration Department "statistics on daily passenger traffic" (data.gov.hk
      open data, free re-use with attribution): daily arrivals and departures by control
      point, 2021 on.
dsec  Macau Statistics and Census Service (DSEC) time-series database (the JSON service
      behind https://www.dsec.gov.mo/ts/ ; government statistics, free to use with
      attribution): monthly visitor arrivals by checkpoint and by place, overnight
      visitors, hotel occupancy. Each value carries DSEC's last-update date.
"""
import json
import os
import time
import urllib.error
import urllib.parse
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data")
UA = {"User-Agent": "signal-generator-study/1.0 (python urllib)"}

WIKI = {
    "sands": {"en": ["The_Venetian_Macao", "The_Parisian_Macao", "The_Londoner_Macao", "Sands_Cotai_Central", "Sands_Macao"],
              "zh": ["澳門威尼斯人", "澳門巴黎人", "澳門倫敦人", "金沙城中心", "澳門金沙"]},
    "galaxy": {"en": ["Galaxy_Macau", "StarWorld_Macau", "StarWorld_Hotel", "Broadway_Macau"],
               "zh": ["澳門銀河", "星際酒店", "澳門百老匯"]},
    "melco": {"en": ["City_of_Dreams_(casino)", "City_of_Dreams_(Macau)", "Studio_City_(Macau)", "Altira_Macau"],
              "zh": ["新濠天地", "新濠影滙", "新濠鋒"]},
    "wynn": {"en": ["Wynn_Palace", "Wynn_Macau"], "zh": ["永利皇宮", "永利澳門"]},
    "mgm": {"en": ["MGM_Cotai", "MGM_Macau", "MGM_Grand_Macau"], "zh": ["美獅美高梅", "澳門美高梅"]},
    "sjm": {"en": ["Grand_Lisboa", "Grand_Lisboa_Palace", "Casino_Lisboa_(Macau)", "Hotel_Lisboa"],
            "zh": ["新葡京酒店", "上葡京綜合度假村", "上葡京", "葡京酒店", "葡京娛樂場"]},
}

DSEC_IDS = {
    14023: "arr_total", 14025: "arr_outer_harbour", 14027: "arr_taipa_ferry", 14029: "arr_border_gate",
    14469: "arr_hengqin", 66622: "arr_hzmb", 67469: "arr_qingmao", 14033: "arr_airport",
    57238: "arr_overnight", 14168: "arr_ivs", 13005: "hotel_occupancy", 13004: "hotel_rooms",
}


def get(url, data=None, headers=None):
    req = urllib.request.Request(url, data=data, headers={**UA, **(headers or {})})
    for attempt in range(4):
        try:
            with urllib.request.urlopen(req, timeout=120) as r:
                return r.read()
        except urllib.error.HTTPError as e:
            if e.code not in (429, 500, 502, 503, 504) or attempt == 3:
                raise
            time.sleep(5 * (attempt + 1))


def wiki():
    out = []
    for comp, langs in WIKI.items():
        for lang, titles in langs.items():
            for t in titles:
                url = (f"https://wikimedia.org/api/rest_v1/metrics/pageviews/per-article/{lang}.wikipedia/all-access/user/"
                       f"{urllib.parse.quote(t, safe='')}/monthly/2015070100/2026110100")
                try:
                    items = json.loads(get(url))["items"]
                except urllib.error.HTTPError as e:
                    print("wiki: no data", lang, t.encode("ascii", "replace").decode(), e.code)
                    items = []
                for it in items:
                    out.append({"company": comp, "lang": lang, "title": t, "month": it["timestamp"][:6], "views": it["views"]})
                time.sleep(0.2)
    json.dump(out, open(os.path.join(DATA, "wiki_views.json"), "w", encoding="utf-8"), ensure_ascii=False)
    print("wiki rows", len(out))


def hk():
    b = get("https://www.immd.gov.hk/opendata/eng/transport/immigration_clearance/statistics_on_daily_passenger_traffic.csv")
    open(os.path.join(DATA, "hk_daily_passenger_traffic.csv"), "wb").write(b)
    print("hk bytes", len(b))


def dsec():
    B = "https://www.dsec.gov.mo/TimeSeriesApi/App/"
    ids = dict(DSEC_IDS)
    # arrivals by place of travel document: find Chinese mainland and Hong Kong under 14040
    for k in json.loads(get(B + "Indicatorv3/14040"))["Value"]:
        if k["DescriptionEngl"] in ("Chinese mainland", "Hong Kong SAR"):
            ids[int(k["IndicatorID"])] = "arr_" + k["DescriptionEngl"].split()[0].lower().replace("chinese", "mainland").replace("hong", "hk")
    out = []
    idl = list(ids)
    for y0 in range(2013, 2027, 3):
        body = {"indicator_ids": idl, "language": "en-US", "types": ["VAL"] * len(idl), "dataPeriods": ["Monthly"],
                "fromYear": y0, "toYear": min(y0 + 2, 2026)}
        r = json.loads(get(B + "IndicatorValue/LatestSameEndPeriodv3", data=json.dumps(body).encode(),
                           headers={"Content-Type": "application/json"}))
        for v in r["Value"]:
            for d in v["dsecIndicatorData"]:
                out.append({"series": ids[v["indicatorId"]], "id": v["indicatorId"], "year": d["Year"], "month": d["PeriodID"],
                            "value": d["IndicatorValue"], "updated": d["LastUpdateDate"], "ref": d["ReferencePeriod"]})
        time.sleep(1)
    json.dump(out, open(os.path.join(DATA, "dsec_monthly.json"), "w"), indent=0)
    print("dsec rows", len(out), sorted(set(o["series"] for o in out)))


def main(what):
    if "wiki" in what:
        wiki()
    if "hk" in what:
        hk()
    if "dsec" in what:
        dsec()
