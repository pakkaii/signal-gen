"""find_notices2.py: second and last round (names ending in s are statutory reports): finds the results notice of each quarter on the company's own host by its date-named file. First hit ends the group."""
from net import fetch
G = {"14Q2": "141027 141105 141104", "14Q4": "150424 150423 150501 150508", "15Q1": "150728 150727 150803 150724", "15Q3": "160126 160125 160122 160202", "15Q4": "160425 160422 160421", "17Q2": "171026 171025 171101 171024", "17Q4": "180424 180501 180502", "18Q4": "190423 190507 190508 190510", "19Q1": "190801 190726 190725", "19Q2": "191028 191101 191105 191025", "19Q3": "200128 200203 200127",
 "14Q2s": "141114 141113 141112", "15Q1s": "150812 150811 150810 150807", "15Q3s": "160212 160210 160209 160215", "17Q2s": "171114 171113 171110",
 "19Q1s": "190809 190813 190814 190808", "19Q2s": "191114 191113 191112", "19Q3s": "200214 200213 200212"}
for g, c in G.items():
    hit = ""
    for n in c.split():
        s, h, b = fetch(f"https://www.yamatokogyo.co.jp/yamato/pdf/{n}.pdf", head=True)
        if s in (403, 429, 503) or str(s).startswith("ERR"): print("STOP", s, flush=True); raise SystemExit
        if s == 200: hit = n; break
    print(g, hit or "none", flush=True)
