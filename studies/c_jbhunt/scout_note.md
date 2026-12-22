# Scout 22 Dec 2026: J.B. Hunt, rail containers vs Intermodal loads

**Verdict: GO, priority 2.** The history can be tested by script within terms. Weeks after 31 Dec 2026 need owner hand downloads.

## 1. Figure
- **The figure:** J.B. Hunt Intermodal (JBI) **loads** per quarter, from the "Operating Statistics by Segment" table in the release. JBI revenue is a side figure only, because the fuel surcharge swings it.
- **Share of revenue:** JBI is 50% of segment revenue (Q3 2026).
- **History:** Quartr has every quarterly release from Q2 2014 to Q3 2026; loads are not in XBRL.
- **Figures seen** (Q3 2026 release only, 15 Oct 2026):
  - JBI loads 585,582 (539,907 a year earlier); nine-month loads 1,700,506 (1,586,889).
  - JBI revenue $1,827,621k ($1,520,377k); total revenue $3,676,807k ($3,052,897k).
  - Revenue per load $3,121 ($2,816).
  - Transcontinental loads +1%, Eastern loads +18%.

## 2. Sources
- **www.stb.gov EP 724 consolidated xlsx (main signal).**
  - robots allows all; US government, public domain: **allowed**.
  - Already on disk: `studies/c_rail_panel/data/ep724_consolidated_through_2026-12-16.xlsx`.
  - Weekly **Containers** and **Trailers** (Originated, Received, Total) for each Class I railroad: 508 weeks with no gaps, report dates 29 Mar 2017 to 16 Dec 2026.
  - The 16 Dec file had Last-Modified 17 Dec, so a week is posted about 6 days after it ends. That is one observation; the timing is assumed.
- **opendata.stb.gov (successor from 2027).** robots disallows `/api/` and `/explore/download`, so the owner downloads forward weeks by hand.
- **www.aar.org weekly releases (side source only).**
  - robots allows; terms are **unclear**. No terms page was found, and the privacy notice cites "our Privacy Notice or Terms".
  - Gives a national total with no domestic/international split. The owner rules before any script use.
- **www.bnsf.com.** robots says `Disallow: /`: **forbidden** for scripts. Its counts are in the STB file anyway.
- No free weekly domestic/international split (IANA: members only, unverified).

## 3. Lead
- JBHT reports about 15 days after quarter end (15 Oct, 15 Jul, 15 Apr 2026; 15 Jan 2026).
- The quarter's last week is posted about 7-8 days after quarter end, so the full-quarter lead is **about 7 days (assumed)**.
- Two of the three months are public about 6 weeks before the release.
- No early disclosure found in Quartr since mid-2025. Conference remarks are possible (unverified).

## 4. Booking
Pass. A load counts in the quarter it moves on rail.

## 5. Frozen form (no fitting)
- **Signal_q:** Containers **Originated**, summed over **BNSF + NS + CSX** (JBHT's rail partners: West/transcontinental and East), averaged per reported week.
  - Each week is dated by report date minus 5 days.
  - A quarter with fewer than 10 weeks is not scored.
- **Loads_q = Signal_q x (Loads_{q-4} / Signal_{q-4})**. This is the protocol's default for a seasonal ratio. The year-ago ratio absorbs JBHT's share and the mix of international boxes.
- **Forecast date:** the day the STB file with the last week ending on or before quarter end is posted. Also score with the last 1, 2 and 4 weeks left out.
- **Scorable quarters:** 2018Q2-2019Q4 and 2024Q1-2026Q3, which is **18 outside 2020-23**.
- **Side forms:** (a) last quarter's ratio, q-1; (b) BNSF Containers Originated alone.

## 6. Risks
- International boxes swing the container count (import surges), so the ratio may drift.
- JBHT's mix between East and West is shifting.
- This STB file was used in the rail panel test, though not against JBHT.
- Forward data needs hand downloads.
- The lead is short and assumed.

## Requests
- `scout1222_jbhunt_robots.py` (net.fetch, 10 s gap): robots.txt only, from www.aar.org, www.bnsf.com, www.up.com and opendata.stb.gov.
- WebFetch: aar.org rail-traffic index and privacy pages. Three WebSearch queries. Quartr: one company search, two document lists, one release read.
