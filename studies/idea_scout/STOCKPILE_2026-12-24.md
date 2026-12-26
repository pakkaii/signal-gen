# Idea stockpile from the swarm (24 December 2026)

**What this is.** 34 agents searched 18 areas for new ideas and then tried to knock each other's ideas down. Two more mixed the survivors and checked the mixes. They proposed 283 ideas. After removing 35 repeats of the same company and figure and 9 that failed, **239 are left: 37 strong, 120 fair, 82 weak.**

**These are ideas, not results.** Nothing was tested. The agents were told not to try forecasts on past quarters, so that a later test stays honest. Many facts rest on one agent's reading; each row says what was checked and what was not.

- Everything is in [stockpile_2026-12-24.csv](stockpile_2026-12-24.csv): signals with links, formula, lead, pitfall, and the checker's corrections. **Read the corrections first; they override the original entry.**
- All but one mix two or more signals; 150 mix four or more.
- They are not in `ideas.csv` yet. An idea moves there when it is tested.

## Test these first

Order chosen by hand: a company's own count, a price or tariff that is public, enough history, and data we are allowed to read.

| Order | Company and figure | Signals mixed | Lead, about | Main worry |
|---|---|---|---|---|
| 1 | **Guangzhou Automobile (GAC)**, quarterly revenue | Own monthly sales by brand + exports + its Honda and Toyota ventures' volumes | 15 to 22 days, 50 or more for June and December | Parts, trading and dealer revenue may not follow its own cars. Same shape as Geely, which passed |
| 2 | **China Longyuan Power**, quarterly revenue, with Datang Renewable as a separate sister test | Own monthly wind output + solar output + coal until 2024 | 15 to 20 days, longer for June and December | Selling prices for new wind and solar are now set by the market and falling |
| 3 | **Ipiranga (Ultrapar)** and **Vibra**, Brazilian fuel sellers, quarterly revenue | The regulator's monthly litres for each company x pump and producer prices, by product | 15 to 22 days | Company names must be matched year by year |
| 4 | **Humana**, US health insurer, quarterly premiums | Medicare's monthly member count by plan x last quarter's premium x official rate change | 45 days | Members barely move after the first quarter, and Humana gives guidance |
| 5 | **Chow Tai Fook**, jeweller, half-year revenue | Own retail sales growth + shops opened and closed + gold price + yuan | 27 to 50 days | Almost half of mainland revenue is wholesale to franchisees |
| 6 | **Transport International (KMB buses)**, half-year fares | Government's monthly passengers by operator x approved fare change | 4 weeks for July to December; June arrives too late | Revenue barely moves unless fares change |
| 7 | **TravelSky**, airline booking systems, half-year revenue | Own monthly bookings (found by the checker) x last fee per booking | 42 to 53 days | The revenue line was redefined; fees per booking drift down |
| 8 | **DRB-HICOM (Proton cars)**, quarterly revenue | Malaysia's car register, one row per car + bank lending + post | 45 days | Old quarterly revenue has to be collected |
| 9 | **Yamato**, Japanese parcels, quarterly delivery revenue | Own monthly parcels, three kinds x price rises | 24 to 34 days | Revenue is nearly flat, and the company forecasts parcels and price itself |
| 10 | **Renova**, Japanese renewable power, quarterly revenue | Own monthly power sold plant by plant x each plant's legal price | 15 to 20 days | It also publishes planned output, a rival to beat |

**Update, 25 December: eleven have been tried. TravelSky (8): caution, not usable without permission. COSCO SHIPPING Holdings (rank 23): worth building. Chow Tai Fook (6) and Humana (5): caution. Renova (11): not testable without permission. Guangzhou Automobile (rank 1): caution. China Longyuan Power (2): weak caution. Ipiranga (3): too few quarters, won 9 of 11. Vibra Energia (rank 4): too few quarters, won all 11 that count. Matsui Securities (12) and Endeavour Silver (15): not testable without the companies' permission.**

**Update, 26 December: nine more, twenty in all. Meridian Energy (18): worth building, almost all bookkeeping. Weichai Power (24), Getlink (31) and MTR (19): caution. Yamato (10), Porsche SE (17) and Legend Holdings (44): skip. Avanza (22) and PrairieSky (25): not testable without permission.** Numbers are ranks in the full list below.

**Update, 26 December, evening: three more, twenty-three in all.** Transport International (7), Airports of Thailand (14) and Deutsche Telekom (39): skip. In each, a plainer use of the same data did as well as our formula. A side version for the airports is under forward test.

**Later that evening:** Porsche SE, Legend, Transport International, Airports of Thailand and Deutsche Telekom moved from skip to caution, when the owner decided that a verdict judges the early data. See [the audit](../recheck_passes/findings/older_tests.md).

**Suggested first run, side by side: 1, 2 and 3.** For GAC, Longyuan and Datang I confirmed that the volume notices are on HKEXnews in both 2015 and 2026 (Datang's were quarterly in 2015). Chow Tai Fook's are there too.

## Things to know before choosing

- **Some are mostly bookkeeping.** Weichai (from KION), Misto (Acushnet), Deutsche Telekom (T-Mobile US), Legend (Lenovo), Lundberg, Grasim, Porsche SE, Zain and Fraser and Neave largely add up subsidiaries that report first. They may pass easily, but that shows correct adding-up more than foresight. The CSV marks them.
- **Fifteen of the strong and fair ideas need your ruling or the owner's permission.** Two were changed after my own check: **Euronext's** terms ban scripts without written permission, and the **Japan Exchange** site bans collecting data for commercial use and asks visitors to avoid heavy automated retrieval.
- **"Check first" usually means** the site's terms are unread or the reports from 2015 to 2019 have not been found.
- **Seven sites refused our script** and bear on nine ideas still on the list; those rows say so. None was worked around.

## All 157 strong and fair ideas

"Signals" is the number mixed. "Ready" means no open question on access or history was found.

| Rank | Company | Country | Figure | Signals | Rating | Status |
|---|---|---|---|---|---|---|
| 1 | Guangzhou Automobile Group | China | Quarterly group revenue under Chinese accounting | 4 | strong | ready |
| 2 | China Longyuan Power | China | Quarterly revenue | 3 | strong | check first |
| 3 | Ultrapar Participacoes | Brazil | Ipiranga segment quarterly net revenue | 3 | strong | ready |
| 4 | Vibra Energia | Brazil | Quarterly adjusted net revenue | 3 | strong | ready |
| 5 | Humana | United States | Quarterly insurance premiums, or insurance segment revenue | 5 | strong | ready |
| 6 | Chow Tai Fook Jewellery | Hong Kong and China | Half-year group revenue | 4 | strong | ready |
| 7 | Transport International Holdings | Hong Kong | Half-year fare revenue of KMB | 3 | strong | check first |
| 8 | TravelSky Technology | China | Half-year aviation information platform revenue | 4 | fair | check first |
| 9 | DRB-HICOM | Malaysia | Quarterly group revenue | 3 | strong | check first |
| 10 | Yamato Holdings | Japan | Quarterly parcel | 4 | strong | check first |
| 11 | Renova | Japan | Quarterly group revenue | 4 | strong | check first |
| 12 | Matsui Securities | Japan | Quarterly operating revenue, mainly brokerage commissions and margin-loan interest, a total | 4 | strong | check first |
| 13 | Piraeus Port Authority | Greece | Concession revenue from Piers II and III | 3 | strong | check first |
| 14 | Airports of Thailand | Thailand | Quarterly passenger service charge revenue, then total aeronautical revenue | 3 | strong | check first |
| 15 | Endeavour Silver | Canada listing; Mexico and Peru | Quarterly revenue | 4 | strong | check first |
| 16 | PRIO | Brazil | Quarterly net revenue in US dollars | 3 | strong | check first |
| 17 | Porsche Automobil Holding SE | Germany | Year-to-date and quarterly result from ongoing at-equity accounting, mostly Volkswagen | 4 | strong | ready |
| 18 | Meridian Energy | New Zealand | Half-year energy margin | 5 | strong | check first |
| 19 | MTR Corporation | Hong Kong | Half-year revenue of Hong Kong Transport Operations | 2 | strong | check first |
| 20 | North European Oil Royalty Trust | United States (royalties from Germany) | Quarterly royalty income, essentially all its income | 4 | strong | check first |
| 21 | Oil India | India | Consolidated quarterly revenue | 6 | strong | check first |
| 22 | Avanza Bank Holding | Sweden | Quarterly operating income | 6 | strong | check first |
| 23 | COSCO SHIPPING Holdings | China | Quarterly group revenue, about RMB 75.7bn in July to September 2026 | 4 | strong | check first |
| 24 | Weichai Power | China | Half-year group revenue | 4 | strong | check first |
| 25 | PrairieSky Royalty | Canada | Quarterly royalty production revenue | 5 | strong | check first |
| 26 | Hindustan Zinc | India | Quarterly revenue from zinc, lead and silver | 5 | strong | check first |
| 27 | Hutchison Port Holdings Trust | Hong Kong / Shenzhen (listed in Singapore) | Half-year revenue and other income | 3 | strong | check first |
| 28 | Enanta Pharmaceuticals | United States | Quarterly royalty revenue | 2 | strong | check first |
| 29 | Ironwood Pharmaceuticals | United States | Quarterly collaboration revenue from Linzess in the US. USD 129.9m of USD 133.0m total... | 2 | strong | check first |
| 30 | Kura Sushi | Japan, with the United States and Taiwan | Quarterly consolidated net sales | 4 | strong | check first |
| 31 | Getlink | France / United Kingdom | Quarterly Shuttle revenue | 5 | strong | check first |
| 32 | Misto Holdings | South Korea | Quarterly consolidated revenue | 4 | strong | check first |
| 33 | Grasim Industries | India | Quarterly consolidated revenue | 3 | strong | check first |
| 34 | COSCO SHIPPING Ports | Hong Kong and China | Quarterly group revenue in US dollars | 3 | strong | check first |
| 35 | Gedeon Richter | Hungary | Quarterly Vraylar royalty income in forints | 2 | strong | check first |
| 36 | Biogen | United States | Quarterly revenue from anti-CD20 programmes | 5 | strong | check first |
| 37 | Euronext | Netherlands (pan-European) | Quarterly revenue from cash equity trading and clearing | 6 | strong | needs ruling |
| 38 | Japan Exchange Group | Japan | Quarterly trading services revenue | 5 | strong | needs ruling |
| 39 | Deutsche Telekom | Germany | Quarterly net revenue of the United States segment in euros, then group net revenue | 4 | fair | ready |
| 40 | MBM Resources | Malaysia | Quarterly group revenue | 4 | fair | ready |
| 41 | Qinhuangdao Port | China (Hebei) | Quarterly or half-year group revenue | 2 | fair | ready |
| 42 | Q Technology | China | Half-year group revenue | 3 | fair | check first |
| 43 | McDonald's Holdings Japan | Japan | Quarterly consolidated revenue | 3 | fair | check first |
| 44 | Legend Holdings Corporation | China | Half-year and full-year group revenue | 3 | fair | check first |
| 45 | L E Lundbergföretagen | Sweden | Quarterly group 'net sales etc': SEK 6,310m in July to September 2026. Holmen was SEK 4,945m | 3 | fair | check first |
| 46 | Atalaya Mining | Spain | Quarterly revenue in euros | 4 | fair | check first |
| 47 | Caledonia Mining | Zimbabwe | Quarterly revenue | 3 | fair | check first |
| 48 | Korea Gas Corporation | South Korea | Quarterly consolidated revenue | 4 | fair | check first |
| 49 | Giełda Papierów Wartościowych w Warszawie | Poland | Quarterly group sales revenue | 5 | fair | check first |
| 50 | VeriSign | United States | Quarterly revenue, almost 100% from .com and .net fees | 3 | fair | check first |
| 51 | Alupar | Brazil | Quarterly 'remuneration plus monetary adjustment of the contract asset' line under... | 4 | fair | check first |
| 52 | Central Japan Railway | Japan | Quarterly Shinkansen transport revenue | 4 | fair | check first |
| 53 | Workman | Japan | Quarterly total operating revenue | 3 | fair | check first |
| 54 | HMM | South Korea | Quarterly revenue | 4 | fair | check first |
| 55 | Taesa | Brazil | Quarterly 'monetary restatement' revenue under IFRS | 4 | fair | check first |
| 56 | Petrobras | Brazil | Quarterly sales revenue in reais, forecast as a sum of parts | 5 | fair | check first |
| 57 | Fisher & Paykel Healthcare | New Zealand | Half-year operating revenue | 4 | fair | check first |
| 58 | Dave & Buster's Entertainment | United States | Quarterly total revenue, or comparable store sales | 4 | fair | check first |
| 59 | Constellation Brands | United States and Mexico | Quarterly beer net sales | 3 | fair | check first |
| 60 | Aeroporto Guglielmo Marconi di Bologna | Italy | Quarterly aviation revenue | 3 | fair | check first |
| 61 | DRB-HICOM Berhad | Malaysia | Quarterly revenue, best split into the automotive | 3 | fair | check first |
| 62 | Nordnet | Sweden | Quarterly operating income, and its two main parts | 5 | fair | check first |
| 63 | H&R Block | United States | January to March and April to June quarterly revenue | 4 | fair | ready |
| 64 | CGN New Energy Holdings | China and South Korea | Half-year group revenue in US dollars, built from parts | 4 | fair | check first |
| 65 | BAIC Motor | China | Half-year group revenue | 3 | fair | check first |
| 66 | China Resources Power | China | Half-year group turnover in Hong Kong dollars | 3 | fair | check first |
| 67 | SPARX Group | Japan | Quarterly base management fees, the largest part of operating revenue | 3 | fair | check first |
| 68 | Delta Electronics | Thailand | Quarterly sales | 3 | fair | check first |
| 69 | DPM Metals | Canada; mines in Bulgaria and Bosnia | Quarterly revenue from metal concentrate | 3 | fair | check first |
| 70 | Tharisa | South Africa | Half-year and full-year revenue | 4 | fair | check first |
| 71 | Compania Sud Americana de Vapores | Chile | Quarterly share of profit from associates | 3 | fair | check first |
| 72 | Diana Shipping | Greece (listed in the US) | Quarterly time charter revenue, about 100% of revenue | 4 | fair | check first |
| 73 | Inversiones La Construccion | Chile | Quarterly revenue of its health insurer Consalud | 4 | fair | check first |
| 74 | Seven & i Holdings | Japan and the United States | Quarterly operating revenue of the overseas convenience store segment | 5 | fair | check first |
| 75 | NZX | New Zealand | Half-year operating revenue | 5 | fair | check first |
| 76 | Tallinna Sadam | Estonia | Quarterly group revenue | 5 | fair | check first |
| 77 | Engro Fertilizers | Pakistan | Quarterly net sales in rupees | 4 | fair | check first |
| 78 | LegalZoom | United States | Quarterly transaction revenue | 4 | fair | check first |
| 79 | Bermaz Auto | Malaysia | Quarterly group revenue | 3 | fair | check first |
| 80 | China Datang Corporation Renewable Power | China | Quarterly revenue | 3 | fair | check first |
| 81 | Beijing Capital International Airport | China | Half-year aeronautical revenue | 3 | fair | check first |
| 82 | Korea Zinc | South Korea | Quarterly parent-only revenue | 5 | fair | check first |
| 83 | Wheaton Precious Metals | Canada | Quarterly revenue | 7 | fair | check first |
| 84 | RattanIndia Power | India | Quarterly revenue from operations | 3 | fair | check first |
| 85 | Amerigo Resources | Canada listing; Chile | Quarterly revenue, mostly copper with some molybdenum | 3 | fair | check first |
| 86 | Attock Petroleum | Pakistan | Quarterly net sales | 3 | fair | check first |
| 87 | Vallibel Power Erathna | Sri Lanka | Quarterly revenue from three small river plants | 4 | fair | check first |
| 88 | Pesquera Exalmar | Peru | Quarterly sales of fishmeal and fish oil | 5 | fair | check first |
| 89 | KazTransOil | Kazakhstan | Consolidated revenue, year to date | 5 | fair | check first |
| 90 | Extendicare | Canada | Quarterly long-term care segment revenue | 5 | fair | check first |
| 91 | Toho | Japan | Quarterly operating revenue of the film segment | 2 | fair | check first |
| 92 | Anicom Holdings | Japan | Quarterly ordinary income, or better the insurance unit's earned premiums | 2 | fair | check first |
| 93 | EcoRodovias | Brazil | Quarterly toll revenue, the bulk of adjusted revenue of BRL 1,952.7m in July to September 2026 | 4 | fair | check first |
| 94 | CoinShares | Jersey / United States listing | Quarterly asset management fees | 4 | fair | check first |
| 95 | D'Ieteren Group | Belgium | Half-year sales of the Automotive segment | 3 | fair | check first |
| 96 | Jiangling Motors | China | Quarterly group revenue | 4 | fair | check first |
| 97 | KG Mobility | South Korea | Quarterly group revenue | 3 | fair | check first |
| 98 | General Motors | United States | Quarterly North American wholesale vehicle volume, then North American segment revenue | 4 | fair | check first |
| 99 | GT Capital Holdings | Philippines | Quarterly revenue of Toyota Motor Philippines, its consolidated car maker, then group... | 4 | fair | check first |
| 100 | Fraser and Neave | Singapore | Half-year and full-year group revenue | 3 | fair | check first |
| 101 | Shenzhen International Holdings | China | Half-year revenue of its toll road and environmental segment | 3 | fair | check first |
| 102 | China Suntien Green Energy | China (Hebei) | Quarterly or half-year group revenue | 3 | fair | check first |
| 103 | Osaka Titanium Technologies | Japan | Quarterly revenue | 4 | fair | check first |
| 104 | Unipres | Japan | Quarterly revenue, by region where reported | 5 | fair | check first |
| 105 | LCI Industries | United States | Quarterly RV manufacturer sales | 4 | fair | check first |
| 106 | Korea District Heating Corp | South Korea | Quarterly revenue | 4 | fair | check first |
| 107 | Transportadora de Gas del Norte | Argentina | Quarterly revenue from gas transport in constant pesos, close to all revenue | 4 | fair | check first |
| 108 | Star Energy Group | United Kingdom | Half-year revenue | 4 | fair | check first |
| 109 | Corporacion America Airports | Luxembourg-based; Argentina, Italy, Brazil, Uruguay, Ecuador, Armenia | Quarterly revenue excluding construction | 5 | fair | check first |
| 110 | TAV Airports | Turkey, with Kazakhstan, Georgia, North Macedonia, Tunisia, Croatia, Latvia and Saudi Arabia | Quarterly group revenue in euros | 5 | fair | check first |
| 111 | United Tractors | Indonesia | Quarterly net revenue as a sum of segments | 4 | fair | check first |
| 112 | NameSilo Technologies | Canada | Quarterly revenue | 4 | fair | check first |
| 113 | Aeon | Japan | Quarterly operating revenue | 9 | fair | check first |
| 114 | Hong Leong Industries | Malaysia | Quarterly group revenue | 2 | fair | check first |
| 115 | Yutong Bus | China | Quarterly group revenue | 4 | fair | check first |
| 116 | Türk Traktör | Turkey | Quarterly revenue | 4 | fair | check first |
| 117 | Zain Group | Kuwait | Quarterly group revenue | 4 | fair | check first |
| 118 | Patrick Industries | United States | Quarterly net sales as four parts | 5 | fair | check first |
| 119 | Yankuang Energy | China and Australia | Quarterly group revenue | 4 | fair | check first |
| 120 | Park24 | Japan | Quarterly mobility segment revenue, and group revenue as a sum of parts | 5 | fair | check first |
| 121 | Japan Post Holdings | Japan | Quarterly postal and domestic logistics segment revenue | 5 | fair | check first |
| 122 | Sapporo Holdings | Japan | Quarterly domestic alcohol revenue, including liquor tax | 4 | fair | check first |
| 123 | Yamaha Motor | Japan | Quarterly Marine segment revenue | 4 | fair | check first |
| 124 | Central Puerto | Argentina | Quarterly generation | 4 | fair | check first |
| 125 | Fortum | Finland | Quarterly achieved power price of the Generation segment | 4 | fair | check first |
| 126 | Celsia | Colombia | Quarterly generation and wholesale revenue | 5 | fair | check first |
| 127 | Conpet | Romania | Quarterly turnover | 3 | fair | check first |
| 128 | Groupe ADP | France | Aviation revenue in Paris | 4 | fair | check first |
| 129 | Saif Power | Pakistan | Quarterly turnover in rupees | 3 | fair | check first |
| 130 | Ennakl Automobiles | Tunisia | Quarterly revenue in the activity indicators | 3 | fair | check first |
| 131 | Kintetsu Group Holdings | Japan | Quarterly operating revenue | 6 | fair | check first |
| 132 | Transelectrica | Romania | Quarterly revenue from profit-allowed activities | 4 | fair | check first |
| 133 | Adani Ports and Special Economic Zone | India | Quarterly domestic ports revenue | 4 | fair | check first |
| 134 | Thai Beverage | Thailand and Vietnam | Beer segment revenue, and spirits segment revenue | 5 | fair | check first |
| 135 | Walmart | Mexico, Canada, China, India, Chile | Quarterly net sales of Walmart International | 4 | fair | check first |
| 136 | Cebu Air | Philippines | Quarterly passenger revenue | 4 | fair | check first |
| 137 | ZEAL Network | Germany | Quarterly lottery revenue | 4 | fair | check first |
| 138 | Bonheur | Norway | Quarterly group revenue | 5 | fair | check first |
| 139 | Honda Motor | Japan | Quarterly motorcycle segment revenue | 5 | fair | check first |
| 140 | AEON | Japan | Quarterly operating revenue of the general merchandise store segment, and of the... | 4 | fair | check first |
| 141 | E-Mart | South Korea | Quarterly consolidated net sales | 3 | fair | check first |
| 142 | Vista Energy | Argentina | Quarterly net revenue in US dollars | 3 | fair | check first |
| 143 | MTN Group | South Africa | Half-year and quarterly group revenue in rand | 5 | fair | check first |
| 144 | Logista Integral | Spain (also France, Italy, Portugal, Poland) | Quarterly revenue of the Iberia tobacco line and of the France segment, added up with Italy | 4 | fair | check first |
| 145 | L&F | South Korea | Quarterly revenue | 3 | fair | needs ruling |
| 146 | Fresnillo | UK listing; mines in Mexico | Half-year adjusted revenue | 4 | fair | needs ruling |
| 147 | TMX Group | Canada | Quarterly derivatives trading and clearing revenue | 4 | fair | needs ruling |
| 148 | Poongsan | South Korea | Quarterly consolidated revenue | 4 | fair | needs ruling |
| 149 | Zimplats | Zimbabwe | Half-year revenue | 4 | fair | needs ruling |
| 150 | ISU Petasys | South Korea | Quarterly revenue, parent or consolidated | 2 | fair | needs ruling |
| 151 | Vatech | South Korea | Quarterly revenue | 3 | fair | needs ruling |
| 152 | Mazda Motor | Japan | Quarterly group revenue, all of it cars and parts | 5 | fair | needs ruling |
| 153 | UNID | South Korea | Quarterly revenue of the Korean parent, or consolidated revenue including China | 4 | fair | needs ruling |
| 154 | Seven Bank | Japan | Quarterly non-consolidated ordinary income | 2 | fair | needs ruling |
| 155 | Sebang Global Battery | South Korea | Quarterly consolidated revenue | 4 | fair | needs ruling |
| 156 | HD Hyundai Electric | South Korea | Quarterly power-equipment segment revenue | 4 | fair | needs ruling |
| 157 | Beach Energy | Australia | Quarterly sales revenue | 6 | fair | needs ruling |

The 82 weak ideas, the repeats and the 9 that failed are in the CSV, so they are not proposed again by accident.

## How it was done

18 scouts, 16 challengers, one agent to mix the survivors and one to check the mixes. They made 821 page requests to 313 sites through the project's polite fetcher, none to a barred site. Ratings and scores are the checkers' judgement, not measurements. I checked the top ideas' sources by hand and set the first ten in order.
