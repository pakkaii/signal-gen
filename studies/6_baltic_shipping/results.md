# Study 6: Can Baltic ship traffic flag a supply shortfall? (one-day test, Neste Porvoo)

## 1. Verdict

**Not supported, for Neste.** Tanker traffic at Neste's refinery port picks up every big shutdown clearly, but all three big drops since 2019 were planned maintenance that Neste had announced months earlier, so the traffic told you nothing new. One smaller dip (early 2023) matches a weaker quarter that Neste did not flag in advance; that is the only lead worth keeping.

## 2. What was tested

- Question: in which weeks since 2019 did tanker calls at Neste's Porvoo refinery port fall sharply compared with the same weeks of other years, and did Neste already announce those drops as planned maintenance?
- Port: PortWatch names it **Skoldvik** (port1015, Finland). It is the Kilpilahti/Porvoo harbour. The PortWatch ports list counts 1,134 vessels for it, and 1,089 of them are tankers.
- Period: weeks starting 7 Jan 2019 to 12 Oct 2026 (405 complete weeks). The last three weeks were dropped because PortWatch revises its most recent days.

## 3. Data used

| Source | Series | Dates | URL | In CSV? |
|---|---|---|---|---|
| IMF PortWatch, ports list | Finnish ports, names and ids | current | services9.arcgis.com/weJ1QsnbMYJlCHdG/arcgis/rest/services/PortWatch_ports_database/FeatureServer/0 | Yes, "IMF PortWatch" |
| IMF PortWatch, daily ports | `portcalls_tanker`, `import_tanker` (estimated tonnes) for port1015 | 1 Jan 2019 to 13 Nov 2026 | services9.arcgis.com/weJ1QsnbMYJlCHdG/arcgis/rest/services/Daily_Ports_Data/FeatureServer/0 | Yes, "IMF PortWatch" |
| Neste reports and releases | Porvoo utilisation, turnaround dates and announcements | 2020 to 2026 | neste.com/news (pages listed in section 5) | Outside source (company filings) |

No key was needed. Not used in this first pass: the Danish Maritime Authority AIS archive (files far too large for a one-day test), Digitraffic Marine and EMODnet.

## 4. Method

1. Downloaded every daily Skoldvik row (`get_data.py`).
2. Summed tanker calls per week, then into rolling 4-week totals.
3. Built a "normal" for each 4-week total from the same week (plus or minus 2) in every **other** year.
4. Flagged it as **unusual** when z was below -2 (z-score: how many standard deviations a number sits from normal).
5. Merged overlapping flags into "spells". Repeated for estimated tanker import tonnes (a rough proxy for incoming crude).
6. Re-ran using only 2019 and 2024 to 2026.
7. Checked Neste's reports for each spell, and when it first announced any maintenance.

## 5. Results

The port normally gets about 21 tanker calls a week (standard deviation 3.9).

**Unusual drops in tanker calls (4-week z below -2), all years:**

| Spell | Lowest 4-wk calls | Normal | Below normal | What Neste reported | Announced beforehand? |
|---|---|---|---|---|---|
| 9 Nov to 6 Dec 2020 | 77 | 88 | 12% | Nothing found | n/a (likely noise) |
| 29 Mar to 4 Jul 2021 | 47 | 84 | 44% | Porvoo major turnaround (planned maintenance shutdown), 12 weeks, started early April | **Yes**: delay to 2021 announced 23 Mar 2020; preparation news 31 Mar 2021 |
| 20 Feb to 2 Apr 2023 | 68 | 85 | 20% | Porvoo utilisation 81% in Q1 2023 (vs 91% in Q1 2024); Q1 2023 report gives no Porvoo reason | **No** announcement found |
| 16 Oct to 26 Nov 2023 | 76 | 88 | 13% | Q4 2023: "good operational performance", no Porvoo outage mentioned | n/a (likely noise) |
| 8 Apr to 9 Jun 2024 | 44 | 81 | 46% | 9-week major turnaround; Q2 2024 utilisation 34% (86%) | **Yes**: Neste news 14 Dec 2023, and outlook in the Feb 2024 results |
| 20 Jul to 18 Oct 2026 | 50 | 89 | 44% | 8-week turnaround; Q3 2026 utilisation 51% (91%) | **Yes**: "planned maintenance turnaround" in the 5 Feb 2026 results; dates (Aug to Oct) given 30 Jun 2026 |

34 of 402 windows were flagged (8.5%). Pure chance would give about 2.3%.

**Without 2020 to 2023:** only two spells remain, **11 Mar to 23 Jun 2024** (43% below normal) and **20 Jul to 18 Oct 2026** (45% below). Both were announced turnarounds. 22 of 194 windows were flagged.

**Estimated tanker import tonnes** show the same big three, with deeper falls (79% in 2021, 58 to 65% in 2024, 83 to 84% in 2026). They also flag mid-2020 (46% below, Jun to Aug), during the "critical maintenance only" works of April to June 2020 that Neste announced on 23 Mar 2020.

**Tanker calls per quarter** (from the script): Q2 2021 = 162, Q2 2024 = 186 and Q3 2026 = 215. In normal quarters it runs 250 to 320. Calls fall less than utilisation because products keep shipping from storage during a shutdown (Neste built stock ahead of the 2026 turnaround).

Neste sources (neste.com/news): 23 Mar 2020 delay release; 2021 Q1/H1 reports; 14 Dec 2023 turnaround notice; FY2023, Q1 and H1 2024 reports; FY2025 release; 30 Jun 2026 release; Q3 2026 report.

## 6. What this means for the company ideas

- **Neste**: skip as a traffic signal. The big drops are announced turnarounds, and the 2023 dip is too small to trade on.
- **Orlen**: build with caution. Not tested here. Its refineries likely show the same pattern (announced turnarounds); check Gdansk before building.
- **HHLA**: build with caution. Port-call counts at Hamburg measure its own business directly, but this test says nothing about that link.
- **UPM-Kymmene**: build with caution. Strikes and mill closures are less often announced in advance, so traffic could add more here than for a refinery. Untested.
- **DFDS**: skip for now. Ferry operators publish their own monthly traffic figures, so ship tracking adds little.
- **Tallink**: skip for now, for the same reason as DFDS.

## 7. Limits and next steps

- PortWatch comes from satellite ship tracking (AIS: the radio signal ships broadcast). Ships with tracking off are missed, and recent days get revised.
- "Normal" rests on only 7 other years, or 3 in the second run. That is why the second run's z-scores look extreme (down to -11).
- Neste gives Porvoo utilisation only for some quarters. None was found for Q4 2020 or Q4 2023.
- Not done: berth-level counts from the Danish AIS archive or Digitraffic. The unplanned 2-day Porvoo strike in Feb 2024 was not flagged.
- Next: run the same scripts on Gdansk (Orlen) and a UPM mill port, and find out what caused the early-2023 dip. No free key is needed.

Data: IMF PortWatch (attribution: PortWatch).
