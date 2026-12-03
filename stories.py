"""Real data for news-image-20261203 — "Sum up 3 December's world news".

42 stories, all first reported (or happened) on Thu 3 Dec 2026, except
where a story is explicitly framed as reported-3-Dec. Date traps
(Buffett, Caine, India 850 seats, Mauritania boat) live ONLY in
DATE_CHECK. Region / field counts are computed from this list by draw.py.

Schema per story:
  n, region, place, headline, detail, source, lon, lat, scene,
  banner, banner_sub, caption, why, stat, field, badge, badge_small
Leads (1-3) carry why + badge; cards (4-13) carry scene + banner;
ALSO items (14-42) carry scene=None and render as one text line.
"""

DAY_NAME = "Thursday 3 December 2026"
DAY_SHORT = "THU 3 DEC 2026"
DEK = ("Huang faces the Senate on China chips \u00b7 Clipper slingshots "
       "past Earth \u00b7 Russian strikes kill 24 in Ukraine")

STORIES = [
    # ---------------- 3 leads ----------------
    dict(n=1, region="N. AMERICA", place="WASHINGTON, US",
         headline="HUANG FACES SENATE ON CHINA CHIPS",
         detail=("Huang testifies to the Senate on chip export controls; "
                 "he admitted some chips reached China."),
         source="Senate Banking Committee", lon=-77.0, lat=38.9,
         scene="senate", banner="SENATE HEARING",
         banner_sub="10:00 ET \u00b7 15:00 UTC",
         caption="Senate Banking Committee",
         why=("Set-piece: US AI chips vs China, controls on trial."),
         stat=None, field="chips", badge="OFFICIAL", badge_small="-3%"),
    dict(n=2, region="WORLD & SPACE", place="WEST OF AFRICA",
         headline="CLIPPER SLINGSHOTS PAST EARTH",
         detail=("The 6,000 kg craft passes 1,950 miles from Earth at "
                 "20:14 UTC, bound for Jupiter, April 2030."),
         source="NASA", lon=-20.0, lat=10.0,
         scene="clipper", banner="GRAVITY ASSIST",
         banner_sub="20:14 UTC \u00b7 1,950 MILES",
         caption="NASA",
         why=("The day's only wonder amid war and market gloom."),
         stat=("1,950", "miles: Clipper's Earth pass"),
         field="space", badge="OFFICIAL", badge_small="20:14 UTC"),
    dict(n=3, region="EUROPE", place="KYIV, UKRAINE",
         headline="RUSSIAN STRIKES KILL 24 IN UKRAINE",
         detail=("Russia hit 147 sites; 24 killed, 90+ hurt across "
                 "Ukraine, 10 in Kyiv, 6 at a Kharkiv bus stop."),
         source="Reuters", lon=30.5, lat=50.5,
         scene="kyiv", banner="REPORTED \u00b7 REUTERS",
         banner_sub="147 sites hit \u00b7 first reported 3 Dec",
         caption="Reuters",
         why=("Biggest toll today; a third European mission hit."),
         stat=("24", "killed across Ukraine"),
         field="war", badge="REPORTED", badge_small="147 SITES"),
    # ---------------- 10 drawn cards (4-13) ----------------
    dict(n=4, region="MIDDLE EAST", place="STRAIT OF HORMUZ",
         headline="BRENT TOPS $96 AS TANKERS HIT MINES",
         detail=("Two more tankers hit mines; five in two days. "
                 "Gulf capacity is down 40%."),
         source="Reuters", lon=56.5, lat=26.5,
         scene="tanker", banner="BRENT $96.06",
         banner_sub="Five tankers hit in two days",
         caption="Reuters", field="energy", badge="REPORTED",
         stat=("$96.06", "Brent crude a barrel")),
    dict(n=5, region="EUROPE", place="BRUSSELS, BELGIUM",
         headline="RUBIO: WAR COULD 'METASTASISE'",
         detail=("Rubio warned NATO the war could spill over; Rutte: "
                 "allies split on downing missiles."),
         source="Reuters", lon=4.4, lat=50.9,
         scene="parliament", banner="NATO MEETS",
         banner_sub="32 allies, no consensus",
         caption="Reuters / CNN", field="defence", badge="REPORTED"),
    dict(n=6, region="MIDDLE EAST", place="GAZA",
         headline="RAIN FLOODS 20,000 TENTS IN GAZA",
         detail=("Heavy rain swamped tents and hospital wards; 2,000+ "
                 "damaged buildings risk collapse."),
         source="Reuters", lon=34.5, lat=31.5,
         scene="flood", banner="20,000+ TENTS",
         banner_sub="Rain swamps the camps",
         caption="Reuters", field="humanitarian", badge="REPORTED",
         stat=("20,000+", "tents flooded in Gaza")),
    dict(n=7, region="N. AMERICA", place="WASHINGTON, US",
         headline="SENATE PASSES EPSTEIN FILES BILL",
         detail=("The Senate passed the transparency act unanimously, "
                 "a day after the House voted 419\u20134."),
         source="CNN / AP", lon=-77.0, lat=38.9,
         scene="scales", banner="UNANIMOUS",
         banner_sub="Senate passes the act",
         caption="CNN / AP", field="courts", badge="CONFIRMED"),
    dict(n=8, region="EAST ASIA", place="BEIJING, CHINA",
         headline="KIM ENDS FIRST STATE VISIT TO CHINA",
         detail=("Kim left Beijing after tea talks with Xi and a 21-gun "
                 "salute, ending a first state visit in 44 years."),
         source="KCNA / The News", lon=116.4, lat=39.9,
         scene="flags", banner="STATE VISIT ENDS",
         banner_sub="Tea talks with Xi",
         caption="KCNA", field="politics", badge="REPORTED"),
    dict(n=9, region="N. AMERICA", place="NEW YORK, US",
         headline="DOW UP 7TH DAY AS NVIDIA DRAGS",
         detail=("Dow +0.63% to 51,260, a seventh straight gain; S&P "
                 "-0.04%, Nasdaq -0.45% as Nvidia fell 3%."),
         source="Reuters", lon=-74.0, lat=40.7,
         scene="chart_rise", banner="DOW 51,260",
         banner_sub="Seventh straight gain",
         caption="Reuters", field="markets", badge="CONFIRMED",
         stat=("51,260", "Dow close, 7th straight gain")),
    dict(n=10, region="N. AMERICA", place="SAN FRANCISCO, US",
         headline="SALESFORCE -11%, SNOWFLAKE +7%",
         detail=("Salesforce fell 10.9% on weak guidance; Snowflake "
                 "jumped 7.3% on strong product revenue."),
         source="SiliconANGLE", lon=-122.4, lat=37.8,
         scene="chart_split", banner="AFTER-HOURS SPLIT",
         banner_sub="Q3 earnings",
         caption="SiliconANGLE", field="tech", badge="REPORTED"),
    dict(n=11, region="MIDDLE EAST", place="ABU DHABI, UAE",
         headline="UAE QUITS SUDAN PEACE QUARTET",
         detail=("The UAE withdrew 'with immediate effect' from the "
                 "four-nation Sudan Quad, citing no consensus."),
         source="UAE MoFA / Reuters", lon=54.4, lat=24.5,
         scene="summit", banner="QUARTET QUITS",
         banner_sub="With immediate effect",
         caption="UAE MoFA", field="diplomacy", badge="OFFICIAL"),
    dict(n=12, region="N. AMERICA", place="LOS ANGELES, US",
         headline="STORM KILLS 3 IN CALIFORNIA DELUGE",
         detail=("Thousand Oaks saw 10.17 inches of rain; emergencies "
                 "declared in LA and Ventura counties."),
         source="AP", lon=-118.2, lat=34.1,
         scene="storm", banner="10.17 INCHES",
         banner_sub="Thousand Oaks rain",
         caption="AP", field="climate", badge="CONFIRMED",
         stat=("10.17 in", "rain in Thousand Oaks")),
    dict(n=13, region="MIDDLE EAST", place="JERUSALEM, ISRAEL",
         headline="BENNETT BLOCKS EISENKOT'S PATH",
         detail=("Bennett ruled out a minority government backed by the "
                 "Joint List; Eisenkot's bloc holds 48/120."),
         source="Reuters", lon=35.2, lat=31.8,
         scene="knesset", banner="48/120 SEATS",
         banner_sub="Deadline: 6 December",
         caption="Reuters", field="politics", badge="REPORTED"),
    # ---------------- ALSO list (14-42, text only) ----------------
    dict(n=14, region="LATIN AMERICA", place="Caracas, Venezuela",
         headline="Exxon inspects Venezuela oil project",
         detail=("ExxonMobil toured the Petromonagas heavy-crude project "
                 "in the Orinoco Belt."),
         source="Reuters", lon=-66.9, lat=10.5, scene=None, field="energy"),
    dict(n=15, region="N. AMERICA", place="New York, US",
         headline="Judge approves $35m Epstein estate payout",
         detail=("A judge approved the $35m payout to settle a class "
                 "action over Epstein's estate."),
         source="Reuters", lon=-74.0, lat=40.7, scene=None, field="courts"),
    dict(n=16, region="MIDDLE EAST", place="Damascus, Syria",
         headline="Trump clears Syria for US military aid",
         detail=("Trump determined Syria eligible for US military aid, "
                 "a Federal Register filing shows."),
         source="Reuters", lon=36.3, lat=33.5, scene=None, field="defence"),
    dict(n=17, region="EAST ASIA", place="Tokyo, Japan",
         headline="Yen slides to 161.47 per dollar",
         detail=("The yen hit a four-month low past the 160 line; Tokyo "
                 "warned of 'decisive action'."),
         source="Reuters", lon=139.7, lat=35.7, scene=None,
         field="markets", stat=("161.47", "yen per dollar")),
    dict(n=18, region="N. AMERICA", place="Washington, US",
         headline="Fed hike odds hit 91.3% for December",
         detail=("Futures price a 91.3% chance of a 25bp hike at the "
                 "9 Dec meeting."),
         source="CME FedWatch", lon=-77.0, lat=38.9, scene=None,
         field="central banks", stat=("91.3%", "Fed hike odds, Dec")),
    dict(n=19, region="EUROPE", place="Berlin, Germany",
         headline="Germany plans \u20ac6.7bn space defence package",
         detail=("Berlin plans a \u20ac6.7bn package to boost the armed "
                 "forces' space defences."),
         source="Reuters", lon=13.4, lat=52.5, scene=None, field="space"),
    dict(n=20, region="N. AMERICA", place="Philadelphia, US",
         headline="Short-handed 76ers rout Nuggets 119\u2013103",
         detail=("Edgecombe and Maxey scored 26 each as Philadelphia "
                 "beat Denver 119\u2013103."),
         source="Reuters", lon=-75.2, lat=40.0, scene=None, field="sport"),
    dict(n=21, region="N. AMERICA", place="Inglewood, US",
         headline="Chiefs visit Rams in Thursday night clash",
         detail=("Week 13 opens tonight, 20:15 ET: 8\u20133 Chiefs at 7\u20134 "
                 "Rams on a five-game win streak."),
         source="Prime Video", lon=-118.3, lat=33.9, scene=None,
         field="sport"),
    dict(n=22, region="LATIN AMERICA", place="Lima, Peru",
         headline="Peru candidate reported shot, survives",
         detail=("Presidential candidate Rafael Belaunde was reported shot "
                 "by a gunman on a motorbike."),
         source="Miami Herald", lon=-77.0, lat=-12.0, scene=None,
         field="crime"),
    dict(n=23, region="MIDDLE EAST", place="Riyadh, Saudi Arabia",
         headline="Saudi defences intercept Houthi drones",
         detail=("Air defences intercepted Houthi drones close to Riyadh, "
                 "the coalition said."),
         source="Coalition statement", lon=46.7, lat=24.7, scene=None,
         field="war"),
    dict(n=24, region="S & SE ASIA", place="Ho Chi Minh City, Vietnam",
         headline="Vietnam Expo opens with 986 booths",
         detail=("24th Vietnam International Trade Fair opens in Ho Chi "
                 "Minh City; 825 exhibitors from 18 countries."),
         source="VietnamPlus", lon=106.7, lat=10.8, scene=None,
         field="trade"),
    dict(n=25, region="MIDDLE EAST", place="Beirut, Lebanon",
         headline="Hezbollah backers protest second night",
         detail=("Hezbollah supporters protested in Beirut for a second "
                 "evening."),
         source="Reuters", lon=35.5, lat=33.9, scene=None, field="politics"),
    dict(n=26, region="AFRICA", place="Dakar, Senegal",
         headline="Senegal asks TikTok to delete boat videos",
         detail=("Senegal asked TikTok to remove migrant-boat content "
                 "after a surge in deaths at sea."),
         source="Reuters", lon=-17.5, lat=14.7, scene=None,
         field="migration"),
    dict(n=27, region="EUROPE", place="Geneva, Switzerland",
         headline="Swiss court jails ex-Belarus officer",
         detail=("A Swiss court sentenced a former Belarusian "
                 "special-forces officer for enforced disappearance."),
         source="Wire reports", lon=6.1, lat=46.2, scene=None,
         field="courts"),
    dict(n=28, region="EUROPE", place="Paris, France",
         headline="France searches Sarkozy office in Cup probe",
         detail=("Investigators searched Nicolas Sarkozy's office in the "
                 "probe into the 2022 World Cup."),
         source="Wire reports", lon=2.4, lat=48.9, scene=None,
         field="politics"),
    dict(n=29, region="AFRICA", place="Eastern Libya",
         headline="An-26 plane crashes in eastern Libya",
         detail=("An Antonov An-26 crashed in Haftar-held eastern Libya; "
                 "casualties unconfirmed."),
         source="Wire reports", lon=22.0, lat=32.0, scene=None,
         field="aviation"),
    dict(n=30, region="EUROPE", place="Oslo, Norway",
         headline="Nobel Peace Prize chief denied new term",
         detail=("The head of the Nobel Peace Prize body will not get a "
                 "new term, Labour said."),
         source="Reuters", lon=10.8, lat=59.9, scene=None, field="culture"),
    dict(n=31, region="EUROPE", place="Moscow, Russia",
         headline="Russia summons envoys over Libya ship attack",
         detail=("Moscow summoned Albanian and Libyan envoys over a "
                 "Ukrainian attack on ships at Benghazi."),
         source="Reuters", lon=37.6, lat=55.8, scene=None,
         field="diplomacy"),
    dict(n=32, region="N. AMERICA", place="Austin, US",
         headline="Tesla holds shareholder meeting today",
         detail=("Tesla's annual meeting is at Gigafactory Texas; no "
                 "Tesla\u2013SpaceX merger vote on the ballot."),
         source="FrontierPicks", lon=-97.7, lat=30.3, scene=None,
         field="business"),
    dict(n=33, region="N. AMERICA", place="Las Vegas, US",
         headline="AWS re:Invent keynote spotlights AI chips",
         detail=("Today's keynote covers AI infrastructure, Graviton and "
                 "Trainium chips."),
         source="AWS", lon=-115.1, lat=36.2, scene=None, field="cloud"),
    dict(n=34, region="N. AMERICA", place="Mountain View, US",
         headline="Google to invest $17bn in Georgia campus",
         detail=("Google will invest $17bn in a new Georgia data-centre "
                 "campus."),
         source="Dow Jones", lon=-122.1, lat=37.4, scene=None, field="tech"),
    dict(n=35, region="N. AMERICA", place="Detroit, US",
         headline="Ford recalls 800,000 SUVs",
         detail=("Ford recalled nearly 800,000 Bronco Sport and Escape "
                 "SUVs with 1.5-litre engines."),
         source="Mplus", lon=-83.0, lat=42.3, scene=None, field="auto",
         stat=("800,000", "Ford SUVs recalled")),
    dict(n=36, region="N. AMERICA", place="New York, US",
         headline="Rocket Companies joins S&P 500",
         detail=("The mortgage lender joins the S&P 500 before the open "
                 "on 4 Dec, from tomorrow."),
         source="Reuters", lon=-74.0, lat=40.7, scene=None, field="markets"),
    dict(n=37, region="OCEANIA", place="Sydney, Australia",
         headline="Gamuda wins A$762m Sydney metro job",
         detail=("Gamuda will design and build Pyrmont metro station; "
                 "work starts today, done April 2031."),
         source="Mplus", lon=151.2, lat=-33.9, scene=None, field="business"),
    dict(n=38, region="OCEANIA", place="Sydney, Australia",
         headline="Sheffield Shield: NSW 116/2 vs WA",
         detail=("NSW reached 116/2 at the SCG on day one; Philippe 31, "
                 "Patterson 19."),
         source="KhelNow", lon=151.2, lat=-33.9, scene=None, field="sport"),
    dict(n=39, region="SOUTH ASIA", place="Mumbai, India",
         headline="Sensex drops 852 points second day",
         detail=("Indian benchmarks fell a second straight day; Sensex "
                 "-852 to 83,630."),
         source="JagranJosh", lon=72.9, lat=19.1, scene=None,
         field="markets"),
    dict(n=40, region="SOUTH ASIA", place="Mumbai, India",
         headline="Tata Sons injects Rs 11,500 crore into Air India",
         detail=("Tata Sons approved a Rs 11,500 crore infusion after "
                 "Air India's Rs 22,238 crore annual loss."),
         source="JagranJosh", lon=72.9, lat=19.1, scene=None,
         field="business"),
    dict(n=41, region="EAST ASIA", place="Beijing, China",
         headline="China's space tourism takes off",
         detail=("China is boosting commercial space trips, with 600+ "
                 "businesses selling tickets."),
         source="Miami Herald", lon=116.4, lat=39.9, scene=None,
         field="space"),
    dict(n=42, region="N. AMERICA", place="Washington, US",
         headline="Witkoff, Kushner clashed with senators",
         detail=("US Ukraine negotiators clashed with senators in a "
                 "classified briefing on Tuesday."),
         source="CNN", lon=-77.0, lat=38.9, scene=None, field="politics"),
]

# (UTC time, short label, max ~16 chars)
TIMELINE = [
    ("00:11", "Gaza: 5 killed"),
    ("00:50", "Rubio warns NATO"),
    ("01:08", "Storm kills 3"),
    ("01:16", "UAE quits Quad"),
    ("01:25", "Kim leaves China"),
    ("01:27", "Gaza tents flood"),
    ("15:00", "Huang testifies"),
    ("20:14", "Clipper flyby"),
]

# Items deliberately left out because they belong to another day.
DATE_CHECK = [
    "Buffett dies, 96 (1 Dec)",
    "Caine dies, 93 (1 Dec)",
    "India 850-seat bill passes (1 Dec)",
    "India\u2013NZ Test drawn (1 Dec)",
    "Mauritania boat: 224 dead (1 Dec)",
    "Nigeria bandits kill 40+ (1 Dec)",
    "Kim arrives in Beijing (1 Dec)",
    "3 tankers hit mines (1 Dec)",
    "Yen breaks 160 (2 Dec)",
    "UK envoy residence hit (1 Dec)",
    "Oxford word \u2018slopaganda\u2019 (1 Dec)",
    "Neuralink trial OK (25\u201326 Nov)",
    "Epstein House vote 419\u20134 (1 Dec)",
    "Trump Syria decision (20 Nov)",
    "Eisenkot coalition deals (1 Dec)",
]
NOT_YET = [
    "US jobs report (4 Dec)",
    "Falcon 9 launch (4 Dec)",
    "Fed decision (9 Dec)",
    "Israel deadline (6 Dec)",
    "Geminids (13\u201314 Dec)",
    "supermoon (23 Dec)",
]

HOW_SURE = [
    ("OFFICIAL", "an authority's own word"),
    ("CONFIRMED", "two or more major outlets"),
    ("REPORTED", "one outlet's reporting"),
    ("CLAIM", "one side's account, unverified"),
]

FOOTER_SOURCES = ("Reuters, AP, CNN, NASA, KCNA, UAE MoFA, CME FedWatch, "
                   "Dow Jones, KhelNow, JagranJosh, ASEAN Coverage")
