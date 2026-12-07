#!/usr/bin/env python3
"""
Townhome communities for Dixie & Lakeshore -- one data file, every page.

    python3 scripts/build_town_pages.py

Writes a project page per community under buildings/, then regenerates the
townhome cards, the compare table and the counts on
neighbourhoods/dixie-lakeshore.html (and the homepage card) from the same data.

To add or update a community: edit its entry in PROJECTS (and ORDER), re-run.
Images come from scripts/import_renderings.py, which writes the responsive
AVIF/WebP ladder into buildings/images/towns/.
"""

import html
import re
import json
import os
from urllib.parse import quote

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT_DIR = os.path.join(ROOT, "buildings")
IMG_DIR = os.path.join(OUT_DIR, "images", "towns")

HERO_W = [480, 800, 1280, 1920, 2560]
CARD_W = [480, 800, 1280]


# --------------------------------------------------------------------------
# data
# --------------------------------------------------------------------------

PROJECTS = {
    "pier-house-towns": {
        "name": "Pier House Towns",
        "builder": "Branthaven",
        "status": "Sold out",
        "tagline": "Live the lake. Love the city.",
        "address": "South of Lakeshore Rd E &amp; Dixie Rd, Mississauga",
        "area": "Lakeview Village",
        "hero": "pier-house-hero",
        "hero_alt": "Pier House Towns streetscape rendering",
        "meta": "Pier House Towns by Branthaven at Lakeview Village, Mississauga. "
                "164 three-storey townhomes from $819,900. Full price list, floor plan "
                "series, incentives and deposit structure.",
        "facts": [
            ("From", "$819,900"),
            ("Size", "1,255 &ndash; 2,195 sq ft"),
            ("Bedrooms", "2 &ndash; 5"),
            ("Storeys", "3"),
            ("Homes", "164"),
            ("Parking", "2 &ndash; 4 spaces"),
        ],
        "intro": [
            "Introducing Pier House, Branthaven&rsquo;s townhome enclave inside the "
            "visionary Lakeview Village master plan &mdash; a 177-acre waterfront "
            "revitalization that will reshape Mississauga&rsquo;s shoreline with new "
            "parks, trails, cultural amenities and conservation lands.",
            "Four contemporary collections of family-sized, three-storey homes, each "
            "with outdoor space, an above-grade private garage and a driveway. One "
            "minute&rsquo;s walk to the waterfront pier; a twenty-minute commute "
            "downtown via Long Branch GO, the TTC loop or the QEW.",
        ],
        "tables": [
            {
                "title": "Price list",
                "note": "Starting prices and square footage. Premiums vary by elevation "
                        "and lot. Purchase price includes HST. Builder list dated April 25, 2026.",
                "cols": ["Model", "Beds", "Condition", "Sq ft", "Outdoor space", "From"],
                "groups": [
                    ("21&prime; Back to Back Series", [
                        ["The Cumberland", "2", "Interior", "1,255", "2 balconies", "$819,900"],
                        ["The Elmvale", "3", "Interior", "1,380", "2 balconies", "$869,900"],
                        ["The Elmvale", "3", "End", "1,420", "2 balconies", "$929,900"],
                        ["The Link", "3", "Interior", "1,425", "2 balconies", "$889,900"],
                        ["The Link", "3", "End", "1,465", "2 balconies", "$934,900"],
                        ["The Link", "3", "Flankage", "1,515", "2 balconies", "$945,900"],
                        ["The Mews", "3", "Corner", "1,670", "2 balconies", "$969,900"],
                    ]),
                    ("16&prime; Rear Lane Series", [
                        ["The Drift", "2&ndash;4", "Interior", "1,740", "2 balconies", "$1,019,900"],
                        ["The Drift", "2&ndash;4", "End", "1,790", "2 balconies", "$1,070,900"],
                    ]),
                    ("18&prime; Garden Series", [
                        ["The Elmswood", "3&ndash;4", "Interior", "1,810",
                         "Backyard + 2nd-storey deck + 3rd-storey balcony", "$1,149,900"],
                        ["The Elmswood", "3&ndash;4", "End", "1,915",
                         "Backyard + 2nd-storey deck + 3rd-storey balcony", "$1,199,900"],
                    ]),
                    ("20&prime; Rear Lane Series", [
                        ["The Bluffs", "3&ndash;5", "Interior", "2,110",
                         "2 balconies &middot; double garage", "$1,264,900"],
                    ]),
                ],
            },
            {
                "title": "Optional floor plan upgrades",
                "note": "",
                "cols": ["Model", "Plan option", "Cost"],
                "groups": [("", [
                    ["16&prime; The Drift", "Ground floor guest suite", "$18,500"],
                    ["16&prime; The Drift", "Third floor luxury ensuite", "$7,000"],
                    ["16&prime; The Drift", "Third floor dual primary bedrooms", "$8,000"],
                    ["18&prime; The Elmswood", "Ground floor guest suite", "$20,000"],
                    ["18&prime; The Elmswood", "Third floor luxury ensuite", "$8,500"],
                    ["20&prime; The Bluffs", "Ground floor guest suite", "$19,000"],
                    ["20&prime; The Bluffs", "Third floor fourth bedroom", "$4,000"],
                ])],
            },
        ],
        "incentives": [
            "4-piece stainless steel kitchen appliance package with white washer &amp; dryer",
            "$8,000 d&eacute;cor dollars",
            "1 year free POTL fees",
            "Free assignment (admin &amp; legal fees apply)",
            "$0 capped development charges",
            "Quartz counters in kitchen and bathrooms",
            "Prefinished oak engineered hardwood on ground, second and third floor hallways",
            "9&prime; ceilings on the ground and second floor, smooth ceilings throughout",
            "Central air conditioning, professionally sized and installed",
            "Smart thermostat, USB charging receptacles, integrated LED nightlights",
        ],
        "deposit": {
            "title": "Deposit &mdash; 10% total",
            "rows": [
                ("At signing", "$5,000"),
                ("30 &ndash; 240 days", "$8,500 &times; 8 &nbsp;<span class=\"dim\">(21&prime; B2B)</span><br>"
                                        "$10,000 &times; 8 &nbsp;<span class=\"dim\">(all other series)</span>"),
                ("270 days", "Balance to 10%"),
            ],
            "foot": "Payable to Brattys LLP, In Trust. POTL fee $110/month covers landscaping "
                    "and maintenance of common areas and roadway snow clearing.",
        },
        "commute": [
            ("4 min", "Long Branch GO Station"),
            ("4 min", "TTC Long Branch Loop"),
            ("5 min", "QEW / 427"),
            ("6 min", "Sherway Gardens"),
            ("9 min", "Queensway Hospital"),
            ("15 min", "Pearson Airport"),
            ("20 min", "Downtown Toronto"),
        ],
        "gallery": [
            ("pier-house-street", "Pier House Towns streetscape"),
            ("pier-house-b2b-front", "21 foot back-to-back elevation"),
            ("pier-house-18-front", "18 foot garden series front elevation"),
            ("pier-house-20-front", "20 foot rear lane series front elevation"),
            ("pier-house-16-back", "16 foot rear lane series rear elevation"),
            ("pier-house-aerial", "Aerial view of Pier House Towns"),
            ("pier-house-kitchen", "Pier House Towns kitchen interior"),
            ("pier-house-living", "Pier House Towns living room interior"),
            ("pier-house-bedroom", "Pier House Towns bedroom interior"),
            ("pier-house-backyard", "Pier House Towns backyard"),
        ],
        "source": "Branthaven price list dated April 25, 2026 and Pier House quick facts.",
        "card": {
            "image": "pier-house-b2b-front",
            "image_alt": "Pier House Towns exterior rendering",
            "flag": ("Sold out", "sold"),
            "location": "Lakeview Village &middot; South of Lakeshore Rd E &amp; Dixie Rd",
            "specs": [("Size", "1,255 &ndash; 2,195 sq ft"), ("Bedrooms", "2 &ndash; 5"),
                      ("Storeys", "3"), ("Parking", "2 &ndash; 4 spaces")],
            "price": "$819,900",
        },
        "compare": {
            "short": "Pier House Towns", "builder": "Branthaven",
            "price": "$819,900", "ceiling": "$1,264,900",
            "size": "1,255 &ndash; 2,195 sq ft", "ppsf": "~$653",
            "beds": "2 &ndash; 5", "storeys": "3-storey traditional",
            "parking": "Private garage + driveway<br>2 &ndash; 4 spaces",
            "outdoor": "Balconies, decks, backyards",
            "deposit": "10% total<br>$5,000 at signing, to 270 days",
            "occupancy": "See sales office", "fees": "POTL $110/mo",
            "incentive": "$8,000 d&eacute;cor dollars &middot; appliances &middot; 1 yr free POTL "
                         "&middot; free assignment &middot; $0 capped DCs",
            "homes": "164 &ndash; 165",
            "dated": "April 25, 2026 (Pier House)",
        },
    },

    "aura-lakeview-towns": {
        "name": "Aura Lakeview Village Towns",
        "builder": "Caivan",
        "status": "Sold out",
        "tagline": "Exceptional lakeside townhomes.",
        "address": "Lakeshore Rd E between Cawthra Rd &amp; Dixie Rd, Mississauga",
        "area": "Lakeview Village",
        "hero": "aura-hero",
        "hero_alt": "Aura Lakeview Village Towns exterior rendering",
        "meta": "Aura Lakeview Village Towns by Caivan on Lakeshore Rd E, Mississauga. "
                "Two-storey urban towns 811&ndash;1,138 sq ft from $539,990, with "
                "first-time buyer pricing from $499,106. Price list and available lots.",
        "facts": [
            ("From", "$539,990"),
            ("FTHB from", "$499,106"),
            ("Size", "811 &ndash; 1,138 sq ft"),
            ("Bedrooms", "2 &ndash; 3"),
            ("Baths", "1.5 &ndash; 2"),
            ("Occupancy", "Summer 2027"),
        ],
        "intro": [
            "Aura sits a two-minute walk from the Lake Ontario waterfront inside "
            "Lakeview Village &mdash; Canada&rsquo;s most transformative waterfront "
            "community, designed for healthier, future-ready living.",
            "Two-storey urban towns in Main and Upper Residences, with underground "
            "parking, built-in retail and offices, and the lowest entry point in the "
            "GTA for new townhome living at the waterfront.",
        ],
        "tables": [
            {
                "title": "Price list &mdash; Block 1",
                "note": "Pre-launch offer is after tax. First-time buyer pricing is before tax "
                        "and guaranteed for eligible FTHB purchasers. Builder list dated February 24, 2026.",
                "cols": ["Model", "Type", "Sq ft", "List price", "Pre-launch offer", "FTHB tax-free"],
                "groups": [
                    ("Main Residences", [
                        ["The Echo", "2 bedrooms", "811", "$599,990", "$539,990", "$499,106"],
                        ["The Echo End", "2 bedrooms", "836", "$634,990", "$574,990", "$530,080"],
                        ["The Lux (Corner)", "3 bed (opt. 2)", "986", "$679,990", "$619,990", "$569,903"],
                        ["The Prism (End)", "3 bedrooms", "986", "$709,990", "$649,990", "$596,451"],
                    ]),
                    ("Upper Residences", [
                        ["The Halo", "2 bedrooms", "957", "$659,990", "$599,990", "$552,204"],
                        ["The Halo End", "2 bedrooms", "977", "$699,990", "$639,990", "$587,602"],
                        ["The Nova (Corner)", "3 bed (opt. 2)", "1,138", "$759,990", "$699,990", "$640,699"],
                    ]),
                ],
            },
            {
                "title": "Add-ons",
                "note": "",
                "cols": ["Item", "Cost"],
                "groups": [("", [
                    ["Electric vehicle charging station (supply &amp; installation)", "$10,600 + tax"],
                    ["Tandem parking stall with locker (by waitlist)", "$39,900 + tax"],
                ])],
            },
        ],
        "incentives": [
            "Exclusive tax rebate guarantee &mdash; GST + PST rebates for eligible first-time buyers",
            "Extended deposit structure &mdash; only $55,000 until occupancy",
            "6-piece appliance package",
            "1-car underground parking spot",
            "Condo fees waived for 12 months",
            "$0 development charge cap",
            "$5,000 total closing cost cap",
            "Right to lease",
            "Free assignments (legal fees apply)",
        ],
        "deposit": {
            "title": "Deposit &mdash; $65,000 total",
            "rows": [
                ("At signing", "$10,000"),
                ("30 / 60 / 90 days", "$7,500 each"),
                ("150 / 210 / 330 days", "$7,500 each"),
                ("At occupancy", "$10,000"),
            ],
            "foot": "Initial deposit by bank draft, payable to Bennett Jones LLP, In Trust. "
                    "Bring government photo ID for each purchaser and a mortgage pre-approval letter.",
        },
        "commute": [
            ("2 min walk", "Lake Ontario waterfront"),
            ("At your door", "Parks and nature trails"),
            ("Built-in", "Retail, offices and restaurants"),
            ("Quick access", "GO Transit, QEW and Highway 427"),
        ],
        "gallery": [
            ("aura-lakefront", "Aura Lakeview Village Towns at Ogden Park"),
            ("aura-streetscape", "Aura community streetscape along the waterway"),
            ("aura-kitchen", "Aura Lakeview Village Towns kitchen interior"),
            ("aura-living", "Aura Lakeview Village Towns living room interior"),
            ("aura-bedroom", "Aura Lakeview Village Towns main bedroom interior"),
        ],
        "source": "Caivan price list and available-lot list dated February 24, 2026.",
        "card": {
            "image": "aura-hero",
            "image_alt": "Aura Lakeview Village Towns exterior rendering",
            "flag": ("Sold out", "sold"),
            "location": "Lakeview Village &middot; Lakeshore Rd E between Cawthra &amp; Dixie",
            "specs": [("Size", "811 &ndash; 1,138 sq ft"), ("Bedrooms", "2 &ndash; 3"),
                      ("Storeys", "2 &middot; Urban town"), ("Parking", "1 underground")],
            "price": "$539,990",
        },
        "compare": {
            "short": "Aura Lakeview Village", "builder": "Caivan",
            "price": "$539,990", "ceiling": "$699,990",
            "size": "811 &ndash; 1,138 sq ft", "ppsf": "~$666",
            "beds": "2 &ndash; 3", "storeys": "2-storey urban town",
            "parking": "1 underground space<br>Tandem + locker $39,900",
            "outdoor": "Terrace / balcony",
            "deposit": "$65,000 total<br>$10,000 at signing",
            "occupancy": "Summer 2027", "fees": "Condo fees waived 12 months",
            "incentive": "FTHB pricing from $499,106 &middot; $0 DC cap &middot; $5,000 closing "
                         "cost cap &middot; free assignments &middot; right to lease",
            "homes": "Block 1 releasing",
            "dated": "February 24, 2026 (Aura)",
        },
    },

    "south-banks": {
        "name": "South Banks",
        "builder": "DECO Homes &amp; OPUS Homes",
        "status": "Now selling &middot; VIP launch",
        "status_kind": "live",
        "tagline": "Coastal townhomes in Lakeview Village, from $549,990.",
        "address": "Jim Tovey Blvd &amp; Marina Vista &middot; Lakeview Village, Mississauga",
        "area": "Lakeview Village",
        "hero": "south-banks-hero",
        "hero_alt": "South Banks townhomes, Elevation C rendering",
        "meta": "South Banks by DECO Homes and OPUS Homes: coastal townhomes in Lakeview Village, "
                "Mississauga. Nine homes across six plans, 2 to 4 bedrooms, 931 to 1,463 sq ft, "
                "from $549,990 net of HST rebate. Underground parking included, 2029 occupancy. "
                "Full VIP launch price list and floor plans.",
        "facts": [
            ("From", "$549,990*"),
            ("Size", "931 &ndash; 1,463 sq ft"),
            ("Bedrooms", "2 &ndash; 4"),
            ("Baths", "2 full, every plan"),
            ("Deposit", "$70K &ndash; $95K"),
            ("Occupancy", "2029"),
        ],
        "intro": [
            "South Banks is a new collection of coastal townhomes by DECO Homes and OPUS Homes "
            "inside Lakeview Village &mdash; the 177-acre master-planned waterfront community "
            "taking shape on Mississauga&rsquo;s shoreline. Seventeen low-rise blocks sit between "
            "Aerodrome Avenue and Marina Vista, directly across from Waterway Common Park and a "
            "short walk from Lake Ontario.",
            "The launch offers six plans at nine price points: single-storey Azure and Breeze homes "
            "with private terraces, and three-level Coast and Drift homes, some with a rooftop "
            "terrace. Every home is above grade with two full baths, an underground parking spot "
            "included, and a third or fourth bedroom option. Pricing starts at $549,990 net of "
            "the HST rebate, development levies are capped at $0, and occupancy is 2029.",
        ],
        "logos": [
            ("south-banks-logo.png", "South Banks", 26),
            ("south-banks-deco-logo.png", "DECO Homes", 30),
            ("south-banks-opus-logo.png", "OPUS Homes", 26),
        ],
        "about_rows": [
            ("Builders", "DECO Homes &amp; OPUS Homes"),
            ("Community", "Lakeview Village &mdash; 177-acre waterfront community, Mississauga"),
            ("Setting", "17 low-rise blocks across from Waterway Common Park, steps to Lake Ontario"),
            ("Single-storey", "Azure &amp; Breeze, with private terraces"),
            ("Three-level", "Coast &amp; Drift, some with a rooftop terrace"),
            ("Every home", "2 full baths &middot; 1 underground parking spot"),
            ("Pricing", "From $549,990 net of HST rebate*"),
            ("Dev. levies", "Capped at $0"),
            ("Occupancy", "2029"),
        ],
        "plans": "scripts/manifests/south-banks-plans.json",
        "plans_only_priced": True,
        "plans_gate": False,
        "plans_ratio": "1224 / 792",
        "plans_title": "9 homes on the <em>VIP launch price list</em>",
        "plans_intro": "Six layouts across nine price points, from the 931 sq ft Azure to the 1,463 sq ft "
                       "Drift with rooftop terrace. Every plan has two full baths and one underground "
                       "parking spot; end units add windows and a small premium.",
        "plans_note": "Plans from the Phase 1 floor plan brochure; prices from the VIP launch price list "
                      "dated September 22, 2026. *Net price reflects the first-time home buyer HST "
                      "rebate and applies only if the purchaser qualifies; otherwise the list price "
                      "applies. Layouts and dimensions are approximate and subject to change without "
                      "notice. E.&amp;O.E.",
        "order": ["plans", "overview", "incentives", "deposit_example", "gallery", "pricing", "register",
                  "setting", "site_plan", "nearby"],
        "register": {
            "title": "Want one of <em>these</em>?",
            "text": "Leave your number and Nikhil will check what is still available, get your "
                    "worksheet in, and walk you through the deposit and signing. No pressure, no spam.",
            "button": "Request a worksheet",
            "hero_button": "See floor plans &amp; prices",
            "hero_href": "#floor-plans",
            "done_title": "Got it.",
            "done_text": "Nikhil will be in touch shortly. Sooner? Call or text "
                         "<a href=\"tel:6479240848\">647-924-0848</a>.",
        },
        "pricing_title": "VIP launch <em>price list</em>",
        "tables": [
            {
                "title": "All nine homes",
                "note": "*Net of the first-time home buyer HST rebate, which applies only if the purchaser "
                        "qualifies; otherwise the list price applies. Prices are base prices and may not "
                        "reflect current availability. Subject to change without notice. E.&amp;O.E. "
                        "September 22, 2026.",
                "cols": ["Model", "Type", "Bedrooms", "Sq ft", "List price", "Net of HST rebate*"],
                "plan_cols": {"model": 0, "sqft": 3, "price": 4, "net": 5},
                "groups": [
                    ("1-storey towns, above grade", [
                        ["Azure", "1-storey", "2", "931", "$621,489", "$549,990"],
                        ["Azure End", "1-storey &middot; end", "2", "931", "$632,789", "$559,990"],
                        ["Breeze End", "1-storey &middot; end", "3", "997", "$689,289", "$609,990"],
                    ]),
                    ("2+ storey towns", [
                        ["Coast", "3 levels", "2 (opt. 3)", "1,179", "$757,089", "$669,990"],
                        ["Coast End", "3 levels &middot; end", "2 (opt. 3)", "1,179", "$779,689", "$689,990"],
                        ["Drift End", "3 levels &middot; end", "3 (opt. 4)", "1,252", "$790,989", "$699,990"],
                    ]),
                    ("2+ storey towns with rooftop terrace", [
                        ["Coast with Rooftop Terrace", "3 levels + rooftop", "2 (opt. 3)", "1,385", "$836,189", "$739,990"],
                        ["Coast with Rooftop Terrace End", "3 levels + rooftop &middot; end", "2 (opt. 3)", "1,385", "$858,789", "$759,990"],
                        ["Drift with Rooftop Terrace End", "3 levels + rooftop &middot; end", "3 (opt. 4)", "1,463", "$853,138", "$754,990"],
                    ]),
                ],
            },
            {
                "title": "Options &amp; monthly costs",
                "compact": True,
                "note": "Maintenance fee covers the unit; parking and locker fees are extra where "
                        "applicable. From the VIP launch price list, September 22, 2026.",
                "cols": ["Item", "Cost"],
                "groups": [("", [
                    ["Parking", "One underground spot included"],
                    ["Second parking spot", "$40,000"],
                    ["Locker", "$6,500"],
                    ["Private locker room", "$25,000"],
                    ["Second parking spot + private locker room", "$50,000"],
                    ["EV charger upgrade", "$10,600"],
                    ["Optional 3rd or 4th bedroom", "$9,500"],
                    ["Maintenance fee", "$199.99 per month, free for the first year"],
                ])],
            },
        ],
        "incentives_title": "VIP launch <em>incentives</em>",
        "incentives": [
            "One year of maintenance fees free",
            "One underground parking spot included",
            "Development levies capped at $0",
            "Closing costs capped at $5,000",
            "Free assignment (legal fees apply)",
            "Extended deposits: $10,000 at signing, then $7,500 cheques spread over 11 to 17 months",
            "6-piece appliance package and ceramic kitchen backsplash included",
            "Quartz counters, oak stairs, smooth ceilings and laminate floors throughout",
            "Launch timeline: worksheets to September 24 at 8 PM, allocations September 25, signing September 26",
        ],
        "deposit": {
            "title": "Deposit structure",
            "rows": [
                ("At signing", "$10,000 &nbsp;<span class=\"dim\">(bank draft)</span>"),
                ("30, 60, 90, 150, 210 &amp; 270 days", "$7,500 each"),
                ("330 days", "$5,000 &nbsp;<span class=\"dim\">(1-storey)</span><br>"
                             "$7,500 &nbsp;<span class=\"dim\">(2+ storey)</span>"),
                ("390, 450 &amp; 510 days", "$7,500 each &nbsp;<span class=\"dim\">(2+ storey only)</span>"),
                ("On occupancy", "$10,000"),
                ("Total", "$70,000 &nbsp;<span class=\"dim\">(1-storey)</span><br>"
                          "$95,000 &nbsp;<span class=\"dim\">(2+ storey)</span>"),
            ],
            "foot": "Cheques payable to Brattys LLP in trust; the first $10,000 by bank draft. All "
                    "post-dated cheques are provided at signing.",
        },
        # Worked example dated from the launch signing day.
        "deposit_example": {
            "signed": "2026-09-26",
            "schedules": [
                {"label": "1-storey townhome (Azure, Breeze)",
                 "steps": [(0, 10000), (30, 7500), (60, 7500), (90, 7500), (150, 7500),
                           (210, 7500), (270, 7500), (330, 5000)],
                 "occupancy": 10000},
                {"label": "2+ storey townhome (Coast, Drift)",
                 "steps": [(0, 10000), (30, 7500), (60, 7500), (90, 7500), (150, 7500),
                           (210, 7500), (270, 7500), (330, 7500), (390, 7500), (450, 7500),
                           (510, 7500)],
                 "occupancy": 10000},
            ],
        },
        "commute": [
            ("Across the street", "Waterway Common Park"),
            ("Short walk", "Lake Ontario, the pier &amp; the Waterfront Trail"),
            ("At the door", "Future MiWay stops on Jim Tovey Blvd &amp; Illumination Way"),
            ("Next door", "Lakeview Village Innovation District"),
            ("About 5 min", "Long Branch GO &middot; QEW / 427"),
            ("About 25 min", "Union Station by GO train"),
        ],
        "setting": {
            "image": "south-banks-boardwalk",
            "image_alt": "Boardwalk along the Lake Ontario shoreline at Lakeview Village",
            "eyebrow": "The setting",
            "title": "Mornings on <em>the water</em>",
            "text": [
                "Lakeview Village reopens a stretch of Mississauga shoreline that was off-limits "
                "for decades: 177 acres, 45 acres of parkland, a one-kilometre pier, and a "
                "waterfront trail that runs to Port Credit. South Banks sits one block from it.",
                "Paddle before work, cycle the trail, or take Long Branch GO downtown in about "
                "25 minutes &mdash; lakeside living with a city commute.",
            ],
        },
        "site_plan": {
            "image": "south-banks-siteplan",
            "alt": "South Banks site plan showing 17 townhome blocks in Lakeview Village",
            "title": "Seventeen blocks, <em>one street from the park</em>",
            "rows": [
                ("North", "Aerodrome Avenue"),
                ("South", "Marina Vista &middot; Waterway Common Park &middot; Lake Ontario"),
                ("West", "Jim Tovey Boulevard"),
                ("East", "Illumination Way &middot; Innovation District"),
                ("Centre", "Courtyard lawn, covered dining, bocce court &amp; oversized games"),
                ("Below grade", "Resident parking, one spot per home, with EV upgrade available"),
                ("Presentation gallery", "985 Jim Tovey Blvd, Lakeview Village Discovery Centre"),
            ],
        },
        "gallery_title": "Renderings &amp; <em>setting</em>",
        "gallery": [
            ("south-banks-street", "South Banks from the street"),
            ("south-banks-park", "The courtyard and park side of the community"),
            ("south-banks-elevation-a", "Elevation A"),
            ("south-banks-living", "Living and dining, main level"),
            ("south-banks-kitchen", "Kitchen finishes, Package B"),
            ("south-banks-amenities", "Courtyard amenity plan: covered dining, bocce, games and seating"),
            ("south-banks-village", "South Banks within the Lakeview Village master plan"),
            ("south-banks-waterfront", "The waterfront trail at Lakeview Village"),
        ],
        "cta_line": "Want one of these? Let&rsquo;s get your worksheet in.",
        "source": "DECO Homes and OPUS Homes VIP launch price list, incentives sheet, deposit "
                  "structure and Phase 1 floor plan brochure, September 22, 2026.",
        "card": {
            "image": "south-banks-hero",
            "image_alt": "South Banks townhomes, Elevation C rendering",
            "flag": ("Now selling &middot; 2029 occupancy", ""),
            "location": "Lakeview Village &middot; Jim Tovey Blvd &amp; Marina Vista",
            "specs": [("Size", "931 &ndash; 1,463 sq ft"), ("Bedrooms", "2 &ndash; 4"),
                      ("Storeys", "1 &amp; 2+ storey towns"), ("Parking", "1 underground spot included")],
            "price": "$549,990",
        },
        "compare": {
            "short": "South Banks", "builder": "DECO &amp; OPUS",
            "price": "$549,990<span class=\"cmp-mini\">net of HST rebate*</span>",
            "ceiling": "$759,990<span class=\"cmp-mini\">net of HST rebate &middot; list to $858,789</span>",
            "size": "931 &ndash; 1,463 sq ft", "ppsf": "~$591",
            "beds": "2 &ndash; 4<span class=\"cmp-mini\">2 full baths on every plan</span>",
            "storeys": "1-storey towns +<br>3-level towns, some with rooftop",
            "parking": "1 underground spot included<br>2nd spot $40,000",
            "outdoor": "Terraces, balconies &amp; rooftop terraces",
            "deposit": "$70,000 1-storey<br>$95,000 2+ storey<br>$10,000 at signing",
            "occupancy": "2029",
            "fees": "$199.99/mo<br>first year free",
            "incentive": "$0 levies &middot; free assignment &middot; 1 year of fees free",
            "homes": "9 homes across 6 plans<br>17 blocks",
            "dated": "the South Banks VIP launch price list dated September 22, 2026",
        },
    },
    "westshore-long-branch": {
        "name": "Westshore at Long Branch",
        "builder": "Minto Communities",
        "status": "Now selling &middot; The Heights",
        "status_kind": "live",
        "tagline": "Hybrid stacked towns beside Long Branch GO.",
        "address": "3526 Lake Shore Blvd W &middot; Long Branch, Etobicoke",
        "area": "Long Branch",
        # Plan cards (with prices) right after the hero, all open -- ad leads have
        # already registered on Facebook/Instagram, so nothing is gated. Only
        # plans on the current price list are shown; the form sits after the list.
        "plans": "scripts/manifests/westshore-plans.json",
        "plans_only_priced": True,
        "plans_gate": False,
        "plans_title": "27 plans on the <em>September price list</em>",
        "plans_intro": "Every layout Minto is selling right now, from the 472 sq ft Flat to the 1,238 sq ft "
                       "Sky Town, with the price in each block.",
        "plans_note": "Plans from Minto&rsquo;s floor plan book for The Heights; prices from the September 2026 "
                      "price list, by block. *Net of the estimated GST/HST rebate, which applies only if the "
                      "purchaser qualifies. Layouts and dimensions are approximate and subject to change without "
                      "notice. E.&amp;O.E.",
        "order": ["overview", "plans", "incentives", "deposit_example", "gallery", "pricing", "register",
                  "setting", "site_plan", "nearby"],
        "hero": "westshore-hero",
        "hero_alt": "Westshore at Long Branch, The Heights exterior rendering",
        "meta": "Westshore at Long Branch by Minto Communities &mdash; The Heights hybrid stacked "
                "towns at 3526 Lake Shore Blvd W, Etobicoke. 1&ndash;3 bedrooms, 472&ndash;1,238 sq ft, "
                "from $424,900 with a 15% deposit and 2030 occupancy. Full September 2026 price list.",
        "facts": [
            ("From", "$424,900*"),
            ("Size", "472 &ndash; 1,238 sq ft"),
            ("Bedrooms", "1 &ndash; 3 + den"),
            ("Home types", "Flats &middot; Garden &amp; Sky Towns"),
            ("Deposit", "15%"),
            ("Occupancy", "2030"),
        ],
        "intro": [
            "Westshore is Minto&rsquo;s master-planned community on Lake Shore Boulevard West in "
            "Long Branch &mdash; the first Toronto neighbourhood east of Dixie &amp; Lakeshore, just "
            "across Etobicoke Creek. The Heights is its current release: five-storey hybrid "
            "stacked towns that put a garden home, a flat and a two-level sky town into one "
            "low-rise block, a short walk from Long Branch GO and the 501 streetcar loop.",
            "Four home types cover the range. The Flats are one-bedroom suites with balconies; "
            "the Garden Flats and Garden Towns open onto private patios at grade; the Sky Towns "
            "are two- and three-bedroom homes on the upper levels with rooftop terraces. Parking "
            "is underground and every block has an elevator. Pricing starts at $424,900, deposits "
            "total just 15% with 5% not due until occupancy, and development levies and "
            "assignment fees are both capped at $0.",
        ],
        # Registration form (leads -> dashboard via save-lead).
        "register": {
            "title": "Have a plan <em>in mind?</em>",
            "text": "Leave your number and Nikhil will confirm which blocks still have it, the "
                    "current incentives, and what the next step looks like. No pressure, no spam.",
            "button": "Check availability",
            "hero_button": "See floor plans &amp; prices",
            "hero_href": "#floor-plans",
            "done_title": "Got it.",
            "done_text": "Nikhil will be in touch shortly. Sooner? Call or text "
                         "<a href=\"tel:6479240848\">647-924-0848</a>.",
        },
        "pricing_title": "Price list &mdash; <em>September 2026</em>",
        "tables": [
            {
                "title": "At a glance, by home type",
                "compact": True,
                "note": "*Original list price. The full price list below also shows each home net "
                        "of the estimated new-home GST/HST rebate, which applies only if the "
                        "purchaser qualifies.",
                "cols": ["Home type", "Bedrooms", "Sq ft", "From"],
                "groups": [("", [
                    ["The Flats", "1 &ndash; 3 + den", "472 &ndash; 1,183", "$424,900*"],
                    ["The Garden Flats", "1 + den", "643", "$531,900"],
                    ["The Garden Towns", "2 &ndash; 3", "952 &ndash; 1,207", "$602,900"],
                    ["The Sky Towns", "2 &ndash; 3 + den", "1,071 &ndash; 1,238", "$652,900"],
                ])],
            },
            {
                "title": "Full price list by block",
                "note": "*Net of the estimated GST/HST rebate. Rebate amounts are estimates based "
                        "on federal and provincial guidance; eligibility and the actual rebate are "
                        "determined by the government. If the purchaser does not qualify, the full "
                        "purchase price applies. Prices, sizes and specifications are subject to "
                        "change without notice. E.&amp;O.E. September 2026.",
                "cols": ["Model", "Bedrooms", "Sq ft", "Price", "Net of HST rebate*"],
                "groups": [
                    ("Block 1", [
                        ["The Flats", "1", "530", "$439,900", "$412,615"],
                        ["The Garden Flats", "1 + 1", "643", "$531,900", "$491,947"],
                        ["The Flats", "3 + 1", "1,183", "$769,900", "$702,566"],
                        ["The Garden Towns", "3", "1,118", "$652,900", "$599,027"],
                        ["The Garden Towns", "3", "1,164", "$739,900", "$676,018"],
                        ["The Sky Towns", "2", "1,071", "$652,900", "$599,027"],
                        ["The Sky Towns", "2", "1,091", "$757,900", "$691,947"],
                        ["The Sky Towns", "2 + 1", "1,092", "$687,900", "$630,000"],
                        ["The Sky Towns", "2", "1,106", "$762,900", "$696,372"],
                        ["The Sky Towns", "3", "1,121", "$772,900", "$705,221"],
                        ["The Sky Towns", "2", "1,138", "$707,900", "$647,699"],
                        ["The Sky Towns", "2 + 1", "1,139", "$762,900", "$696,372"],
                        ["The Sky Towns", "3", "1,181", "$757,900", "$691,947"],
                        ["The Sky Towns", "3", "1,208", "$777,900", "$709,646"],
                        ["The Sky Towns", "3", "1,238", "$817,900", "$745,044"],
                    ]),
                    ("Block 2", [
                        ["The Garden Towns", "3", "1,118", "$687,900", "$630,000"],
                        ["The Garden Towns", "3", "1,164", "$746,900", "$682,212"],
                        ["The Garden Towns", "3", "1,207", "$794,900", "$724,690"],
                        ["The Sky Towns", "2", "1,071", "$664,900", "$609,646"],
                        ["The Sky Towns", "2", "1,091", "$769,900", "$702,566"],
                        ["The Sky Towns", "2 + 1", "1,092", "$764,900", "$698,142"],
                        ["The Sky Towns", "2", "1,106", "$774,900", "$706,991"],
                        ["The Sky Towns", "2", "1,138", "$784,900", "$715,841"],
                        ["The Sky Towns", "2 + 1", "1,139", "$774,900", "$706,991"],
                        ["The Sky Towns", "3", "1,142", "$814,900", "$742,389"],
                        ["The Sky Towns", "3", "1,181", "$804,900", "$733,540"],
                        ["The Sky Towns", "3 + 1", "1,204", "$824,900", "$751,239"],
                        ["The Sky Towns", "3", "1,208", "$812,900", "$740,619"],
                        ["The Sky Towns", "3", "1,238", "$817,900", "$745,044"],
                    ]),
                    ("Block 6", [
                        ["The Flats", "1", "523", "$454,900", "$425,189"],
                        ["The Flats", "1", "530", "$464,900", "$433,571"],
                        ["The Garden Towns", "2", "952", "$602,900", "$554,779"],
                        ["The Garden Towns", "3", "1,118", "$702,900", "$643,274"],
                        ["The Garden Towns", "3", "1,164", "$749,900", "$684,867"],
                        ["The Garden Towns", "3", "1,207", "$804,900", "$733,540"],
                        ["The Sky Towns", "2", "1,071", "$722,900", "$660,973"],
                        ["The Sky Towns", "3", "1,077", "$767,900", "$700,796"],
                        ["The Sky Towns", "2", "1,091", "$782,900", "$714,071"],
                        ["The Sky Towns", "2", "1,106", "$787,900", "$718,496"],
                        ["The Sky Towns", "3", "1,137", "$797,900", "$727,345"],
                        ["The Sky Towns", "2", "1,138", "$797,900", "$727,345"],
                        ["The Sky Towns", "2 + 1", "1,139", "$787,900", "$718,496"],
                        ["The Sky Towns", "3", "1,142", "$827,900", "$753,894"],
                        ["The Sky Towns", "2 + 1", "1,155", "$787,900", "$718,496"],
                        ["The Sky Towns", "3", "1,208", "$827,900", "$753,894"],
                        ["The Sky Towns", "3", "1,212", "$827,900", "$753,894"],
                        ["The Sky Towns", "3", "1,215", "$837,900", "$762,743"],
                        ["The Sky Towns", "3", "1,238", "$862,900", "$784,867"],
                    ]),
                    ("Block 7", [
                        ["The Flats", "1", "472", "$424,900", "$400,042"],
                        ["The Garden Towns", "3", "1,118", "$677,900", "$621,150"],
                        ["The Garden Towns", "3", "1,164", "$739,900", "$676,018"],
                        ["The Sky Towns", "2", "1,091", "$757,900", "$691,947"],
                        ["The Sky Towns", "2", "1,138", "$772,900", "$705,221"],
                        ["The Sky Towns", "2 + 1", "1,155", "$772,900", "$705,221"],
                        ["The Sky Towns", "3", "1,208", "$812,900", "$740,619"],
                        ["The Sky Towns", "3", "1,212", "$812,900", "$740,619"],
                    ]),
                ],
            },
        ],
        "incentives_title": "Limited-time <em>purchaser incentives</em>",
        "incentives": [
            "Extended deposit structure: $5,000 at signing, 15% in total, with the last 5% not due until occupancy",
            "$0 capped development levies on every suite",
            "$0 assignment fee",
            "EV parking upgrades available",
            "Maintenance fees approx. $0.40 per sq ft (excludes hydro and water) &middot; parking $59.95/month &middot; locker $29.95/month",
            "Tentative first occupancy 2030",
        ],
        "deposit": {
            "title": "Deposit structure",
            "rows": [
                ("At signing", "$5,000"),
                ("30 days", "Balance to 5%"),
                ("365 days", "5%"),
                ("On occupancy", "5%"),
                ("Total", "15%"),
            ],
            "foot": "Cheques payable to Bennett Jones LLP, in trust. Limited-time offer; some "
                    "restrictions apply and the extended structure remains subject to vendor approval.",
        },
        # Percentage deposits worked out on two real price points from the September list.
        "deposit_example": {
            "signed": "2026-09-25",
            "payee": "Bennett Jones LLP, in trust",
            "schedules": [
                {"label": "One-bedroom Flat at $424,900",
                 "steps": [(0, 5000), (30, 16245), (365, 21245)],
                 "occupancy": 21245},
                {"label": "Three-bedroom Garden Town at $652,900",
                 "steps": [(0, 5000), (30, 27645), (365, 32645)],
                 "occupancy": 32645},
            ],
        },
        "commute": [
            ("At the door", "501 Queen streetcar &middot; Long Branch Loop"),
            ("Short walk", "Long Branch GO &mdash; about 25 min to Union"),
            ("Short walk", "Marie Curtis Park, the beach &amp; the Waterfront Trail"),
            ("Next door", "Dixie &amp; Lakeshore, across Etobicoke Creek"),
            ("About 5 min", "Sherway Gardens &middot; QEW / 427"),
            ("About 20 min", "Downtown Toronto"),
        ],
        "logos": [
            ("westshore-logo.png", "Westshore at Long Branch", 26),
            ("westshore-minto-logo.png", "Minto Communities", 26),
        ],
        "setting": {
            "image": "westshore-entrance",
            "image_alt": "Entrance to the hybrid stacked towns at Westshore",
            "eyebrow": "The setting",
            "title": "Long Branch, <em>one creek over</em>",
            "text": [
                "Long Branch is the lakeside village at Toronto&rsquo;s western edge &mdash; Etobicoke "
                "Creek and Marie Curtis Park on one side, Lake Shore West&rsquo;s cafés and shops "
                "on the other. Westshore sits between the GO line and the boulevard, so the "
                "Lakeshore West train, the 501 streetcar and the QEW are all a few minutes away.",
                "Inside the community, the blocks face a central park with a splash pad and "
                "playground, and the Sky Towns look out over the treetops to the lake and the "
                "downtown skyline.",
            ],
        },
        "site_plan": {
            "image": "westshore-siteplan",
            "alt": "Westshore Phase 1 site plan with blocks 1 to 16 numbered, Lake Shore Blvd W on the right",
            "title": "Sixteen blocks <em>around a park</em>",
            "ratio": "2000 / 917",
            "rows": [
                ("Blocks 1 &ndash; 7", "Hybrid stacks &mdash; The Heights (this price list covers 1, 2, 6 &amp; 7)"),
                ("Blocks 8 &ndash; 9", "Traditional towns"),
                ("Blocks 13 &ndash; 16", "Stacked towns along Lake Shore"),
                ("Centre", "Park with splash pad, playground &amp; lawn"),
                ("East", "Lake Shore Blvd W &middot; 501 streetcar"),
                ("West", "Lakeshore West GO corridor &middot; Long Branch station"),
            ],
        },
        "gallery_title": "Renderings",
        "gallery": [
            ("westshore-rooftop", "The Sky Towns: private rooftop terrace with the skyline in view"),
            ("westshore-park-summer", "The central park in summer"),
            ("westshore-sky-living", "The Sky Towns: kitchen and living"),
            ("westshore-garden-living", "The Garden Towns: kitchen and living, opening to the patio"),
            ("westshore-flats-living", "The Flats: kitchen and living"),
            ("westshore-flats-bedroom", "The Flats: primary bedroom with balcony view"),
            ("westshore-sky-ensuite", "The Sky Towns: primary ensuite"),
            ("westshore-park-winter", "The central park in winter"),
            ("westshore-aerial", "Westshore from above, looking east to downtown Toronto"),
            ("westshore-outdoor-amenity", "Outdoor amenity terrace"),
            ("westshore-sky-workspace", "The Sky Towns: workspace"),
        ],
        "cta_line": "Want the floor plans and current incentives?",
        "source": "Minto Communities &mdash; The Heights hybrid stacks price list (Blocks 1, 2, 6 "
                  "and 7) and purchaser incentives sheet, September 2026.",
        "card": {
            "image": "westshore-hero",
            "image_alt": "Westshore at Long Branch, The Heights exterior rendering",
            "flag": ("Now selling &middot; 2030 occupancy", ""),
            "location": "3526 Lake Shore Blvd W &middot; Long Branch",
            "specs": [("Size", "472 &ndash; 1,238 sq ft"), ("Bedrooms", "1 &ndash; 3 + den"),
                      ("Storeys", "5-storey hybrid stacks"), ("Outdoor", "Terraces, patios &amp; balconies")],
            "price": "$424,900",
        },
        "compare": {
            "short": "Westshore at Long Branch", "builder": "Minto",
            "price": "$424,900<span class=\"cmp-mini\">$400,042 net of HST rebate</span>",
            "ceiling": "$862,900<span class=\"cmp-mini\">3-bed Sky Town, 1,238 sq ft</span>",
            "size": "472 &ndash; 1,238 sq ft", "ppsf": "~$900",
            "beds": "1 &ndash; 3 + den",
            "storeys": "5-storey hybrid stacks with elevator<br>Flats, Garden &amp; Sky Towns",
            "parking": "Underground &middot; $59.95/mo<br>EV upgrades available",
            "outdoor": "Rooftop terraces on Sky Towns<br>Patios &amp; balconies",
            "deposit": "15% total<br>$5,000 at signing &middot; 5% at occupancy",
            "occupancy": "2030 (tentative)",
            "fees": "~$0.40/sq ft + hydro &amp; water<br>Locker $29.95/mo",
            "incentive": "$0 development levies &middot; $0 assignment fee",
            "homes": "7 hybrid-stack blocks<br>1, 2, 6 &amp; 7 on the current list",
            "dated": "the Westshore Heights price list dated September 2026",
        },
    },
    "exhale-towns": {
        "name": "Exhale Townhome Collection",
        "builder": "Brixen Developments",
        "tagline": "Two-storey towns at the base of Exhale.",
        "address": "1381 Lakeshore Rd E, Mississauga",
        "area": "Lakeshore &amp; Dixie",
        "hero": "exhale-towns-hero",
        "hero_alt": "Exhale Townhome Collection exterior rendering",
        "meta": "Exhale Townhome Collection by Brixen Developments at 1381 Lakeshore Rd E, "
                "Mississauga. Eleven two-storey townhome plans, 945&ndash;1,710 sq ft, "
                "from $708,750 with 2026 occupancy.",
        "facts": [
            ("From", "$708,750"),
            ("Size", "945 &ndash; 1,710 sq ft"),
            ("Bedrooms", "2 &ndash; 3 + den"),
            ("Storeys", "2"),
            ("Plans", "11 towns + 4 suites"),
            ("Occupancy", "2026"),
        ],
        "intro": [
            "The Townhome Collection sits at grade beneath Exhale on Lakeshore Road "
            "East at Dixie &mdash; directly across from Lakeshore Park, a short walk "
            "from the water, and three minutes from Dixie Outlet Mall.",
            "Eleven two-storey plans from 945 to 1,710 sq ft, with private patios and "
            "access to the full Exhale amenity floor. The earliest occupancy of the "
            "townhome communities in this neighbourhood.",
        ],
        # Plan cards lead the page; the drawings are the builder's own plan cards.
        "plans": "scripts/manifests/exhale-plans.json",
        "plans_only_priced": True,
        "plans_gate": False,
        "plans_ratio": "4 / 5",
        "plans_price_label": "Promotional price",   # the table's price column is the promo price, not list
        "plans_group_by": "type",
        "plans_type_order": ["Townhome", "Terrace suite", "Penthouse"],
        "plans_type_labels": {"Townhome": "Townhome Collection", "Terrace suite": "Terrace Collection suites",
                              "Penthouse": "Penthouse Collection"},
        "plans_type_chips": {"Townhome": "Townhomes", "Terrace suite": "Terrace suites", "Penthouse": "Penthouse"},
        "plans_title": "11 townhomes, 3 terrace suites <em>and the Valencia penthouse</em>",
        "plans_intro": "Every two-storey plan in the collection, from the 920 sq ft TH-02 to the 1,710 sq ft "
                       "TH-08, at the current promotional price &mdash; plus three Terrace Collection suites "
                       "upstairs with oversized outdoor space, and The Valencia, the 1,245 sq ft penthouse on "
                       "the 11th floor with a 650 sq ft terrace.",
        "plans_note": "Plans and pricing from the Exhale Townhome Collection plan set and current promotional "
                      "price list; the townhome list price is $1,000 per sq ft and the promotional price is 25% off. "
                      "The terrace suites and The Valencia are priced from the Exhale suite and penthouse lists. "
                      "*Net of the estimated GST/HST rebate, which applies only if the purchaser qualifies. Layouts "
                      "and dimensions are approximate and subject to change without notice. E.&amp;O.E.",
        "order": ["overview", "plans", "incentives", "gallery", "pricing", "nearby"],
        "tables": [
            {
                "title": "Floor plans &amp; pricing",
                "note": "Promotional pricing shown against the original list price. "
                        "HST rebate value is the estimated net after rebate.",
                "cols": ["Plan", "Sq ft", "List price", "Promotional price", "After HST rebate"],
                "plan_cols": {"model": 0, "sqft": 1, "price": 3, "net": 4},
                "groups": [("Townhome Collection", [
                    ["TH-05", "945", "$945,000", "$708,750", "$616,612"],
                    ["TH-03", "1,005", "$1,005,000", "$753,750", "$655,762"],
                    ["TH-02", "1,018", "$1,018,000", "$763,500", "$664,245"],
                    ["TH-09", "1,020", "$1,020,000", "$765,000", "$665,550"],
                    ["TH-11", "1,055", "$1,055,000", "$791,250", "$688,388"],
                    ["TH-12", "1,065", "$1,065,000", "$798,750", "$694,912"],
                    ["TH-01", "1,265", "$1,265,000", "$948,750", "$825,412"],
                    ["TH-10", "1,310", "$1,310,000", "$982,500", "$854,775"],
                    ["TH-07", "1,430", "$1,430,000", "$1,072,500", "$933,075"],
                    ["TH-06", "1,485", "$1,485,000", "$1,113,750", "$968,962"],
                    ["TH-08", "1,710", "$1,710,000", "$1,282,500", "$1,115,775"],
                ]), ("Terrace Collection suites", [
                    ["Suite 2A+D", "840", "$1,008,000", "$882,000", "$793,800"],
                    ["Suite 3B", "870", "$1,044,000", "$913,500", "$822,150"],
                    ["Suite 3C", "925", "$1,110,000", "$971,250", "$874,125"],
                ]), ("Penthouse Collection", [
                    ["The Valencia (PH 02)", "1,245", "$1,680,750", "$1,369,500", "$1,232,550"],
                ])],
            },
        ],
        "incentives": [
            "Promotional pricing on every remaining town plan",
            "HST rebate value reflected in the pricing above",
            "2026 occupancy &mdash; the earliest of the townhome communities here",
            "Full access to the Exhale amenity floor, gym and rooftop",
        ],
        "deposit": None,
        "commute": [
            ("Across the street", "Lakeshore Park"),
            ("3 min", "Dixie Outlet Mall"),
            ("Nearby", "Dixie GO Station"),
            ("Planned", "Lakeshore MiWay BRT and LRT"),
        ],
        "gallery": [
            ("exhale-towns-suite", "Exhale Townhome Collection interior"),
            ("exhale-aerial", "Aerial view of Exhale on Lakeshore"),
            ("exhale-siteplan", "Exhale Townhome Collection site plan"),
        ],
        "source": "Current Exhale promotional pricing and the Exhale Townhome Collection plan set.",
        "card": {
            "image": "exhale-towns-hero",
            "image_alt": "Exhale Townhome Collection exterior rendering",
            "flag": ("2026 occupancy", ""),
            "location": "1381 Lakeshore Rd E &middot; Lakeshore &amp; Dixie",
            "specs": [("Size", "945 &ndash; 1,710 sq ft"), ("Bedrooms", "2 &ndash; 3 + den"),
                      ("Storeys", "2 &middot; At-grade"), ("Plans", "11 available")],
            "price": "$708,750",
        },
        "compare": {
            "short": "Exhale Town Collection", "builder": "Brixen",
            "price": "$708,750", "ceiling": "$1,282,500",
            "size": "945 &ndash; 1,710 sq ft", "ppsf": "~$750",
            "beds": "2 &ndash; 3 + den", "storeys": "2-storey at-grade",
            "parking": "See sales office", "outdoor": "Patio",
            "deposit": "See sales office",
            "occupancy": "<span class=\"hi\">2026 &mdash; earliest</span>",
            "fees": "See sales office",
            "incentive": "Promotional pricing &middot; HST rebate priced in",
            "homes": "11 town plans",
            "dated": "current Exhale promotional pricing",
        },
    },

    # -- 8 Temple (Liberty Village / Toronto Waterfront West) -- a condo page built the same
    # way as the townhome pages; it hangs off the Liberty Village hub, not Dixie & Lakeshore.
    "8-temple": {
        "name": "8 Temple",
        "builder": "Curated Properties",
        "hub": {"name": "Liberty Village", "href": "../neighbourhoods/liberty-village.html",
                "extra_label": "All Liberty Village plans",
                "extra_href": "../neighbourhoods/liberty-village.html#floor-plans"},
        "status": "Now selling &middot; Promo pricing",
        "status_kind": "live",
        "tagline": "A modern sanctuary rising in Toronto Waterfront West, from $589,900.",
        "address": "8 Temple Avenue, Toronto M6K 1C8 &middot; Exhibition &amp; Liberty Village",
        "area": "Toronto Waterfront West",
        "hero": "8-temple-hero",
        "hero_alt": "8 Temple by Curated Properties, exterior rendering",
        "meta": "8 Temple by Curated Properties: 229 suites at 8 Temple Avenue in Toronto Waterfront West, "
                "beside Liberty Village. 29 floor plans from 477 to 2,156 sq ft, one to three bedrooms, "
                "promo pricing from $589,900 with HST included. Rooftop sauna, fitness studio and lounge. "
                "Early 2029 occupancy.",
        "facts": [
            ("From", "$589,900*"),
            ("Size", "477 &ndash; 2,156 sq ft"),
            ("Bedrooms", "1 &ndash; 3"),
            ("Suites", "229"),
            ("Deposit", "20% over 540 days"),
            ("Occupancy", "Early 2029"),
        ],
        "intro": [
            "8 Temple is a 229-suite building by Curated Properties on Temple Avenue, just off Dufferin "
            "Street, on the quiet edge of Liberty Village where Toronto Waterfront West meets the "
            "Exhibition grounds. The interiors come from the design team behind the Ritz-Carlton and "
            "St. Regis Toronto, and the rooftop is the centrepiece: a residents&rsquo; lounge and "
            "kitchen, a fitness studio with the CN Tower in its windows, and a sauna facing the lake.",
            "Twenty-nine layouts run from a 477 sq ft one bedroom plus den to combined suites of up to "
            "2,156 sq ft with water views. Most suites carry a promotional price, applied as a credit "
            "on closing, and HST is included in the purchase price. Occupancy is estimated for early 2029.",
        ],
        "plans": "scripts/manifests/8-temple-plans.json",
        "plans_only_priced": True,
        "plans_gate": False,
        "plans_ratio": "1 / 1",
        "plans_title": "29 plans on the <em>promo price list</em>",
        "plans_intro": "Every layout currently offered, from the 477 sq ft one bedroom plus den to the "
                       "2,156 sq ft combined suite. Most carry a promotional price, applied as a credit "
                       "on closing, and HST is included.",
        "plans_price_label": "List price",
        "plans_promo_label": "Promo price",
        "plans_note": "Plans from the Curated Properties floor plan set; prices from the 8 Temple promo price "
                      "list, 2026, with additional suites priced September 2026. *Net figure is an estimate "
                      "of the promo price less the HST rebate (10%) for eligible buyers; HST is included in "
                      "the purchase price. Combined suites are open to offers. Layouts and dimensions are "
                      "approximate and subject to change without notice. E.&amp;O.E.",
        "order": ["overview", "plans", "incentives", "gallery", "video", "pricing", "register",
                  "setting", "site_plan", "nearby"],
        "register": {
            "title": "Have a suite <em>in mind?</em>",
            "text": "Leave your number and Nikhil will confirm which suites are still available at the "
                    "promo price and walk you through the deposit. No pressure, no spam.",
            "button": "Check availability",
            "hero_button": "See floor plans &amp; prices",
            "hero_href": "#floor-plans",
            "done_title": "Got it.",
            "done_text": "Nikhil will be in touch shortly. Sooner? Call or text "
                         "<a href=\"tel:6479240848\">647-924-0848</a>.",
        },
        "pricing_title": "Promo <em>price list</em>",
        "tables": [
            {
                "title": "All 29 suites",
                "note": "List and promo prices from the 8 Temple promo price list, 2026; the 700, 724 and "
                        "980 sq ft suites were priced by the sales team in September 2026. The promo "
                        "discount is applied as a credit on closing; floor and exterior space premiums "
                        "apply. *Estimated promo price less the 10% HST rebate for eligible buyers. "
                        "Combined suites are open to offers. Subject to change without notice. E.&amp;O.E.",
                "cols": ["Model", "Type", "Floor", "Exposure", "Sq ft", "Outdoor", "List price",
                         "Promo price", "Net of HST rebate*"],
                "plan_cols": {"model": 0, "sqft": 4, "price": 7, "net": 8, "was": 6},
                "groups": [
                    ("One bedroom &amp; one + den", [
                        ["Plan 477", "1 bed + den &middot; 1 bath", "1st", "North", "477", "143", "$719,900", "$589,900", "$530,910"],
                        ["Plan 489", "1 bed + den &middot; 1 bath", "1st", "North", "489", "143", "$719,900", "$589,900", "$530,910"],
                        ["Plan 506", "1 bed &middot; 1 bath", "2nd", "East", "506", "55", "$714,900", "$594,900", "$535,410"],
                        ["Plan 527", "1 bed &middot; 1 bath", "2nd", "East", "527", "55", "$724,900", "$599,900", "$539,910"],
                        ["Plan 563", "1 bed + den &middot; 1 bath", "13th", "North", "563", "100", "$829,900", "$739,900", "$665,910"],
                        ["Plan 638", "1 bed + den &middot; 2 bath", "5th", "North", "638", "100", "$884,900", "$804,900", "$724,410"],
                        ["Plan 647", "1 bed + den &middot; 2 bath", "5th", "North", "647", "100", "$899,900", "$819,900", "$737,910"],
                        ["Plan 650", "1 bed + den &middot; 2 bath", "5th", "North", "650", "100", "$899,900", "$819,900", "$737,910"],
                    ]),
                    ("Two bedroom &amp; two + den", [
                        ["Plan 677", "2 bed", "2nd", "South", "677", "50", "$934,900", "$799,900", "$719,910"],
                        ["Plan 700", "2 bed &middot; 2 bath", "13th", "North West", "700", "229", "$1,024,000", "&mdash;", "$921,600"],
                        ["Plan 707", "2 bed", "3rd", "South", "707", "50", "$959,900", "$839,900", "$755,910"],
                        ["Plan 724", "2 bed &middot; 2 bath", "6th &ndash; 9th", "North West", "724", "100", "$989,000", "&mdash;", "$890,100"],
                        ["Plan 726", "2 bed", "2nd", "South", "726", "50", "$974,900", "$874,900", "$787,410"],
                        ["Plan 797", "2 bed + den", "3rd", "South", "797", "50", "$1,064,900", "$964,900", "$868,410"],
                        ["Plan 820", "2 bed", "3rd", "South", "820", "50", "$1,074,900", "$974,900", "$877,410"],
                        ["Plan 821", "2 bed + den", "2nd", "South", "821", "50", "$1,069,900", "$969,900", "$872,910"],
                        ["Plan 842", "2 bed + den", "3rd", "South", "842", "50", "$1,094,900", "$994,900", "$895,410"],
                        ["Plan 845", "2 bed + den", "4th", "South", "845", "50", "$1,114,900", "$1,014,900", "$913,410"],
                        ["Plan 858", "2 bed", "2nd", "South West", "858", "50", "$1,129,900", "$1,029,900", "$926,910"],
                        ["Plan 883", "2 bed + den", "1st", "South", "883", "202", "$1,164,900", "$1,064,900", "$958,410"],
                        ["Plan 890", "2 bed + den", "2nd", "South", "890", "50", "$1,114,900", "$1,014,900", "$913,410"],
                        ["Plan 894", "2 bed + den", "2nd", "South", "894", "50", "$1,114,900", "$1,014,900", "$913,410"],
                        ["Plan 912", "2 bed + den", "4th", "South", "912", "50", "$1,164,900", "$1,064,900", "$958,410"],
                        ["Combo 901 + 919", "2 bed + den &middot; combined", "9th", "South", "1,358", "196", "$1,949,800", "Open to offers", "&mdash;"],
                        ["Combo 901 + 919 B", "2 bed + den &middot; combined, layout B", "9th", "South", "1,358", "196", "$1,949,800", "Open to offers", "&mdash;"],
                    ]),
                    ("Three bedroom &amp; three + den", [
                        ["Plan 980", "3 bed &middot; 2 bath", "5th, 10th &ndash; 12th", "North West", "980", "100", "$1,230,000", "&mdash;", "$1,107,000"],
                        ["Combo 916 + 917", "3 bed &middot; combined", "9th", "North", "1,397", "327", "$2,039,800", "Open to offers", "&mdash;"],
                        ["Combo 1117 + 1118", "3 bed + den &middot; combined", "11th", "South", "1,940", "387", "$2,829,800", "Open to offers", "&mdash;"],
                        ["Combo 1016 + 1017", "3 bed &middot; combined", "10th", "North, East &amp; South", "2,156", "518", "$3,139,900", "Open to offers", "&mdash;"],
                    ]),
                ],
            },
            {
                "title": "Fees, parking &amp; occupancy",
                "compact": True,
                "note": "From the 8 Temple promo price list, 2026. Hydro and water are individually metered.",
                "cols": ["Item", "Detail"],
                "groups": [("", [
                    ["Maintenance fees", "Estimated at $0.68 per sq ft per month"],
                    ["Parking", "$125,000, EV-ready &middot; available for suites 771 sq ft and larger"],
                    ["Parking maintenance", "$99.95 per month"],
                    ["Locker", "By waitlist &middot; $29.95 per month"],
                    ["Smart home system &amp; bulk high-speed internet", "$64 per month"],
                    ["HST", "Included in the purchase price*"],
                    ["Occupancy", "Estimated early 2029"],
                    ["Presentation gallery", "171 East Liberty Street, Suite 140"],
                ])],
            },
        ],
        "incentives_title": "What&rsquo;s <em>included</em>",
        "incentives": [
            "HST included in the purchase price",
            "Promotional pricing on most suites, applied as a credit on closing",
            "Extended deposit: $10,000 with the offer, then 20% spread over 540 days and occupancy",
            "EV-ready parking available for suites 771 sq ft and larger",
            "Smart home system with bulk high-speed internet",
            "Combined suites up to 2,156 sq ft, open to offers",
        ],
        "deposit": {
            "title": "Deposit structure",
            "rows": [
                ("With the offer", "$10,000"),
                ("30 days", "Balance to 5%"),
                ("180 days", "2.5%"),
                ("365 days", "2.5%"),
                ("540 days", "5%"),
                ("On occupancy", "5%"),
                ("Total", "20%"),
            ],
            "foot": "Extended deposit structure from the 8 Temple promo price list. The promo discount is "
                    "applied as a credit on closing; floor and exterior space premiums apply.",
        },
        "commute": [
            ("At the door", "Dufferin 29 bus &middot; King St W streetcar a few minutes north"),
            ("About 10 min walk", "Liberty Village shops and restaurants on East Liberty St"),
            ("About 15 min walk", "Exhibition GO &middot; future Ontario Line station"),
            ("About 10 min walk", "Lake Ontario, Marilyn Bell Park &amp; the Martin Goodman Trail"),
            ("About 5 min drive", "Gardiner Expressway via Jameson or Dufferin"),
            ("About 10 min", "Union Station by GO train from Exhibition"),
        ],
        "video": {
            "id": "Q2veMjfbQqE", "start": 50,
            "eyebrow": "Video",
            "title": "The view from <em>the suites</em>",
        },
        "setting": {
            "image": "8-temple-sauna",
            "image_alt": "Rooftop sauna at 8 Temple, facing the lake",
            "eyebrow": "Amenities",
            "title": "A rooftop <em>facing the lake</em>",
            "text": [
                "The rooftop is the centrepiece of 8 Temple: a residents&rsquo; lounge and kitchen for "
                "entertaining, an outdoor terrace, a fitness studio with the CN Tower framed in its "
                "windows, and a sauna that looks out over Lake Ontario.",
                "Downstairs, an archway entrance leads into the lobby and lobby lounge, with a kids&rsquo; "
                "room for families. Suites are finished by the team behind the Ritz-Carlton and "
                "St. Regis Toronto.",
            ],
        },
        "site_plan": {
            "image": "8-temple-rooftop-plan",
            "ratio": "5000 / 2273",
            "alt": "8 Temple rooftop amenity plan",
            "title": "Two amenity floors, <em>ground and rooftop</em>",
            "side_title": "What&rsquo;s where",
            "rows": [
                ("Rooftop", "Lounge, kitchen and outdoor terrace"),
                ("Rooftop", "Fitness studio with CN Tower views"),
                ("Rooftop", "Sauna facing the lake"),
                ("Ground floor", "Archway entrance, lobby and lobby lounge"),
                ("Ground floor", "Kids&rsquo; room"),
                ("Suites", "Combined suites on the 9th, 10th and 11th floors"),
                ("Presentation gallery", "171 East Liberty Street, Suite 140"),
            ],
        },
        "gallery_title": "Renderings &amp; <em>amenities</em>",
        "gallery": [
            ("8-temple-hero-1", "8 Temple from the street"),
            ("8-temple-archway", "The archway entrance"),
            ("8-temple-lobby", "Lobby"),
            ("8-temple-lobby-lounge", "Lobby lounge"),
            ("8-temple-rooftop-exterior", "Rooftop amenity terrace"),
            ("8-temple-rooftop-lounge", "Rooftop lounge"),
            ("8-temple-rooftop-kitchen", "Rooftop kitchen"),
            ("8-temple-fitness", "Rooftop fitness studio with CN Tower views"),
            ("8-temple-sauna", "Rooftop sauna facing the lake"),
            ("8-temple-kids", "Kids&rsquo; room"),
            ("8-temple-living-east", "Living and dining, east-facing suite"),
            ("8-temple-living-south", "Living and dining, south-facing suite"),
            ("8-temple-bathroom", "Suite bathroom"),
            ("8-temple-ground-plan", "Ground floor amenity plan"),
        ],
        "nearby_title": "More in <em>Liberty Village</em>",
        "nearby": [
            {"href": "../neighbourhoods/liberty-village.html", "image": "8-temple-archway",
             "alt": "Liberty Village", "label": "The neighbourhood", "name": "All Liberty Village plans"},
        ],
        "cta_line": "Let&rsquo;s talk suites.",
        "source": "Curated Properties promo price list and floor plan set for 8 Temple, 2026, plus suite "
                  "pricing supplied by the sales team in September 2026.",
        # Links shared from the previous version of this page (?plan=t-7) still open the right drawing.
        "plan_aliases": dict(
            [("t-%d" % (i + 1), str(s)) for i, s in enumerate(
                [477, 489, 506, 527, 563, 638, 647, 650, 677, 707, 726, 797, 820, 821, 842, 845, 858, 883, 890, 894, 912])]
            + [("t-22", "700"), ("t-23", "724"), ("t-24", "980"), ("t-combo1", "901-919"), ("t-combo1b", "901-919-b"),
               ("t-combo2", "916-917"), ("t-combo5", "1117-1118"), ("t-combo6", "1016-1017")]),
    },

    # -- Exhale Residences (the condo tower above the Townhome Collection) -- featured suites first,
    # then renderings, then every other plan; the drawings reuse the ladders already on disk.
    "50-scollard": {
        "name": "50 Scollard",
        "builder": "Lanterra Developments",
        "hub": {"name": "Yorkville", "href": "../neighbourhoods/yorkville.html",
                "extra_label": "All Yorkville plans",
                "extra_href": "../neighbourhoods/yorkville.html"},
        "status": "Now selling &middot; Client promotion",
        "status_kind": "live",
        "tagline": "Norman Foster&rsquo;s 64-residence tower in the heart of Yorkville, from $3,341,900.",
        "address": "50 Scollard Street, Toronto &middot; Bay &amp; Scollard, Yorkville",
        "area": "Yorkville",
        "hero": "50-scollard-hero",
        "hero_alt": "Dining room at 50 Scollard, interiors by Studio Munge",
        "meta": "50 Scollard by Lanterra Developments: a 41-storey, 64-residence tower in Yorkville designed by "
                "Foster + Partners with interiors by Studio Munge. 14 floor plans from 1,209 to 5,190 sq ft, "
                "one bedroom plus den to three bedrooms, from $3,341,900. Full price list and floor plans.",
        "facts": [
            ("From", "$3,341,900"),
            ("Size", "1,209 &ndash; 5,190 sq ft"),
            ("Bedrooms", "1 + den &ndash; 3"),
            ("Residences", "64 &middot; 41 storeys"),
            ("Deposit", "$25K, then 17.5%"),
            ("Occupancy", "2026"),
        ],
        "intro": [
            "50 Scollard is a 41-storey tower of only 64 residences at Bay and Scollard in Yorkville, "
            "designed by Foster + Partners with interiors by Studio Munge.",
        ],
        "about_rows": [
            ("Developer", "Lanterra Developments"),
            ("Architect", "Foster + Partners (Norman Foster)"),
            ("Interiors", "Studio Munge &middot; landscape by Stoss"),
            ("Building", "41 storeys &middot; only 64 residences"),
            ("Ceilings", "10&rsquo;2&rdquo; &middot; floor-to-ceiling windows"),
            ("Arrival", "Porte-coch&egrave;re off Bay St &middot; 24-hour valet &amp; concierge"),
            ("Some suites", "Direct elevator access"),
            ("Parking", "1 valet spot included"),
            ("Occupancy", "Projected Q1 2026"),
        ],
        "plans": "scripts/manifests/50-scollard-plans.json",
        "plans_only_priced": True,
        "plans_gate": False,
        "plans_ratio": "3 / 2",
        "plans_title": "14 residences on the <em>price list</em>",
        "plans_intro": "Every residence on the current price list, from the 1,209 sq ft one bedroom plus den to the "
                       "5,190 sq ft full-floor penthouse on the 28th floor.",
        "plans_price_label": "From",
        "plans_note": "Plans from the 50 Scollard floor plan set; prices from the starting-from price list dated "
                      "December 1, 2025. Prices are starting points and vary by floor. Layouts and dimensions are "
                      "approximate and subject to change without notice. E.&amp;O.E.",
        "order": ["plans", "overview", "incentives", "gallery", "pricing", "register", "setting",
                  "site_plan", "nearby"],
        "register": {
            "title": "Interested in <em>50 Scollard?</em>",
            "text": "Leave your number and Nikhil will confirm what is still available, the floor premiums, "
                    "and arrange a private viewing. No pressure, no spam.",
            "button": "Check availability",
            "hero_button": "See floor plans &amp; prices",
            "hero_href": "#floor-plans",
            "done_title": "Got it.",
            "done_text": "Nikhil will be in touch shortly. Sooner? Call or text "
                         "<a href=\"tel:6479240848\">647-924-0848</a>.",
        },
        "pricing_title": "Starting-from <em>price list</em>",
        "tables": [
            {
                "title": "All 14 residences",
                "note": "Starting-from prices from the 50 Scollard price list, December 1, 2025. Penthouse sizes "
                        "exclude 510 sq ft of outdoor space. Subject to change without notice. E.&amp;O.E.",
                "cols": ["Model", "Type", "Levels", "Sq ft", "Exposure", "From"],
                "plan_cols": {"model": 0, "sqft": 3, "price": 5},
                "groups": [
                    ("One bedroom + den", [
                        ["Suite 6-7 JN", "1 bed + den / 2 bed", "6&ndash;7", "1,209", "West", "$3,341,900"],
                        ["Suite 20-22 BN", "1 bed + den", "20&ndash;22", "1,293", "West", "$3,675,900"],
                        ["Suite 6 HN", "1 bed + den", "6", "1,393", "West", "$3,659,900"],
                    ]),
                    ("Two bedroom", [
                        ["Suite 13-14 &amp; 17 FN", "2 bed", "13&ndash;14, 17", "1,306", "East / West", "$3,501,900"],
                        ["Suite 7 HN", "2 bed", "7", "1,393", "West", "$3,709,900"],
                        ["Suite 6-8 IN", "2 bed + den", "6&ndash;8", "1,425", "East / West", "$3,763,900"],
                        ["Suite 5 AN", "2 bed", "5", "1,793", "East / West", "$4,549,900"],
                        ["Suite 36 DS", "2 bed", "36", "2,414", "East / West", "$7,951,900"],
                    ]),
                    ("Three bedroom", [
                        ["Suite 40 AN", "3 bed &middot; duplex", "40&ndash;41", "1,453", "East / West", "$4,796,900"],
                        ["Suite 23-25 AN", "3 bed", "23&ndash;25", "2,166", "East / West", "$5,620,900"],
                        ["Suite 14 BF", "3 bed", "14", "2,620", "East / West", "$6,995,900"],
                        ["Suite 21 BN + AS", "3 bed", "21&ndash;22", "2,649", "West", "$7,089,900"],
                    ]),
                    ("Full-floor penthouses", [
                        ["Suite 35 N", "3 bed &middot; + 510 sq ft outdoor", "35", "3,451", "East / West", "$12,295,900"],
                        ["Suite 28 N", "3 bed &middot; + 510 sq ft outdoor", "28", "5,190", "East / West", "$18,318,900"],
                    ]),
                ],
            },
            {
                "title": "Fees, parking &amp; occupancy",
                "compact": True,
                "note": "From the 50 Scollard information package, December 1, 2025.",
                "cols": ["Item", "Detail"],
                "groups": [("", [
                    ["Maintenance fees", "$1.12 per sq ft per month, plus hydro, water &amp; gas"],
                    ["Property taxes", "Approx. 0.77% of the purchase price per year"],
                    ["Parking", "1 valet spot included"],
                    ["Occupancy", "Projected Q1 2026"],
                ])],
            },
        ],
        "incentives_title": "Client <em>promotion</em>",
        "incentives": [
            "Special deposit structure: $25,000 on signing, then 17.5% in total",
            "Right to lease during interim occupancy",
            "$0 assignment fee",
            "One valet parking spot included",
        ],
        "deposit": {
            "title": "Special deposit structure",
            "rows": [
                ("On signing", "$25,000"),
                ("30 days", "Balance to 5%"),
                ("90 days", "5%"),
                ("30 days before occupancy", "7.5%"),
                ("Total", "17.5%"),
            ],
            "foot": "Client promotion from the 50 Scollard information package, December 1, 2025. Promotions "
                    "may change or end without notice.",
        },
        "commute": [
            ("At the door", "Yorkville Village, Hazelton Lanes &amp; the Bloor St boutiques"),
            ("About 5 min walk", "Bay station (Line 2)"),
            ("About 10 min walk", "Bloor&ndash;Yonge station (Lines 1 &amp; 2)"),
            ("About 10 min walk", "Royal Ontario Museum &amp; Royal Conservatory"),
            ("About 15 min walk", "Queen&rsquo;s Park &amp; the University of Toronto"),
            ("About 15 min", "Union Station by subway"),
        ],
        "setting": {
            "image": "50-scollard-pool",
            "image_alt": "Indoor/outdoor pool at 50 Scollard",
            "eyebrow": "Amenities",
            "title": "Five-star living, <em>every day</em>",
            "text": [
                "A heated indoor/outdoor pool, a European-style water circuit with whirlpool, sauna and steam "
                "room, and a fitness centre with a dedicated yoga studio.",
                "A private dining room with a chef&rsquo;s kitchen, a tasting room for a curated wine and spirits "
                "collection, 24-hour concierge and valet, and a private porte-coch&egrave;re off Bay Street.",
            ],
        },
        "site_plan": {
            "image": "50-scollard-amenity-plan",
            "ratio": "1200 / 739",
            "alt": "50 Scollard amenity floor plan",
            "title": "The amenity <em>floor</em>",
            "side_title": "What&rsquo;s where",
            "rows": [
                ("Pool", "Heated indoor/outdoor pool"),
                ("Water circuit", "Whirlpool, sauna &amp; steam room"),
                ("Fitness", "Fitness centre &amp; yoga studio"),
                ("Dining", "Private dining room &amp; chef&rsquo;s kitchen"),
                ("Wine", "Tasting room &amp; wine vault"),
                ("Arrival", "Porte-coch&egrave;re, 24-hour valet &amp; concierge"),
            ],
        },
        "gallery_title": "Renderings &amp; <em>interiors</em>",
        "gallery": [
            ("50-scollard-exterior", "50 Scollard from Bay Street"),
            ("50-scollard-lobby", "Lobby"),
            ("50-scollard-porte-cochere", "Porte-coch&egrave;re"),
            ("50-scollard-dining", "Dining room"),
            ("50-scollard-kitchen", "Kitchen"),
            ("50-scollard-terrace", "Living room and terrace"),
            ("50-scollard-ensuite", "Primary ensuite"),
            ("50-scollard-ensuite-2", "Primary ensuite and dressing room"),
            ("50-scollard-pool", "Indoor/outdoor pool"),
        ],
        "nearby_title": "More in <em>Yorkville</em>",
        "nearby": [
            {"href": "../neighbourhoods/yorkville.html", "image": "50-scollard-exterior",
             "alt": "Yorkville", "label": "The neighbourhood", "name": "All Yorkville plans"},
        ],
        "cta_line": "Let&rsquo;s talk residences.",
        "source": "Lanterra Developments starting-from price list, floor plan set and information package for "
                  "50 Scollard, December 1, 2025.",
        "plan_aliases": {"23-25an-b": "23-25an"},
    },
    "exhale": {
        "name": "Exhale Residences",
        "builder": "Brixen Developments",
        "status": "Promo pricing &middot; 2026 occupancy",
        "status_kind": "live",
        "tagline": "Boutique lakeside living across from Lakeshore Park, from $409,500.",
        "address": "1381 Lakeshore Rd E, Mississauga &middot; Lakeshore &amp; Dixie",
        "area": "Lakeshore &amp; Dixie",
        "hero": "exhale-hero",
        "hero_alt": "Exhale Residences on Lakeshore, aerial rendering of the terraces",
        "meta": "Exhale Residences by Brixen Developments at 1381 Lakeshore Rd E, Mississauga: 88 suite plans "
                "from 390 to 1,515 sq ft, bachelor to three bedroom plus the Penthouse Collection, at promotional "
                "prices from $409,500 with 2026 occupancy. Directly across from Lakeshore Park.",
        "facts": [
            ("From", "$409,500*"),
            ("Size", "390 &ndash; 1,515 sq ft"),
            ("Bedrooms", "Bachelor &ndash; 3"),
            ("Suites", "284+"),
            ("Storeys", "11"),
            ("Occupancy", "2026"),
        ],
        "intro": [
            "Exhale Residences is an 11-storey boutique building by Brixen Developments on Lakeshore Road "
            "East at Dixie, directly across from Lakeshore Park at the border of Etobicoke and Mississauga. "
            "Suites face the lake to the south and the golf course to the north.",
            "Eighty-eight layouts run from a 390 sq ft bachelor to the 1,515 sq ft Aveline penthouse, every "
            "one at a promotional price with the HST rebate priced in, and occupancy is 2026 &mdash; the "
            "earliest in the neighbourhood. The Townhome Collection sits at grade beneath the tower.",
        ],
        "plans": "scripts/manifests/exhale-suites.json",
        "plans_only_priced": True,
        "plans_gate": False,
        "plans_ratio": "4 / 5",
        "plans_group_by": "type",
        "plans_type_order": ["Bachelor", "1 bedroom", "2 bedroom", "3 bedroom", "Penthouse"],
        "plans_type_labels": {"Bachelor": "Bachelor suites", "1 bedroom": "One bedroom &amp; one + den",
                              "2 bedroom": "Two bedroom &amp; two + den", "3 bedroom": "Three bedroom",
                              "Penthouse": "Penthouse Collection"},
        "plans_type_chips": {"Bachelor": "Bachelor", "1 bedroom": "1 bed", "2 bedroom": "2 bed", "3 bedroom": "3 bed",
                             "Penthouse": "Penthouse"},
        "plans_price_label": "List price",
        "plans_promo_label": "Promo price",
        "featured": ["ph-02-valencia", "3b", "3c", "2a-d"],
        "featured_title": "Four suites <em>worth a look</em>",
        "featured_intro": "The Valencia penthouse and three Terrace Collection suites with oversized outdoor "
                          "space &mdash; tap any plan to see it full size.",
        "plans_title": "The rest of the <em>floor plans</em>",
        "plans_intro": "Every other suite on the current promotional price list, from the 390 sq ft bachelor "
                       "to the 1,515 sq ft Aveline penthouse.",
        "plans_pitch": "Grouped by bedroom count; tap any plan to see it full size.",
        "plans_note": "Plans from the Exhale Residences plan set; prices from the current promotional price list, "
                      "shown against the original list price. *After HST rebate is the estimated net for eligible "
                      "buyers. Layouts and dimensions are approximate and subject to change without notice. E.&amp;O.E.",
        "order": ["featured", "gallery", "plans", "overview", "incentives", "pricing", "register", "nearby"],
        "register": {
            "title": "Have a suite <em>in mind?</em>",
            "text": "Leave your number and Nikhil will confirm availability and the current promotional price "
                    "on the suite you want. No pressure, no spam.",
            "button": "Check availability",
            "hero_button": "See floor plans &amp; prices",
            "hero_href": "#floor-plans",
            "done_title": "Got it.",
            "done_text": "Nikhil will be in touch shortly. Sooner? Call or text "
                         "<a href=\"tel:6479240848\">647-924-0848</a>.",
        },
        "pricing_title": "Promotional <em>price list</em>",
        "tables": [
            {
                "title": "All suites",
                "note": "Promotional pricing shown against the original list price. *After HST rebate is the "
                        "estimated net for eligible buyers. Subject to change without notice. E.&amp;O.E.",
                "cols": ["Suite", "Type", "Sq ft", "List price", "Promotional price", "After HST rebate*"],
                "plan_cols": {"model": 0, "sqft": 2, "price": 4, "net": 5, "was": 3},
                "groups": [
                    ("Bachelor suites", [
                    ["BB", "Bachelor", "390", "$468,000", "$409,500", "$368,550"],
                    ["BA", "Bachelor", "395", "$474,000", "$414,750", "$373,275"],
                    ["BA2", "Bachelor", "410", "$492,000", "$430,500", "$387,450"],
                    ["BB2", "Bachelor", "410", "$492,000", "$430,500", "$387,450"],
                    ["BC", "Bachelor", "475", "$570,000", "$498,750", "$448,875"],
                    ]),
                    ("One bedroom &amp; one + den", [
                    ["1A", "1 bed", "450", "$540,000", "$472,500", "$425,250"],
                    ["1D", "1 bed", "450", "$540,000", "$472,500", "$425,250"],
                    ["1C", "1 bed", "485", "$582,000", "$509,250", "$458,325"],
                    ["1E", "1 bed", "485", "$582,000", "$509,250", "$458,325"],
                    ["1U", "1 bed", "500", "$600,000", "$525,000", "$472,500"],
                    ["1M", "1 bed", "520", "$624,000", "$546,000", "$491,400"],
                    ["1N", "1 bed", "525", "$630,000", "$551,250", "$496,125"],
                    ["1F & 1BB", "1 bed", "525", "$630,000", "$551,250", "$496,125"],
                    ["1B", "1 bed", "530", "$636,000", "$556,500", "$500,850"],
                    ["1V", "1 bed", "530", "$636,000", "$556,500", "$500,850"],
                    ["1T", "1 bed", "535", "$642,000", "$561,750", "$505,575"],
                    ["1C+D", "1 bed + den", "535", "$642,000", "$561,750", "$505,575"],
                    ["1Y", "1 bed", "540", "$648,000", "$567,000", "$510,300"],
                    ["1R", "1 bed", "545", "$654,000", "$572,250", "$515,025"],
                    ["1K", "1 bed", "550", "$660,000", "$577,500", "$519,750"],
                    ["1L", "1 bed", "550", "$660,000", "$577,500", "$519,750"],
                    ["1O+D", "1 bed + den", "550", "$660,000", "$577,500", "$519,750"],
                    ["1AA", "1 bed", "555", "$666,000", "$582,750", "$524,475"],
                    ["1G", "1 bed", "560", "$672,000", "$588,000", "$529,200"],
                    ["1S", "1 bed", "560", "$672,000", "$588,000", "$529,200"],
                    ["1P", "1 bed", "580", "$696,000", "$609,000", "$548,100"],
                    ["1D+D", "1 bed + den", "580", "$696,000", "$609,000", "$548,100"],
                    ["1Z", "1 bed", "585", "$702,000", "$614,250", "$552,825"],
                    ["1K+D", "1 bed + den", "590", "$708,000", "$619,500", "$557,550"],
                    ["1AA+D", "1 bed + den", "595", "$714,000", "$624,750", "$562,275"],
                    ["1S+D", "1 bed + den", "595", "$714,000", "$624,750", "$562,275"],
                    ["1T+D", "1 bed + den", "595", "$714,000", "$624,750", "$562,275"],
                    ["1BB+D", "1 bed + den", "600", "$720,000", "$630,000", "$567,000"],
                    ["1L+D", "1 bed + den", "600", "$720,000", "$630,000", "$567,000"],
                    ["1HA+D", "1 bed + den", "601", "$721,200", "$631,050", "$567,945"],
                    ["1JA+D", "1 bed + den", "601", "$721,200", "$631,050", "$567,945"],
                    ["1CC+D", "1 bed + den", "610", "$732,000", "$640,500", "$576,450"],
                    ["1E+D", "1 bed + den", "610", "$732,000", "$640,500", "$576,450"],
                    ["1F+D", "1 bed + den", "615", "$738,000", "$645,750", "$581,175"],
                    ["1Y+D", "1 bed + den", "625", "$750,000", "$656,250", "$590,625"],
                    ["1I", "1 bed", "630", "$756,000", "$661,500", "$595,350"],
                    ["1X+D", "1 bed + den", "630", "$756,000", "$661,500", "$595,350"],
                    ["1R+D", "1 bed + den", "635", "$762,000", "$666,750", "$600,075"],
                    ["1Q+D", "1 bed + den", "640", "$768,000", "$672,000", "$604,800"],
                    ["1H+D", "1 bed + den", "645", "$774,000", "$677,250", "$609,525"],
                    ["1V+D", "1 bed + den", "651", "$781,200", "$683,550", "$615,195"],
                    ["1J+D", "1 bed + den", "655", "$786,000", "$687,750", "$618,975"],
                    ["1U+D", "1 bed + den", "655", "$786,000", "$687,750", "$618,975"],
                    ["1P+D", "1 bed + den", "670", "$804,000", "$703,500", "$633,150"],
                    ["1G+D", "1 bed + den", "675", "$810,000", "$708,750", "$637,875"],
                    ["1M+D", "1 bed + den", "675", "$810,000", "$708,750", "$637,875"],
                    ["1W+D", "1 bed + den", "695", "$834,000", "$729,750", "$656,775"],
                    ["1B+D", "1 bed + den", "695", "$834,000", "$729,750", "$656,775"],
                    ["1A+D", "1 bed + den", "1,005", "$1,206,000", "$1,055,250", "$949,725"],
                    ]),
                    ("Two bedroom &amp; two + den", [
                    ["2G", "2 bed", "655", "$786,000", "$687,750", "$618,975"],
                    ["2Z", "2 bed", "670", "$804,000", "$703,500", "$633,150"],
                    ["2O", "2 bed", "690", "$828,000", "$724,500", "$652,050"],
                    ["2K", "2 bed", "700", "$840,000", "$735,000", "$661,500"],
                    ["2L", "2 bed", "705", "$846,000", "$740,250", "$666,225"],
                    ["2C", "2 bed", "710", "$852,000", "$745,500", "$670,950"],
                    ["2W", "2 bed", "710", "$852,000", "$745,500", "$670,950"],
                    ["2D", "2 bed", "715", "$858,000", "$750,750", "$675,675"],
                    ["2Q", "2 bed", "720", "$864,000", "$756,000", "$680,400"],
                    ["2Y", "2 bed", "720", "$864,000", "$756,000", "$680,400"],
                    ["2M", "2 bed", "725", "$870,000", "$761,250", "$685,125"],
                    ["2J", "2 bed", "730", "$876,000", "$766,500", "$689,850"],
                    ["2F", "2 bed", "740", "$888,000", "$777,000", "$699,300"],
                    ["2N", "2 bed", "740", "$888,000", "$777,000", "$699,300"],
                    ["2B+D", "2 bed + den", "745", "$894,000", "$782,250", "$704,025"],
                    ["2R", "2 bed", "750", "$900,000", "$787,500", "$708,750"],
                    ["2H", "2 bed", "755", "$906,000", "$792,750", "$713,475"],
                    ["2P", "2 bed", "760", "$912,000", "$798,000", "$718,200"],
                    ["2X", "2 bed", "765", "$918,000", "$803,250", "$722,925"],
                    ["2S+D", "2 bed + den", "780", "$936,000", "$819,000", "$737,100"],
                    ["2A", "2 bed", "795", "$954,000", "$834,750", "$751,275"],
                    ["2E", "2 bed", "800", "$960,000", "$840,000", "$756,000"],
                    ["2C+D", "2 bed + den", "820", "$984,000", "$861,000", "$774,900"],
                    ["2A+D", "2 bed + den", "840", "$1,008,000", "$882,000", "$793,800"],
                    ["2B", "2 bed", "880", "$1,056,000", "$924,000", "$831,600"],
                    ["2D+D", "2 bed + den", "910", "$1,092,000", "$955,500", "$859,950"],
                    ["2U", "2 bed", "1,102", "$1,322,400", "$1,157,100", "$1,041,390"],
                    ]),
                    ("Three bedroom", [
                    ["3B", "3 bed", "870", "$1,044,000", "$913,500", "$822,150"],
                    ["3C", "3 bed", "925", "$1,110,000", "$971,250", "$874,125"],
                    ["3A", "3 bed", "985", "$1,182,000", "$1,034,250", "$930,825"],
                    ]),
                    ("Penthouse Collection", [
                    ["The Valencia", "Penthouse · 2 Bed + den", "1,245", "$1,680,750", "$1,369,500", "$1,232,550"],
                    ["The Essex", "Penthouse · 2 Bed + den", "1,250", "$1,687,500", "$1,375,000", "$1,237,500"],
                    ["The Indigo", "Penthouse · 2 Bed + den", "1,355", "$1,829,250", "$1,490,500", "$1,341,450"],
                    ["The Aveline", "Penthouse · 2 Bed &middot; open to offers", "1,515", "$2,045,250", "$1,666,500", "$1,499,850"],
                    ]),
                ],
            },
        ],
        "incentives_title": "What&rsquo;s <em>included</em>",
        "incentives": [
            "Promotional pricing on every suite, shown against the original list price",
            "HST rebate value reflected in the pricing",
            "2026 occupancy &mdash; the earliest in the neighbourhood",
            "Full amenity floor, gym and rooftop",
            "Lakeshore Park across the street; lake views south, golf course views north",
        ],
        "deposit": None,
        "commute": [
            ("Across the street", "Lakeshore Park"),
            ("Steps", "Marie Curtis Park &amp; the Etobicoke Creek trails"),
            ("Nearby", "Long Branch GO Station"),
            ("3 min", "Dixie Outlet Mall"),
            ("Planned", "Lakeshore MiWay BRT and LRT"),
        ],
        "gallery_title": "Renderings &amp; <em>amenities</em>",
        "gallery": [
            ("exhale-entry", "The entrance on Lakeshore Road"),
            ("exhale-towns-hero", "Exhale on Lakeshore from the street"),
            ("exhale-lobby", "Lobby"),
            ("exhale-lobby-detail", "Lobby detail"),
            ("exhale-suite", "Suite kitchen and living"),
            ("exhale-ensuite", "Suite ensuite"),
            ("exhale-party-room", "Party room"),
            ("exhale-gym", "Gym"),
            ("exhale-kids", "Kids&rsquo; room"),
            ("exhale-rooftop", "Rooftop terrace"),
            ("exhale-rooftop-2", "Rooftop terrace from above"),
            ("exhale-outdoor", "Outdoor amenity terrace"),
            ("exhale-amenity-plan", "Amenity floor plan"),
            ("exhale-siteplan", "Site plan"),
        ],
        "cta_line": "Let&rsquo;s talk suites.",
        "source": "Current Exhale promotional pricing and the Exhale Residences plan set.",
        # Links shared from the previous version of this page (?plan=ex-56) still open the right drawing.
        "plan_aliases": {"ex-1": "ba", "ex-2": "ba2", "ex-3": "bb", "ex-4": "bb2", "ex-5": "bc", "ex-6": "1a", "ex-7": "1aa", "ex-8": "1b", "ex-9": "1c", "ex-10": "1d", "ex-11": "1e", "ex-12": "1f-d", "ex-13": "1g", "ex-14": "1ha-d", "ex-15": "1i", "ex-16": "1j-d", "ex-17": "1ja-d", "ex-18": "1k", "ex-19": "1l", "ex-20": "1m", "ex-21": "1n", "ex-22": "1o-d", "ex-23": "1p", "ex-24": "1r", "ex-25": "1s", "ex-26": "1t", "ex-27": "1u", "ex-28": "1v", "ex-29": "1w-d", "ex-30": "1x-d", "ex-31": "1y", "ex-32": "1z", "ex-33": "1a-d", "ex-34": "1aa-d", "ex-35": "1b-d", "ex-36": "1bb-d", "ex-37": "1c-d", "ex-38": "1cc-d", "ex-39": "1d-d", "ex-40": "1e-d", "ex-41": "1f-1bb", "ex-42": "1g-d", "ex-43": "1h-d", "ex-44": "1k-d", "ex-45": "1l-d", "ex-46": "1m-d", "ex-47": "1p-d", "ex-48": "1q-d", "ex-49": "1r-d", "ex-50": "1s-d", "ex-51": "1t-d", "ex-52": "1u-d", "ex-53": "1v-d", "ex-54": "1y-d", "ex-55": "2a", "ex-56": "2a-d", "ex-57": "2b", "ex-58": "2b-d", "ex-59": "2c", "ex-60": "2c-d", "ex-61": "2d", "ex-62": "2d-d", "ex-63": "2e", "ex-64": "2f", "ex-65": "2g", "ex-66": "2h", "ex-67": "2j", "ex-68": "2k", "ex-69": "2l", "ex-70": "2m", "ex-71": "2n", "ex-72": "2o", "ex-73": "2p", "ex-74": "2q", "ex-75": "2r", "ex-76": "2s-d", "ex-77": "2u", "ex-78": "2w", "ex-79": "2x", "ex-80": "2y", "ex-81": "2z", "ex-82": "3a", "ex-83": "3b", "ex-84": "3c", "ex-85": "ph-essex", "ex-86": "ph-indigo", "ex-87": "ph-aveline", "ex-88": "ph-02-valencia"},
    },
    "101-spadina": {
        "name": "101 Spadina",
        "builder": "Devron Developments",
        "hub": {"name": "CN Tower", "href": "../neighbourhoods/cn-tower.html",
                "extra_label": "All CN Tower plans",
                "extra_href": "../neighbourhoods/cn-tower.html"},
        "status": "Pre-construction &middot; Occupancy 2030",
        "status_kind": "live",
        "tagline": "A 39-storey stone tower at Spadina &amp; Adelaide, from $587,000.",
        "address": "101 Spadina Avenue, Toronto &middot; Spadina &amp; Adelaide, Entertainment District",
        "area": "Entertainment District",
        "hero": "101-spadina-hero",
        "hero_alt": "101 Spadina rising over Spadina Avenue",
        "meta": "101 Spadina by Devron Developments: a 39-storey, 245-suite stone tower at Spadina and Adelaide "
                "in Toronto's Entertainment District. 15 floor plans from 592 to 2,448 sq ft, two and three "
                "bedrooms, suites from $587,000. Price list, floor plans and deposit structure.",
        "facts": [
            ("From", "$587,000"),
            ("Size", "441 &ndash; 6,250 sq ft"),
            ("Bedrooms", "1 &ndash; 3"),
            ("Suites", "245 &middot; 39 storeys"),
            ("Deposit", "$10K, then 20% total"),
            ("Occupancy", "2030"),
        ],
        "intro": [
            "101 Spadina is a 39-storey tower of traditional stone masonry on the southeast corner of "
            "Spadina Avenue and Adelaide Street West, with a perfect transit score.",
        ],
        "about_rows": [
            ("Developer", "Devron Developments"),
            ("Architect", "Audax Architecture"),
            ("Interiors", "II BY IV DESIGN"),
            ("Building", "39 storeys &middot; 245 suites &middot; 4 elevators"),
            ("Heating", "Geothermal heating &amp; cooling"),
            ("Ceilings", "About 9&rsquo; smooth ceilings"),
            ("Amenities", "Over 12,000 sq ft, incl. a double-height rooftop dining lounge"),
            ("Parking", "$145,000 (suites 900 sq ft +) &middot; locker $15,000"),
            ("Fees", "About $0.75 / sq ft, excl. hydro, water &amp; gas"),
            ("Occupancy", "2030"),
        ],
        "plans": "scripts/manifests/101-spadina-plans.json",
        "plans_only_priced": True,
        "plans_gate": False,
        "plans_ratio": "3 / 2",
        "plans_title": "15 suites with <em>floor plans</em>",
        "plans_intro": "Two- and three-bedroom suites, from the 592 sq ft two bedroom to the 2,448 sq ft "
                       "two bedroom plus den on the three-suite floors.",
        "plans_price_label": "From",
        "plans_note": "Plans from the 101 Spadina floor plan set; prices from the builder&rsquo;s price list "
                      "dated September 23, 2025. Prices are starting points and vary by floor. Layouts and "
                      "dimensions are approximate and subject to change without notice. E.&amp;O.E.",
        "order": ["plans", "overview", "incentives", "gallery", "pricing", "register", "setting", "nearby"],
        "register": {
            "title": "Interested in <em>101 Spadina?</em>",
            "text": "Leave your number and Nikhil will confirm what is still available, the floor premiums, "
                    "and the current deposit structure. No pressure, no spam.",
            "button": "Check availability",
            "hero_button": "See floor plans &amp; prices",
            "hero_href": "#floor-plans",
            "done_title": "Got it.",
            "done_text": "Nikhil will be in touch shortly. Sooner? Call or text "
                         "<a href=\"tel:6479240848\">647-924-0848</a>.",
        },
        "pricing_title": "Starting-from <em>price list</em>",
        "tables": [
            {
                "title": "Suites with floor plans",
                "note": "Starting-from prices from the 101 Spadina price list, September 23, 2025. Subject to "
                        "change without notice. E.&amp;O.E.",
                "cols": ["Model", "Type", "Sq ft", "Views", "From"],
                "plan_cols": {"model": 0, "sqft": 2, "price": 4},
                "groups": [("Two bedroom", [
                    ["Suite D592", "2 bed &middot; 1 bath", "592", "North East", "$775,000"],
                    ["Suite D753", "2 bed &middot; 2 bath", "753", "South East", "$995,000"],
                    ["Suite D818", "2 bed &middot; 2 bath", "818", "South", "$1,045,000"],
                    ["Suite D762", "2 bed &middot; 2 bath", "762", "North East", "$1,099,000"],
                    ["Suite D830", "2 bed &middot; 2 bath", "832", "South", "$1,130,000"],
                ])],
            },
            {
                "title": "Luxury collection",
                "note": "Terrace, three-suite-floor and penthouse-level suites. The builder&rsquo;s September 23, "
                        "2025 package lists this pricing as available on request; the range shown is the "
                        "published guide by floor. Ask Nikhil for the current figure. E.&amp;O.E.",
                "cols": ["Model", "Type", "Sq ft", "Views", "From", "To"],
                "plan_cols": {"model": 0, "sqft": 2, "price": 4},
                "groups": [
                    ("Two bedroom", [
                        ["Suite D928", "2 bed + den &middot; 2 bath &middot; 993 sq ft terrace", "928", "South East", "$1,856,000", "$2,320,000"],
                        ["Suite D993", "2 bed &middot; 2 bath", "993", "North East", "$1,986,000", "$2,482,500"],
                        ["Suite D1396", "2 bed &middot; 2 bath", "1,396", "North East", "$2,792,000", "$3,490,000"],
                        ["Suite D2322", "2 bed + den &middot; 3 bath", "2,322", "North South West", "$4,644,000", "$5,805,000"],
                        ["Suite D2448", "2 bed + den &middot; 3 bath", "2,448", "South East", "$4,896,000", "$6,120,000"],
                    ]),
                    ("Three bedroom", [
                        ["Suite E1100", "3 bed &middot; 2 bath", "1,100", "South", "$2,200,000", "$2,750,000"],
                        ["Suite E1169", "3 bed &middot; 2 bath", "1,169", "North West", "$2,338,000", "$2,922,500"],
                        ["Suite E1446", "3 bed &middot; 4 bath", "1,446", "North East South", "$2,892,000", "$3,615,000"],
                        ["Suite E1465", "3 bed &middot; 3 bath &middot; 1,024 sq ft terrace", "1,465", "South West", "$2,930,000", "$3,662,500"],
                        ["Suite E1466", "3 bed &middot; 2 bath", "1,466", "South West", "$2,932,000", "$3,665,000"],
                    ]),
                ],
            },
            {
                "title": "More suites on the price list",
                "note": "Floor plans for these suites on request. Lowest starting price shown where a model "
                        "repeats on more than one floor plate. September 23, 2025 price list. E.&amp;O.E.",
                "cols": ["Model", "Type", "Sq ft", "Views", "From"],
                "groups": [
                    ("One bedroom", [
                        ["B441", "1 bed", "441", "South", "$587,000"],
                        ["B457", "1 bed", "457", "North", "$598,000"],
                        ["B464-1", "1 bed", "464", "South", "$619,000"],
                        ["C509", "1 bed + den", "509", "South", "$625,000"],
                        ["B483", "1 bed", "483", "South", "$639,000"],
                        ["B469", "1 bed", "469", "North East", "$659,000"],
                        ["C532", "1 bed + den", "532", "North", "$664,000"],
                    ]),
                    ("Two &amp; three bedroom", [
                        ["D690", "2 bed", "689", "North", "$929,000"],
                        ["D713", "2 bed", "713", "North West", "$1,155,000"],
                        ["D712", "2 bed", "712", "North West", "$1,179,000"],
                        ["E981", "3 bed", "981", "South East North", "$1,319,000"],
                        ["D949", "2 bed", "949", "South", "$1,334,000"],
                        ["E990", "3 bed", "990", "South East North", "$1,389,000"],
                        ["D1044", "2 bed", "1,044", "South", "$1,476,000"],
                        ["D957", "2 bed", "957", "South West", "$1,579,000"],
                    ]),
                ],
            },
            {
                "title": "Fees, parking &amp; occupancy",
                "compact": True,
                "note": "From the 101 Spadina package, September 23, 2025.",
                "cols": ["Item", "Detail"],
                "groups": [("", [
                    ["Maintenance fees", "About $0.75 per sq ft per month, excl. hydro, water &amp; gas"],
                    ["Parking", "$145,000 (was $195,000), for suites 900 sq ft and above &middot; $98 / month"],
                    ["Locker", "$15,000 &middot; $65 / month"],
                    ["Internet &amp; smart system", "Bulk internet and One Valet: $67.80 / month"],
                    ["Property taxes", "See the City of Toronto&rsquo;s posted rates"],
                    ["Occupancy", "2030"],
                ])],
            },
        ],
        "incentives_title": "Package <em>terms</em>",
        "incentives": [
            "Extended deposit: $10,000 on signing, 20% in total spread to occupancy",
            "Parking reduced by $50,000, from $195,000 to $145,000",
            "Capped development levies",
            "$0 assignment fee ($750 + HST solicitor fee)",
            "Permission to lease during interim occupancy",
        ],
        "deposit": {
            "title": "Extended deposit structure",
            "rows": [
                ("On signing", "$10,000"),
                ("30 days", "Balance to 5%"),
                ("365 days", "5%"),
                ("1,000 days", "5%"),
                ("Occupancy (2030)", "5%"),
                ("Total", "20%"),
            ],
            "foot": "From the builder&rsquo;s September 23, 2025 package, where these terms were offered until "
                    "December 31, 2025. Ask Nikhil what applies today.",
        },
        "commute": [
            ("About 2 min walk", "New Spadina &amp; Queen subway station (under construction)"),
            ("At the door", "Spadina streetcar"),
            ("About 4 min walk", "The Well shops &amp; restaurants"),
            ("About 5 min walk", "TIFF Bell Lightbox"),
            ("About 7 min walk", "New GO station at Front St (planned)"),
            ("About 10 min walk", "Roy Thomson Hall"),
            ("About 4 min drive", "Gardiner Expressway"),
        ],
        "setting": {
            "image": "101-spadina-rooftop-terrace",
            "image_alt": "Rooftop terrace and outdoor dining at 101 Spadina",
            "eyebrow": "Amenities",
            "title": "Over 12,000 sq ft of <em>amenities</em>",
            "text": [
                "A rooftop terrace with outdoor dining and lounge, a double-height rooftop dining lounge, and a "
                "multipurpose lounge and bar.",
                "A media lounge, fitness and yoga studios, steam and sauna rooms, a kids zone, a private dining "
                "lounge and a co-working library lounge, with a 24-hour concierge.",
            ],
        },
        "gallery_title": "Renderings &amp; <em>interiors</em>",
        "gallery": [
            ("101-spadina-tower", "101 Spadina at dusk"),
            ("101-spadina-street", "Looking north up Spadina Avenue"),
            ("101-spadina-courtyard", "Landscaped courtyard"),
            ("101-spadina-lobby", "Lobby"),
            ("101-spadina-lounge", "Lounge"),
            ("101-spadina-rooftop-lounge", "Double-height rooftop dining lounge"),
            ("101-spadina-rooftop-terrace", "Rooftop terrace"),
            ("101-spadina-fitness", "Fitness studio"),
            ("101-spadina-kitchen", "Suite kitchen and living room"),
            ("101-spadina-bedroom", "Primary bedroom"),
            ("101-spadina-ensuite", "Ensuite"),
            ("101-spadina-skyline", "View toward the CN Tower"),
        ],
        "nearby_title": "More near the <em>CN Tower</em>",
        "nearby": [
            {"href": "../neighbourhoods/cn-tower.html", "image": "101-spadina-skyline",
             "alt": "CN Tower neighbourhood", "label": "The neighbourhood", "name": "All CN Tower plans"},
        ],
        "cta_line": "Let&rsquo;s talk suites.",
        "source": "Devron Developments / RDS package and price list for 101 Spadina, September 23, 2025, and the "
                  "101 Spadina luxury floor plan set.",
        "plan_aliases": {"sp-s1": "d592", "sp-s2": "d753", "sp-s3": "d762", "sp-s4": "d818", "sp-s5": "d830",
                         "sp-1": "d928", "sp-2": "d993", "sp-3": "d1396", "sp-4": "d2322", "sp-5": "d2448",
                         "sp-6": "e1100", "sp-7": "e1169", "sp-8": "e1446", "sp-9": "e1465", "sp-10": "e1466"},
    },
    "akra": {
        "name": "AKRA",
        "builder": "Curated Properties",
        "hub": {"name": "Yonge &amp; Eglinton", "href": "../neighbourhoods/yonge-eglinton.html",
                "extra_label": "All Yonge &amp; Eglinton plans",
                "extra_href": "../neighbourhoods/yonge-eglinton.html"},
        "status": "Now selling &middot; Closing 2026",
        "status_kind": "live",
        "tagline": "A 22-storey wellness residence at Yonge &amp; Eglinton, from $618,496 net of HST rebate.",
        "address": "109 Erskine Avenue, Toronto &middot; Yonge &amp; Eglinton",
        "area": "Yonge &amp; Eglinton",
        "hero": "akra-hero",
        "hero_alt": "Kitchen and living room in an AKRA suite",
        "meta": "AKRA by Curated Properties: a 22-storey, 211-suite wellness residence at 109 Erskine Avenue, "
                "Yonge and Eglinton, with interiors by Chapi Chapo Design. 19 floor plans from 407 to 1,203 sq ft, "
                "junior one bedroom to three bedrooms and penthouses, from $618,496 net of the HST rebate ($674,900 "
                "list). Fall 2026 price list, incentives and floor plans.",
        "facts": [
            ("From", "$618,496*"),
            ("Size", "407 &ndash; 1,203 sq ft"),
            ("Bedrooms", "Jr. 1 &ndash; 3"),
            ("Suites", "211 &middot; 22 storeys"),
            ("Deposit", "$10K, then 10% total"),
            ("Occupancy", "2026"),
        ],
        "intro": [
            "AKRA is a 22-storey wellness residence by Curated Properties on Erskine Avenue, steps from "
            "Yonge Street and the Eglinton Crosstown LRT, with interiors by Chapi Chapo Design.",
        ],
        "logos": [
            ("akra-logo.png", "AKRA", 24),
            ("akra-curated-logo.png", "Curated Properties", 34),
        ],
        "about_rows": [
            ("Developer", "Curated Properties"),
            ("Interiors", "Chapi Chapo Design"),
            ("Building", "22 storeys &middot; 211 suites"),
            ("Facade", "Hand-made Petersen Tegl brick from Denmark"),
            ("Wellness", "Ritual centre with infrared saunas, hot &amp; cold plunge pools"),
            ("Fitness", "Fitness studio &amp; separate yoga studio, Aura Air filtration"),
            ("Outdoors", "Terrace, zen garden, BBQ area &amp; community garden"),
            ("Lobby", "Double-height lobby lounge &middot; full-time concierge"),
            ("Smart home", "Smartphone access, smart parcel room, ERV fresh air in every suite"),
            ("Occupancy", "2026"),
        ],
        "plans": "scripts/manifests/akra-plans.json",
        "plans_only_priced": True,
        "plans_gate": False,
        "plans_ratio": "4 / 5",
        "plans_title": "19 suites on the <em>Fall 2026 price list</em>",
        "plans_intro": "From the 407 sq ft junior one bedroom with a 143 sq ft terrace to the 1,203 sq ft "
                       "three bedroom on level 15.",
        "plans_price_label": "List price from",
        "plans_note": "Plans from the AKRA floor plan book; prices from the Fall 2026 price list. Prices are "
                      "starting prices from the level shown and rise with the floor. *Net price reflects the HST "
                      "rebate and applies only if the purchaser qualifies; otherwise the list price applies. "
                      "Layouts and dimensions are approximate and subject to change without notice. E.&amp;O.E.",
        "order": ["plans", "overview", "incentives", "gallery", "pricing", "register", "setting", "nearby"],
        "register": {
            "title": "Interested in <em>AKRA?</em>",
            "text": "Leave your number and Nikhil will confirm which suites are still available and walk you "
                    "through the deposit and closing. No pressure, no spam.",
            "button": "Check availability",
            "hero_button": "See floor plans &amp; prices",
            "hero_href": "#floor-plans",
            "done_title": "Got it.",
            "done_text": "Nikhil will be in touch shortly. Sooner? Call or text "
                         "<a href=\"tel:6479240848\">647-924-0848</a>.",
        },
        "pricing_title": "Fall 2026 <em>price list</em>",
        "tables": [
            {
                "title": "All 19 suites",
                "note": "*Net of the HST rebate, which applies only if the purchaser qualifies; otherwise the "
                        "list price applies. Starting prices from the level shown; higher floors cost more. AKRA "
                        "price list, Fall 2026. Subject to change without notice. E.&amp;O.E.",
                "cols": ["Model", "Type", "From level", "Sq ft", "Outdoor", "Exposure", "List price", "Net of HST rebate*"],
                "plan_cols": {"model": 0, "sqft": 3, "price": 6, "net": 7},
                "groups": [
                    ("Junior one bedroom &amp; one bedroom", [
                        ["The 407", "Jr. 1 bed", "3", "407", "143", "W", "$674,900", "$618,496"],
                        ["The 452", "Jr. 1 bed", "10", "452", "61", "W", "$755,900", "$690,177"],
                        ["The 474", "1 bed", "3", "474", "177", "W", "$784,900", "$715,841"],
                        ["The 487", "1 bed", "10", "487", "117", "W", "$819,900", "$746,814"],
                        ["The 512", "1 bed", "19", "512", "129", "S", "$894,900", "$813,186"],
                        ["The 523", "1 bed", "6", "523", "97", "E", "$866,900", "$788,407"],
                        ["The 528", "1 bed &middot; penthouse", "PH", "528", "415", "N / W", "$899,900", "$817,611"],
                    ]),
                    ("One bedroom + den", [
                        ["The 557", "1 bed + den", "6", "557", "43", "E", "$909,900", "$826,460"],
                        ["The 576", "1 bed + den", "9", "576", "46", "E", "$934,900", "$848,584"],
                        ["The 619", "1 bed + den", "4", "619", "51", "S", "$979,900", "$888,407"],
                    ]),
                    ("Two bedroom", [
                        ["The 647", "2 bed", "8", "647", "65", "N / W", "$1,054,900", "$954,779"],
                        ["The 690", "2 bed", "18", "690", "123", "S / W", "$1,154,900", "$1,043,274"],
                        ["The 739", "2 bed", "9", "739", "54", "N / E", "$1,144,900", "$1,034,425"],
                        ["The 882", "2 bed", "18", "882", "239", "W", "$1,534,900", "$1,379,558"],
                        ["The 926", "2 bed", "8", "926", "180", "W", "$1,529,900", "$1,375,133"],
                        ["The 1097", "2 bed + den &middot; lower penthouse", "LPH", "1,097", "243", "S / W", "$1,869,900", "$1,676,018"],
                    ]),
                    ("Three bedroom", [
                        ["The 946", "3 bed", "8", "946", "187", "S / W", "$1,419,900", "$1,277,788"],
                        ["The 1168", "3 bed", "4", "1,168", "106", "S / N", "$1,489,900", "$1,339,735"],
                        ["The 1203", "3 bed", "15", "1,203", "252", "S / W", "$1,974,900", "$1,768,938"],
                    ]),
                ],
            },
            {
                "title": "Development charges &amp; fees",
                "compact": True,
                "note": "From the AKRA incentives sheet, Fall 2026.",
                "cols": ["Item", "Detail"],
                "groups": [("", [
                    ["Development charges", "Capped: Jr. 1, 1 bed &amp; 1 + den $16,900 + HST; 2 bed $18,900 + HST; 3 bed $20,900 + HST"],
                    ["Assignment", "$0 assignment fee (excluding legal fees)"],
                    ["Interim occupancy", "Right to lease during interim occupancy"],
                ])],
            },
        ],
        "incentives_title": "Fall 2026 <em>incentives</em>",
        "incentives": [
            "Limited time: incentives worth up to $430K",
            "Suite upgrades curated by Chapi Chapo Design included: $40K&ndash;$62K on Jr. 1 bed to 1 + den, "
            "$63K&ndash;$100K on 2 and 3 bedrooms",
            "Development charges capped from $16,900 + HST",
            "$0 assignment fee (excluding legal fees)",
            "Right to lease during interim occupancy",
        ],
        "deposit": {
            "title": "Reduced deposit structure",
            "rows": [
                ("On signing", "$10,000"),
                ("30 days", "Balance to 5%"),
                ("Occupancy", "5%"),
                ("Total", "10%"),
            ],
            "foot": "From the AKRA incentives sheet, Fall 2026. Subject to the vendor&rsquo;s conditions; "
                    "incentives are applied as a credit on closing and may end without notice.",
        },
        "commute": [
            ("Steps away", "Eglinton station (Line 1) &amp; the Eglinton Crosstown LRT"),
            ("Across the street", "Redpath Avenue Parkette"),
            ("Short walk", "The Beltline trail &amp; Eglinton Park"),
            ("Short walk", "North Toronto Memorial Community Centre"),
            ("Nearby", "Whole Foods, Farm Boy, Summerhill Market &amp; Loblaws"),
        ],
        "setting": {
            "image": "akra-ritual-centre",
            "image_alt": "The AKRA ritual centre with plunge pool",
            "eyebrow": "Wellness",
            "title": "Built around <em>everyday rituals</em>",
            "text": [
                "A ritual centre on the 7th floor with infrared saunas offering chromotherapy, red light and "
                "halotherapy, hot and cold plunge pools, and a meditative outdoor terrace.",
                "A second-floor fitness studio and separate yoga studio, a zen garden and community garden with "
                "medicinal plants and herbs, and HEPA/MERV filtered air throughout.",
            ],
        },
        "gallery_title": "Renderings &amp; <em>interiors</em>",
        "gallery": [
            ("akra-exterior", "AKRA from Erskine Avenue"),
            ("akra-entrance", "Entrance and Petersen Tegl brick facade"),
            ("akra-lobby", "Double-height lobby"),
            ("akra-ritual-centre", "Ritual centre"),
            ("akra-yoga", "Yoga studio"),
            ("akra-zen-garden", "Zen garden"),
            ("akra-kitchen", "Kitchen and living room"),
            ("akra-bedroom", "Bedroom"),
            ("akra-bathroom", "Bathroom"),
        ],
        "nearby_title": "More at <em>Yonge &amp; Eglinton</em>",
        "nearby": [
            {"href": "../neighbourhoods/yonge-eglinton.html", "image": "akra-exterior",
             "alt": "Yonge and Eglinton", "label": "The neighbourhood", "name": "All Yonge &amp; Eglinton plans"},
        ],
        "cta_line": "Let&rsquo;s talk suites.",
        "source": "Curated Properties AKRA floor plan book, Fall 2026 price list and incentives, and the AKRA brochure.",
        "plan_aliases": {"ak-1": "akra-528", "ak-2": "akra-619", "ak-3": "akra-690", "ak-4": "akra-739", "ak-5": "akra-882", "ak-6": "akra-926", "ak-7": "akra-946", "ak-8": "akra-1097", "ak-9": "akra-1203"},
    },
    "xo2": {
        "name": "XO2 Condos",
        "builder": "Lifetime Developments &amp; Pinedale Properties",
        "hub": {"name": "Liberty Village", "href": "../neighbourhoods/liberty-village.html",
                "extra_label": "All Liberty Village plans",
                "extra_href": "../neighbourhoods/liberty-village.html#floor-plans"},
        "status": "Move-in ready &middot; Promo pricing",
        "status_kind": "live",
        "tagline": "A 19-storey tower on King West, ready to move in, from $500,175.",
        "address": "1182 King Street West, Toronto &middot; King West &amp; Liberty Village",
        "area": "King West",
        "hero": "xo2-hero",
        "hero_alt": "Balconies at XO2 Condos looking east to the downtown skyline",
        "meta": "XO2 Condos by Lifetime Developments and Pinedale Properties: a 19-storey, 410-suite tower at "
                "1182 King Street West, ready to move in. 29 floor plans from 475 to 1,383 sq ft, one bedroom to "
                "three bedroom plus den and two-storey townhouses, promo pricing from $500,175.",
        "facts": [
            ("From", "$500,175*"),
            ("Size", "475 &ndash; 1,383 sq ft"),
            ("Bedrooms", "1 &ndash; 3 + den"),
            ("Suites", "410 &middot; 19 storeys"),
            ("Promo", "About $1,053 / sq ft"),
            ("Occupancy", "Now &middot; closing 2026"),
        ],
        "intro": [
            "XO2 is a 19-storey, 410-suite tower at 1182 King Street West by Lifetime Developments and Pinedale "
            "Properties, ready for immediate occupancy, with a Walk Score of 96 and a Transit Score of 90.",
        ],
        "about_rows": [
            ("Developers", "Lifetime Developments &amp; Pinedale Properties"),
            ("Building", "19 storeys &middot; 410 suites"),
            ("Suites", "One bedroom to three bedroom + den, plus two-storey townhouses"),
            ("Outdoor space", "Every suite has a balcony or terrace, up to 1,399 sq ft"),
            ("Pricing", "About $1,200 / sq ft list, $1,053 / sq ft promo"),
            ("Promo", "Discount applied as a credit on closing &middot; open to offers"),
            ("Scores", "Walk 96 &middot; Transit 90"),
            ("Occupancy", "Now &middot; closing 2026"),
        ],
        "plans": "scripts/manifests/xo2-plans.json",
        "plans_only_priced": True,
        "plans_gate": False,
        "plans_ratio": "1 / 1",
        "plans_title": "29 plans on the <em>promo price list</em>",
        "plans_intro": "Every layout still available, from the 475 sq ft one bedroom to the 1,383 sq ft "
                       "two-storey townhouse. All are open to offers.",
        "plans_price_label": "List price",
        "plans_promo_label": "Promo price",
        "plans_note": "Plans from the XO2 inventory floor plan set; list and promo prices as published on this "
                      "page. *Net figure is an estimate: promo price &times; 0.90 + $24,000 for eligible buyers. "
                      "Promo pricing is limited time only and the discount is applied as a credit on closing. "
                      "Layouts and dimensions are approximate and subject to change without notice. E.&amp;O.E.",
        "order": ["plans", "overview", "gallery", "pricing", "register", "setting", "nearby"],
        "register": {
            "title": "Have a suite <em>in mind?</em>",
            "text": "Leave your number and Nikhil will confirm what is still available, make an offer on your "
                    "behalf and arrange a viewing. No pressure, no spam.",
            "button": "Check availability",
            "hero_button": "See floor plans &amp; prices",
            "hero_href": "#floor-plans",
            "done_title": "Got it.",
            "done_text": "Nikhil will be in touch shortly. Sooner? Call or text "
                         "<a href=\"tel:6479240848\">647-924-0848</a>.",
        },
        "pricing_title": "Promo <em>price list</em>",
        "tables": [
            {
                "title": "All 29 suites",
                "note": "List and promo prices for the remaining inventory; every suite is open to offers. The "
                        "promo discount is applied as a credit on closing. *Estimated promo price &times; 0.90 + "
                        "$24,000 for eligible buyers. Subject to change without notice. E.&amp;O.E.",
                "cols": ["Model", "Type", "Levels", "Sq ft", "Outdoor", "List price", "Promo price",
                         "Net of HST rebate*"],
                "plan_cols": {"model": 0, "sqft": 3, "price": 6, "net": 7, "was": 5},
                "groups": [
                    ("One bedroom", [
                        ["Suite 475", "1 bed", "7", "475", "22 sq ft balcony", "$570,000", "$500,175", "$474,158"],
                        ["Suite 483-B", "1 bed", "6&ndash;11", "483", "97 sq ft balcony", "$579,600", "$508,599", "$481,739"],
                        ["Suite 489", "1 bed + den", "6&ndash;19", "489", "77 sq ft balcony", "$586,800", "$514,917", "$487,425"],
                        ["Suite 494", "1 bed", "10&ndash;19", "494", "89 sq ft balcony", "$592,800", "$520,182", "$492,164"],
                        ["Suite 495", "1 bed + den", "6&ndash;19", "495", "77 sq ft balcony", "$594,000", "$521,235", "$493,112"],
                        ["Suite 496", "1 bed + den", "6&ndash;19", "496", "77 sq ft balcony", "$595,200", "$522,288", "$494,059"],
                        ["Suite 522", "1 bed + den", "3&ndash;4", "522", "78 sq ft balcony", "$626,400", "$549,666", "$518,699"],
                        ["Suite 553", "1 bed + den", "15&ndash;19", "553", "82 sq ft balcony", "$663,600", "$582,309", "$548,078"],
                    ]),
                    ("Two bedroom", [
                        ["Suite 612", "2 bed", "12&ndash;19", "612", "81 sq ft balcony", "$734,400", "$644,436", "$603,992"],
                        ["Suite 667", "2 bed", "6&ndash;13", "667", "50 sq ft balcony", "$800,400", "$702,351", "$656,116"],
                        ["Suite 670", "2 bed", "9&ndash;19", "670", "81 sq ft balcony", "$804,000", "$705,510", "$658,959"],
                        ["Suite 690", "2 bed", "6&ndash;13", "690", "96 sq ft balcony", "$828,000", "$726,570", "$677,913"],
                        ["Suite 694", "2 bed", "14&ndash;19", "694", "93 sq ft balcony", "$832,800", "$730,782", "$681,704"],
                        ["Suite 703-B", "2 bed", "7&ndash;11", "703", "83 sq ft balcony", "$843,600", "$740,259", "$690,233"],
                        ["Suite 711", "2 bed + den", "2&ndash;13", "711", "43 sq ft balcony", "$853,200", "$748,683", "$697,815"],
                        ["Suite 757", "2 bed + den", "3&ndash;4", "757", "40 sq ft balcony", "$908,400", "$797,121", "$741,409"],
                        ["Suite 807-T", "2 bed + flex", "2", "807", "190 sq ft terrace", "$968,400", "$849,771", "$788,794"],
                        ["Suite 807", "2 bed + flex", "3&ndash;4", "807", "189 sq ft balcony", "$968,400", "$849,771", "$788,794"],
                        ["Suite 828-T", "2 bed + den", "12", "828", "1,399 sq ft terrace", "$993,600", "$871,884", "$808,696"],
                    ]),
                    ("Three bedroom", [
                        ["Suite 817-T", "3 bed", "2", "817", "297 sq ft terrace", "$980,400", "$860,301", "$798,271"],
                        ["Suite 863", "3 bed", "6&ndash;11", "863", "336 sq ft balcony", "$1,035,600", "$908,739", "$841,865"],
                        ["Suite 867-T", "3 bed", "5", "867", "538 sq ft terrace", "$1,040,400", "$912,951", "$845,656"],
                        ["Suite 877-T", "3 bed", "5", "877", "813 sq ft terrace", "$1,052,400", "$923,481", "$855,133"],
                        ["Suite 905-T", "3 bed + den", "12", "905", "579 sq ft terrace", "$1,086,000", "$952,965", "$881,669"],
                        ["Suite 948", "3 bed", "6&ndash;19", "948", "98 sq ft balcony", "$1,137,600", "$998,244", "$922,420"],
                        ["Suite 1003", "3 bed", "2&ndash;4", "1,003", "187 sq ft balcony", "$1,203,600", "$1,056,159", "$974,543"],
                        ["Suite 1045", "3 bed + den", "6&ndash;19", "1,045", "91 sq ft balcony", "$1,254,000", "$1,100,385", "$1,014,347"],
                    ]),
                    ("Townhouses", [
                        ["Townhouse TH2", "Townhouse &middot; 2 bed + loft", "1", "1,135", "&ndash;", "$1,362,000", "$1,195,155", "$1,099,640"],
                        ["Townhouse TH1", "Townhouse &middot; 2 bed + loft", "1", "1,383", "&ndash;", "$1,659,600", "$1,456,299", "$1,334,669"],
                    ]),
                ],
            },
        ],
        "incentives": [],
        "deposit": None,
        "commute": [
            ("At the door", "King streetcar"),
            ("Short walk", "Liberty Village shops, restaurants &amp; Metro"),
            ("Short walk", "Trinity Bellwoods Park &amp; Queen West"),
            ("Short walk", "Exhibition GO station"),
            ("Short drive", "Gardiner Expressway"),
        ],
        "setting": {
            "image": "xo2-lobby",
            "image_alt": "Arched lobby entrance at XO2 Condos",
            "eyebrow": "Ready now",
            "title": "Move in on <em>King West</em>",
            "text": [
                "XO2 is built and ready for occupancy, so there is no wait for construction. Remaining suites "
                "carry promo pricing, with the discount applied as a credit on closing.",
                "Every suite on the list has its own balcony or terrace; the largest terrace, on the 12th floor, "
                "is 1,399 sq ft.",
            ],
        },
        "gallery_title": "Renderings",
        "gallery": [
            ("xo2-exterior", "XO2 Condos at King Street West"),
            ("xo2-balcony-view", "Balconies looking toward downtown"),
            ("xo2-lobby", "Lobby"),
        ],
        "nearby_title": "More in <em>Liberty Village</em>",
        "nearby": [
            {"href": "8-temple.html", "image": "8-temple-hero", "alt": "8 Temple, Liberty Village",
             "label": "Also in Liberty Village", "name": "8 Temple"},
            {"href": "../neighbourhoods/liberty-village.html", "image": "xo2-card",
             "alt": "Liberty Village", "label": "The neighbourhood", "name": "All Liberty Village plans"},
        ],
        "cta_line": "Let&rsquo;s talk suites.",
        "source": "Lifetime Developments / Pinedale Properties XO2 inventory floor plans; prices as previously "
                  "published on this page.",
    },
    "south-forest-hill": {
        "name": "South Forest Hill Residences",
        "builder": "Parallax &amp; Westdale Properties",
        "hub": {"name": "Forest Hill", "href": "../neighbourhoods/forest-hill.html",
                "extra_label": "All Forest Hill plans",
                "extra_href": "../neighbourhoods/forest-hill.html"},
        "status": "Now selling &middot; Crown Collection",
        "status_kind": "live",
        "tagline": "The Crown Collection on a quiet Forest Hill cul-de-sac, from $1,750,990.",
        "address": "63 Montclair Avenue, Toronto &middot; Forest Hill Village",
        "area": "Forest Hill",
        "hero": "south-forest-hill-hero",
        "hero_alt": "South Forest Hill Residences at dusk",
        "meta": "South Forest Hill Residences by Parallax and Westdale Properties at 63 Montclair Avenue, Forest "
                "Hill. 16 Crown Collection suites, townhomes and penthouses from 1,079 to 3,196 sq ft, two to three "
                "bedrooms plus study, from $1,750,990. Price list, floor plans and deposit structure.",
        "facts": [
            ("From", "$1,750,990"),
            ("Size", "1,079 &ndash; 3,196 sq ft"),
            ("Bedrooms", "2 &ndash; 3 + study"),
            ("Suites", "463"),
            ("Deposit", "$10K, then 15% total"),
            ("Occupancy", "2026"),
        ],
        "intro": [
            "South Forest Hill Residences sits on a quiet, tree-lined cul-de-sac at 63 Montclair Avenue, steps "
            "from Forest Hill Village, Cedarvale Park and Upper Canada College. The Crown Collection is its "
            "largest suites, townhomes and penthouses.",
        ],
        "about_rows": [
            ("Developers", "Parallax &amp; Westdale Properties"),
            ("Architect", "IBI Group"),
            ("Interiors", "Figure3 &middot; landscape by Land Art Design"),
            ("Arrival", "Two-storey lobby, spiral staircase &amp; porte coch&egrave;re"),
            ("Service", "24-hour concierge &middot; six high-speed elevators"),
            ("Ceilings", "About 9&rsquo; in principal rooms"),
            ("Transit", "Under 200 m to the St. Clair West Heath St subway entrance"),
            ("Fees", "About $0.69 / sq ft &middot; taxes est. 1% of price"),
            ("Parking", "1 spot included with each Crown Collection suite"),
        ],
        "plans": "scripts/manifests/south-forest-hill-plans.json",
        "plans_only_priced": True,
        "plans_gate": False,
        "plans_ratio": "1 / 1",
        "plans_group_by": "type",
        "plans_type_order": ["Suite", "Townhome", "Penthouse"],
        "plans_type_labels": {"Suite": "Crown Collection suites", "Townhome": "Crown townhomes",
                              "Penthouse": "Crown penthouses"},
        "plans_type_chips": {"Suite": "Crown Collection", "Townhome": "Townhomes", "Penthouse": "Penthouses"},
        "plans_title": "16 Crown Collection <em>residences</em>",
        "plans_intro": "Suites, two-level townhomes and penthouses, from the 1,079 sq ft two bedroom plus den to "
                       "the 3,196 sq ft Warren penthouse.",
        "plans_price_label": "From",
        "plans_note": "Plans from the South Forest Hill Crown Collection floor plans; prices from the Crown "
                      "Collection price list (December 2025) and the sub-penthouse and penthouse price sheet. "
                      "Floor, exposure and exterior conditions apply. Layouts and dimensions are approximate and "
                      "subject to change without notice. E.&amp;O.E.",
        "order": ["plans", "overview", "incentives", "gallery", "pricing", "register", "setting", "nearby"],
        "register": {
            "title": "Interested in <em>South Forest Hill?</em>",
            "text": "Leave your number and Nikhil will confirm which Crown Collection residences are still "
                    "available and arrange a private viewing. No pressure, no spam.",
            "button": "Check availability",
            "hero_button": "See floor plans &amp; prices",
            "hero_href": "#floor-plans",
            "done_title": "Got it.",
            "done_text": "Nikhil will be in touch shortly. Sooner? Call or text "
                         "<a href=\"tel:6479240848\">647-924-0848</a>.",
        },
        "pricing_title": "Crown Collection <em>price list</em>",
        "tables": [
            {
                "title": "Crown Collection suites &amp; townhomes",
                "note": "Starting prices from the Crown Collection price list, December 2025. One parking spot "
                        "included. Floor, exposure and exterior conditions apply. E.&amp;O.E.",
                "cols": ["Model", "Type", "Sq ft", "Outdoor", "Bath", "Exposure", "From"],
                "plan_cols": {"model": 0, "sqft": 2, "price": 6},
                "groups": [
                    ("Crown Collection", [
                        ["Dunvegan 1079", "2 bed + den", "1,079", "158", "2", "South East", "$1,799,425"],
                        ["Frybrook 1216", "2 bed + study", "1,216", "178", "2", "North West", "$2,094,240"],
                        ["Frybrook 1301", "2 bed + study", "1,301", "199", "2", "North East", "$2,344,225"],
                        ["Frybrook 1356", "2 bed + study", "1,356", "77", "2.5", "North West", "$2,337,400"],
                    ]),
                    ("Crown Grandeur &amp; Terrace", [
                        ["Warren 1745", "3 bed + study", "1,745", "299", "2.5", "North East", "$3,153,750"],
                        ["Frybrook 1878", "2 bed + study", "1,878", "202", "2.5", "South East", "$3,527,350"],
                        ["Warren 2391", "3 bed + study &middot; terrace", "2,391", "1,260", "2.5", "North West", "$4,432,990"],
                        ["Dunvegan 2423", "2 bed + study", "2,423", "200", "2.5", "South East", "$4,461,400"],
                    ]),
                    ("Crown Townhomes", [
                        ["Dunvegan 1148", "2 bed &middot; two levels", "1,148", "142", "&ndash;", "North", "$1,750,990"],
                        ["Frybrook 1374", "2 bed + den &middot; two levels", "1,374", "212", "&ndash;", "North", "$2,080,990"],
                    ]),
                ],
            },
            {
                "title": "Sub-penthouses &amp; penthouses",
                "note": "From the South Forest Hill sub-penthouse and penthouse price sheet; each includes one "
                        "parking spot. Frybrook 3009 (West tower PH01) price as previously published on this page. "
                        "E.&amp;O.E.",
                "cols": ["Model", "Type", "Sq ft", "Outdoor", "Exposure", "Price"],
                "plan_cols": {"model": 0, "sqft": 2, "price": 5},
                "groups": [("", [
                    ["Frybrook 2118 SPH01-E", "2 bed + study", "2,118", "262", "North West", "$4,065,625"],
                    ["Frybrook 2126 SPH02-E", "2 bed + study", "2,126", "352", "North East", "$4,086,250"],
                    ["Frybrook 2630 SPH02-W", "2 bed + den", "2,630", "157", "South East &amp; West", "$4,899,750"],
                    ["Dunvegan 2423 PH02-E", "2 bed + 2 studies", "2,423", "200", "South East", "$4,946,000"],
                    ["Warren 3196 PH01-E", "3 bed + study", "3,196", "585", "North West &amp; East", "$6,084,875"],
                    ["Frybrook 3009 PH01-W", "2 bed + study", "3,009", "570", "West tower", "$6,062,525"],
                ])],
            },
            {
                "title": "Fees &amp; extras",
                "compact": True,
                "note": "From the Crown Collection price list, December 2025.",
                "cols": ["Item", "Detail"],
                "groups": [("", [
                    ["Maintenance fees", "$0.69 per sq ft; hydro, water, heating &amp; cooling metered separately"],
                    ["Property taxes", "Estimated at 1% of the purchase price"],
                    ["Parking", "1 spot included"],
                    ["Locker", "Waitlisted"],
                ])],
            },
        ],
        "incentives_title": "Deposit <em>structure</em>",
        "incentives": [
            "One parking spot included with every Crown Collection residence",
            "Customize your design choices within the Crown Collection suites",
        ],
        "deposit": {
            "title": "Deposit structure",
            "rows": [
                ("On signing", "$10,000"),
                ("30 days", "Balance to 5%"),
                ("April 2, 2026", "5%"),
                ("Occupancy", "5%"),
                ("Total", "15%"),
            ],
            "foot": "From the Crown Collection price list, December 2025. Deposit cheques payable to Brattys LLP "
                    "in Trust. Ask Nikhil what applies today.",
        },
        "commute": [
            ("Under 200 m", "St. Clair West subway, Heath St entrance"),
            ("Short walk", "Forest Hill Village shops &amp; caf&eacute;s"),
            ("Short walk", "Cedarvale Park &amp; ravine"),
            ("Short walk", "Upper Canada College"),
        ],
        "setting": {
            "image": "south-forest-hill-spa",
            "image_alt": "Wellness spa at South Forest Hill Residences",
            "eyebrow": "Amenities",
            "title": "Hotel-inspired, <em>every day</em>",
            "text": [
                "A double-height wellness spa with plunge pool, steam room, sauna and a private treatment room, "
                "and a fitness studio with a private training room, spin room and yoga studio.",
                "A double-height co-working space, residents&rsquo; social lounge and private dining room, games "
                "and media lounges, a screening room, two landscaped zen gardens and a children&rsquo;s playground.",
            ],
        },
        "gallery_title": "Renderings &amp; <em>interiors</em>",
        "gallery": [
            ("south-forest-hill-cochere", "Porte coch&egrave;re"),
            ("south-forest-hill-lobby", "Two-storey lobby with spiral staircase"),
            ("south-forest-hill-living", "Crown Collection living room"),
            ("south-forest-hill-dining", "Kitchen and dining"),
            ("south-forest-hill-fireplace", "Living room with fireplace"),
            ("south-forest-hill-study", "Study"),
            ("south-forest-hill-bedroom", "Primary bedroom"),
            ("south-forest-hill-bathroom", "Ensuite"),
            ("south-forest-hill-spa", "Wellness spa"),
            ("south-forest-hill-fitness", "Fitness studio"),
            ("south-forest-hill-garden", "Podium zen garden"),
            ("south-forest-hill-view", "View over the Forest Hill canopy"),
        ],
        "nearby_title": "More in <em>Forest Hill</em>",
        "nearby": [
            {"href": "../neighbourhoods/forest-hill.html", "image": "south-forest-hill-village",
             "alt": "Forest Hill", "label": "The neighbourhood", "name": "All Forest Hill plans"},
        ],
        "cta_line": "Let&rsquo;s talk residences.",
        "source": "Parallax / Westdale South Forest Hill Crown Collection price list and floor plans (December "
                  "2025), sub-penthouse and penthouse price sheet, and Crown Collection brochure.",
    },
    "aqualuna": {
        "name": "Aqualuna",
        "builder": "Tridel",
        "hub": {"name": "Toronto Waterfront East", "href": "../neighbourhoods/toronto-waterfront-east.html",
                "extra_label": "All Waterfront East plans",
                "extra_href": "../neighbourhoods/toronto-waterfront-east.html"},
        "status": "Move in now",
        "status_kind": "live",
        "tagline": "Tridel&rsquo;s sculpted waterfront tower, ready to move in, from $2,495,000.",
        "address": "Toronto Waterfront East",
        "area": "Toronto Waterfront East",
        "hero": "aqualuna-hero",
        "hero_alt": "Outdoor pool and terraced balconies at Aqualuna",
        "meta": "Aqualuna by Tridel on Toronto's eastern waterfront, ready to move in. 5 available suites from "
                "1,741 to 2,404 sq ft, two and three bedrooms, from $2,495,000. Prices, maintenance, floor plans.",
        "facts": [
            ("From", "$2,495,000"),
            ("Size", "1,741 &ndash; 2,404 sq ft"),
            ("Bedrooms", "2 &ndash; 3"),
            ("Bathrooms", "2.5 &ndash; 3"),
            ("Available", "5 suites"),
            ("Occupancy", "Move in now"),
        ],
        "intro": [
            "Aqualuna is Tridel&rsquo;s waterfront tower on Toronto&rsquo;s eastern waterfront, known for its "
            "curved, terraced balconies. It is built and ready to move in.",
        ],
        "about_rows": [
            ("Developer", "Tridel"),
            ("Design", "Architecture inspired by water &middot; terraced curved balconies"),
            ("Suites", "Two and three bedrooms, 1,741 &ndash; 2,404 sq ft"),
            ("Outdoor", "Balconies of 340 &ndash; 470 sq ft"),
            ("Amenities", "Outdoor pool, sauna, billiards lounge, private dining"),
            ("Occupancy", "Move in now"),
        ],
        "plans": "scripts/manifests/aqualuna-plans.json",
        "plans_only_priced": True,
        "plans_gate": False,
        "plans_ratio": "1 / 1",
        "plans_title": "5 suites <em>ready now</em>",
        "plans_intro": "From the 1,741 sq ft two bedroom on the 3rd floor to the 2,404 sq ft two bedroom on the "
                       "8th floor.",
        "plans_price_label": "Price",
        "plans_note": "Plans and prices from Tridel&rsquo;s Aqualuna suite listings (April 2026). Prices, sizes and "
                      "availability are subject to change without notice. E.&amp;O.E.",
        "order": ["plans", "overview", "gallery", "pricing", "register", "setting", "nearby"],
        "register": {
            "title": "Interested in <em>Aqualuna?</em>",
            "text": "Leave your number and Nikhil will confirm which suites are still available and arrange a "
                    "private viewing. No pressure, no spam.",
            "button": "Check availability",
            "hero_button": "See floor plans &amp; prices",
            "hero_href": "#floor-plans",
            "done_title": "Got it.",
            "done_text": "Nikhil will be in touch shortly. Sooner? Call or text "
                         "<a href=\"tel:6479240848\">647-924-0848</a>.",
        },
        "pricing_title": "Available <em>suites</em>",
        "tables": [
            {
                "title": "All 5 suites",
                "note": "From Tridel&rsquo;s Aqualuna suite listings, April 2026; maintenance and property tax are "
                        "Tridel&rsquo;s monthly figures. Subject to change without notice. E.&amp;O.E.",
                "cols": ["Model", "Type", "Floor", "View", "Sq ft", "Balcony", "Maint.", "Tax", "Price"],
                "plan_cols": {"model": 0, "sqft": 4, "price": 8},
                "groups": [("", [
                    ["Suite 306", "2 bed &middot; 2.5 bath", "3rd", "East", "1,741", "&ndash;", "&ndash;", "&ndash;", "$2,495,000"],
                    ["Suite 1107", "3 bed &middot; 3 bath", "11th", "North East", "2,206", "470", "$1,446", "$1,180", "$3,450,000"],
                    ["Suite LPH03", "2 bed &middot; 2.5 bath", "LPH", "South East", "2,258", "340", "$1,481", "$1,247", "$4,250,000"],
                    ["Suite 815", "2 bed &middot; 2.5 bath", "8th", "North West", "2,313", "380", "$1,516", "$1,157", "$3,599,000"],
                    ["Suite 822", "2 bed &middot; 2.5 bath", "8th", "South West", "2,404", "356", "$1,576", "$1,295", "$4,150,000"],
                ])],
            },
        ],
        "incentives": [],
        "deposit": None,
        "commute": [
            ("On the water", "Toronto&rsquo;s eastern waterfront"),
        ],
        "setting": {
            "image": "aqualuna-pool",
            "image_alt": "Outdoor pool at Aqualuna",
            "eyebrow": "Amenities",
            "title": "Life on the <em>waterfront</em>",
            "text": [
                "An outdoor pool and sun deck framed by the building&rsquo;s terraced balconies, a sauna, a "
                "billiards lounge and a private dining room.",
            ],
        },
        "gallery_title": "Renderings &amp; <em>suites</em>",
        "gallery": [
            ("aqualuna-exterior", "Aqualuna exterior"),
            ("aqualuna-street", "At street level"),
            ("aqualuna-balconies", "Terraced balconies"),
            ("aqualuna-aerial", "From above"),
            ("aqualuna-306-living", "Suite 306 living room"),
            ("aqualuna-306-kitchen", "Suite 306 kitchen"),
            ("aqualuna-306-bath", "Suite 306 ensuite"),
            ("aqualuna-822-living", "Suite 822 living room"),
            ("aqualuna-lph03-terrace", "Suite LPH03 balcony"),
            ("aqualuna-lph03-ensuite", "Suite LPH03 ensuite"),
            ("aqualuna-billiards", "Billiards lounge"),
            ("aqualuna-dining", "Private dining"),
            ("aqualuna-lobby", "Lounge"),
            ("aqualuna-sauna", "Sauna"),
            ("aqualuna-master-plan", "Master plan"),
        ],
        "nearby_title": "More on the <em>waterfront</em>",
        "nearby": [
            {"href": "../neighbourhoods/toronto-waterfront-east.html", "image": "aqualuna-aerial",
             "alt": "Toronto Waterfront East", "label": "The neighbourhood", "name": "All Waterfront East plans"},
        ],
        "cta_line": "Let&rsquo;s talk suites.",
        "source": "Tridel Aqualuna suite listings (April 2026), floor plans and renderings.",
    },
    "the-bedford": {
        "name": "The Bedford",
        "builder": "ByBurnac",
        "hub": {"name": "Yorkville", "href": "../neighbourhoods/yorkville.html",
                "extra_label": "All Yorkville plans",
                "extra_href": "../neighbourhoods/yorkville.html"},
        "status": "Pre-construction &middot; Occupancy fall 2028",
        "status_kind": "live",
        "tagline": "A 13-storey, 56-suite Haussmann-inspired residence at Bedford &amp; Davenport, from $2,499,900.",
        "address": "287 Davenport Road, Toronto &middot; Bedford Rd &amp; Davenport Rd, Yorkville-Annex",
        "area": "Yorkville",
        "hero": "the-bedford-hero",
        "hero_alt": "The Bedford entrance on Davenport Road at night",
        "meta": "The Bedford by ByBurnac: a 13-storey, 56-suite boutique residence at Bedford and Davenport in "
                "Yorkville-Annex, architecture by Audax and interiors by Studio Paolo Ferrari. 16 floor plans from "
                "1,295 to 7,783 sq ft, two bedrooms to a four-bedroom penthouse, from $2,499,900. Occupancy fall 2028.",
        "facts": [
            ("From", "$2,499,900"),
            ("Size", "1,295 &ndash; 7,783 sq ft"),
            ("Bedrooms", "2 &ndash; 4"),
            ("Suites", "56 &middot; 13 storeys"),
            ("Deposit", "$20K, then 25% total"),
            ("Occupancy", "Fall 2028"),
        ],
        "intro": [
            "The Bedford is a 13-storey, 56-suite residence by ByBurnac at Bedford Road and Davenport Road, "
            "inspired by the Haussmann architecture of Paris.",
        ],
        "logos": [
            ("the-bedford-logo.png", "The Bedford", 20),
            ("the-bedford-burnac-logo.png", "ByBurnac", 26),
        ],
        "about_rows": [
            ("Developer", "ByBurnac"),
            ("Architect", "Audax"),
            ("Interiors", "Studio Paolo Ferrari &middot; landscape by Ron Holbrook"),
            ("Building", "13 storeys &middot; only 56 suites &middot; 3 high-speed elevators"),
            ("Ceilings", "10&rsquo; throughout, no bulkheads"),
            ("Service", "24-hour concierge, valet &amp; porter &middot; managed by The Forest Hill Group"),
            ("Arrival", "Porte-coch&egrave;re off Davenport Rd &middot; separate porter lobby"),
            ("Kitchens", "Studio Paolo Ferrari kitchens &middot; Miele six-piece appliance package"),
            ("Locker", "One included with every suite"),
            ("Occupancy", "Fall 2028"),
        ],
        "plans": "scripts/manifests/the-bedford-plans.json",
        "plans_only_priced": False,
        "plans_gate": False,
        "plans_ratio": "4 / 3",
        "plans_title": "16 suites in the <em>floor plan book</em>",
        "plans_intro": "From the 1,295 sq ft two bedroom with a 283 sq ft terrace to the 7,783 sq ft four-bedroom "
                       "penthouse with a mezzanine across floors 13 and 14.",
        "plans_price_label": "From",
        "plans_unpriced_label": "Price on request &middot; ask Nikhil",
        "plans_note": "Plans from The Bedford floor plan book; occupancy, deposit and fees from the 2026 project "
                      "details. Prices from the builder's broker portal, December 2026; floor and exterior space "
                      "premiums apply. Suites without a price are priced on request. Layouts and dimensions are approximate and subject to change "
                      "without notice. E.&amp;O.E.",
        "showcase": True,
        "showcase_first": ["2208", "1903", "1954", "2749", "2868", "2890"],
        "order": ["showcase", "plans", "overview", "incentives", "gallery", "pricing", "register", "setting",
                  "site_plan", "nearby"],
        "register": {
            "title": "Interested in <em>The Bedford?</em>",
            "text": "Leave your number and Nikhil will confirm current pricing and availability, and arrange a "
                    "private appointment at the presentation gallery. No pressure, no spam.",
            "button": "Check availability",
            "hero_button": "See floor plans &amp; prices",
            "hero_href": "#floor-plans",
            "done_title": "Got it.",
            "done_text": "Nikhil will be in touch shortly. Sooner? Call or text "
                         "<a href=\"tel:6479240848\">647-924-0848</a>.",
        },
        "pricing_title": "Suites &amp; <em>prices</em>",
        "tables": [
            {
                "title": "All 16 suites",
                "note": "Starting-from prices from the builder's broker portal, December 2026. Suites without a "
                        "price are not currently listed and are priced on request. Floor and exterior space "
                        "premiums apply. Subject to change without notice. E.&amp;O.E.",
                "cols": ["Plan", "Type", "Floors", "Sq ft", "Outdoor", "Views", "From"],
                "plan_cols": {"model": 0, "sqft": 3, "price": 6},
                "groups": [
                    ("Two bedroom", [
                        ["1,295 sq ft", "2 bed", "8", "1,295", "283 sq ft terrace", "North", "$2,849,900"],
                        ["1,333 sq ft", "2 bed", "3&ndash;4", "1,333", "134 sq ft", "North", "$2,499,900"],
                        ["1,607 sq ft", "2 bed", "9", "1,607", "70 sq ft", "North / East", "$3,449,900"],
                    ]),
                    ("Two bedroom + den", [
                        ["1,535 sq ft", "2 bed + den", "5", "1,535", "64 sq ft", "North", "$2,869,900"],
                        ["1,605 sq ft", "2 bed + den", "5", "1,605", "146 sq ft", "North / East", "$3,059,900"],
                        ["1,658 sq ft", "2 bed + den", "4", "1,658", "104 sq ft", "North", "$3,124,900"],
                        ["1,903 sq ft", "2 bed + den", "4", "1,903", "66 sq ft", "North / West / South", "$4,109,900"],
                        ["1,954 sq ft", "2 bed + den", "3", "1,954", "66 sq ft", "North / South / West", "$4,009,900"],
                        ["2,208 sq ft", "2 bed + den", "7", "2,208", "721 sq ft", "North / East", "$4,999,900"],
                    ]),
                    ("Three bedroom", [
                        ["2,749 sq ft", "3 bed", "5", "2,749", "214 sq ft", "South / West", "$6,799,900"],
                        ["2,868 sq ft", "3 bed", "5", "2,868", "198 sq ft", "North", "On request"],
                        ["2,890 sq ft", "3 bed + den", "4", "2,890", "214 sq ft", "South", "$6,524,900"],
                        ["3,679 sq ft", "3 bed + den &middot; two levels", "13&ndash;14", "3,679", "925 sq ft", "North / West / South", "$23,999,900"],
                        ["4,563 sq ft", "3 bed", "5", "4,563", "361 sq ft", "North / East / South", "On request"],
                        ["5,633 sq ft", "3 bed", "5", "5,633", "420 sq ft", "South / West", "On request"],
                    ]),
                    ("Penthouse", [
                        ["Penthouse &middot; 7,783 sq ft", "4 bed &middot; main floor + mezzanine", "13&ndash;14", "7,783", "1,876 sq ft", "All four", "On request"],
                    ]),
                ],
            },
            {
                "title": "Fees, parking &amp; charges",
                "compact": True,
                "note": "From The Bedford project details, 2026.",
                "cols": ["Item", "Detail"],
                "groups": [("", [
                    ["Maintenance fees", "$1.15 per sq ft per month; hydro &amp; water individually metered"],
                    ["Parking", "$150,000, EV ready &middot; available for all suites &middot; $165 / month"],
                    ["Locker", "One included with every suite &middot; $40 / month"],
                    ["Development charges", "$30,000 plus HST (two bedroom and larger)"],
                    ["Occupancy", "Fall 2028"],
                ])],
            },
        ],
        "incentives_title": "Deposit &amp; <em>inclusions</em>",
        "incentives": [
            "One storage locker included with every suite",
            "EV-ready parking available for every suite",
            "10&rsquo; ceilings without bulkheads throughout",
            "24-hour concierge, valet and porter service",
        ],
        "deposit": {
            "title": "Deposit structure",
            "rows": [
                ("On signing", "$20,000"),
                ("30 days", "Balance to 5%"),
                ("180 days", "5%"),
                ("540 days", "5%"),
                ("750 days", "5%"),
                ("Occupancy", "5%"),
                ("Total", "25%"),
            ],
            "foot": "From The Bedford project details, 2026. Subject to change without notice.",
        },
        "commute": [
            ("At the door", "Yorkville Village &amp; the Annex"),
            ("Short walk", "Bloor Street&rsquo;s Mink Mile, Holt Renfrew &amp; Hazelton Avenue"),
            ("Short walk", "Royal Ontario Museum, Gardiner Museum &amp; Royal Conservatory"),
            ("Nearby", "St. George, Bay &amp; Dupont stations"),
            ("Nearby", "Eataly, Pusateri&rsquo;s &amp; Whole Foods"),
            ("Nearby", "University of Toronto"),
        ],
        "setting": {
            "image": "the-bedford-staircase",
            "image_alt": "Grand staircase at The Bedford",
            "eyebrow": "Amenities",
            "title": "Five-star service, <em>every day</em>",
            "text": [
                "A porte-coch&egrave;re arrival with 24-hour valet, a grand Davenport lobby with 24-hour concierge, "
                "a second porter lobby, a pet spa and an executive meeting room on the ground floor.",
                "A grand lounge with a private dining room and catering kitchen, media and children&rsquo;s lounges "
                "and an outdoor lounge, plus a wellness centre with private training rooms, a treatment room and "
                "steam room.",
            ],
        },
        "site_plan": {
            "image": "the-bedford-amenity-plan",
            "ratio": "3800 / 2600",
            "alt": "The Bedford second-level amenity plan",
            "title": "The grand <em>residence</em> level",
            "side_title": "Amenities by level",
            "rows": [
                ("Level 1", "Porte-coch&egrave;re, Davenport &amp; porter lobbies, pet spa, executive meeting room"),
                ("Level 2", "Grand lounge, private dining lounge, catering kitchen, children&rsquo;s lounge, outdoor lounge"),
                ("Level 3", "Wellness centre: gym, private training rooms, personal services room, steam room"),
            ],
        },
        "gallery_title": "Renderings &amp; <em>interiors</em>",
        "gallery": [
            ("the-bedford-tower", "The Bedford at Bedford &amp; Davenport"),
            ("the-bedford-evening", "The Bedford at night"),
            ("the-bedford-streetscape", "Bedford Road streetscape"),
            ("the-bedford-portico", "Porte-coch&egrave;re"),
            ("the-bedford-townhomes", "Townhomes on Bedford Road"),
            ("the-bedford-lobby", "Davenport lobby"),
            ("the-bedford-lobby-lounge", "Lobby lounge"),
            ("the-bedford-lounge", "Grand lounge"),
            ("the-bedford-dining-lounge", "Private dining lounge"),
            ("the-bedford-kids", "Children&rsquo;s lounge"),
            ("the-bedford-gym", "Gym"),
            ("the-bedford-living", "Living and dining room"),
            ("the-bedford-kitchen", "Suite kitchen"),
            ("the-bedford-suite-dining", "Dining room"),
            ("the-bedford-bedroom", "Primary bedroom"),
            ("the-bedford-ensuite", "Primary ensuite"),
            ("the-bedford-terrace", "Terrace"),
            ("the-bedford-view", "View over the neighbourhood"),
        ],
        "nearby_title": "More in <em>Yorkville</em>",
        "nearby": [
            {"href": "../neighbourhoods/yorkville.html", "image": "the-bedford-tower",
             "alt": "Yorkville", "label": "The neighbourhood", "name": "All Yorkville plans"},
        ],
        "cta_line": "Let&rsquo;s talk suites.",
        "source": "ByBurnac floor plan book, 2026 project details, features and finishes and brochure for The "
                  "Bedford; starting-from prices from the earlier Bedford price list.",
        "plan_aliases": {"bedford-1295t": "1295", "bedford-1333": "1333", "bedford-1535": "1535",
                         "bedford-1605": "1605", "bedford-1607": "1607", "bedford-2749": "2749"},
    },
    "q-tower": {
        "name": "Q Tower",
        "builder": "Lifetime Developments &amp; DiamondCorp",
        "hub": {"name": "CN Tower", "href": "../neighbourhoods/cn-tower.html",
                "extra_label": "All CN Tower plans",
                "extra_href": "../neighbourhoods/cn-tower.html"},
        "status": "Now selling &middot; The Harbour Collection",
        "status_kind": "live",
        "tagline": "A 60-storey tower on Queens Quay West, Harbour Collection suites from $571,593 net of HST rebate.",
        "address": "200 Queens Quay West, Toronto &middot; Queens Quay W &amp; York St, Harbourfront",
        "area": "Harbourfront",
        "hero": "q-tower-hero",
        "hero_alt": "Q Tower at dusk beside the CN Tower and the lake",
        "meta": "Q Tower by Lifetime Developments and DiamondCorp: a 60-storey, 896-suite tower at 200 Queens Quay West "
                "on Toronto's central waterfront. The Harbour Collection on levels 5 and 6: 14 suites from 562 to 756 sq ft, "
                "one bedroom to two bedrooms, from $571,593 net of the HST rebate ($645,900 list). Prices and floor plans.",
        "facts": [
            ("From", "$571,593*"),
            ("Size", "562 &ndash; 756 sq ft"),
            ("Bedrooms", "1 &ndash; 2"),
            ("Suites", "896 &middot; 60 storeys"),
            ("Deposit", "$10K, then 20% total"),
            ("Fees", "$0.69 / sq ft"),
        ],
        "intro": [
            "Q Tower is a 60-storey, 896-suite tower by Lifetime Developments and DiamondCorp at 200 Queens Quay "
            "West, on Toronto&rsquo;s central waterfront.",
        ],
        "logos": [
            ("q-tower-logo.png", "Q Tower", 44),
            ("q-tower-developers-logo.png", "Lifetime Developments and DiamondCorp", 26),
        ],
        "about_rows": [
            ("Developers", "Lifetime Developments &amp; DiamondCorp"),
            ("Architect", "Wallman Architects"),
            ("Interiors", "U31 &middot; artwork by Michael Moebius"),
            ("Building", "60 storeys &middot; 896 suites &middot; porte-coch&egrave;re arrival"),
            ("Ceilings", "9&rsquo; and 10&rsquo; smooth ceilings"),
            ("Outdoor", "A balcony or terrace on most suites, as per plan"),
            ("Amenities", "Over 27,000 sq ft across four levels, incl. a rooftop pickleball court"),
            ("Smart home", "1VALET keyless entry, facial recognition &amp; package scanning"),
            ("Collection", "The Harbour Collection &middot; levels 5 &amp; 6"),
        ],
        "plans": "scripts/manifests/q-tower-plans.json",
        "plans_only_priced": True,
        "plans_gate": False,
        "plans_ratio": "4 / 5",
        "plans_title": "14 Harbour Collection suites on the <em>price list</em>",
        "plans_intro": "Every suite on the levels 5 &amp; 6 price list, from the 562 sq ft one bedroom plus study to the "
                       "756 sq ft south-facing two bedroom.",
        "plans_note": "Plans and prices from the Q Tower Harbour Collection 2026 package (levels 5 &amp; 6 price list). "
                      "*Net price reflects the HST rebate, available only to eligible purchasers who will live in "
                      "the suite as their primary residence, with the agreement signed by March 31, 2027; investors "
                      "pay the list price and full HST. Layouts and dimensions are approximate and subject to change "
                      "without notice. E.&amp;O.E.",
        "order": ["plans", "overview", "incentives", "gallery", "pricing", "register", "setting", "nearby"],
        "register": {
            "title": "Want one of <em>these</em>?",
            "text": "Leave your number and Nikhil will check which Harbour Collection suites are still available, "
                    "confirm whether you qualify for the HST rebate, and walk you through the deposit. No pressure, no spam.",
            "button": "Check availability",
            "hero_button": "See floor plans &amp; prices",
            "hero_href": "#floor-plans",
            "done_title": "Got it.",
            "done_text": "Nikhil will be in touch shortly. Sooner? Call or text "
                         "<a href=\"tel:6479240848\">647-924-0848</a>.",
        },
        "pricing_title": "Harbour Collection <em>price list</em>",
        "tables": [
            {
                "title": "Levels 5 &amp; 6 &middot; 14 suites",
                "note": "*Net of the HST rebate, available only to eligible purchasers who will occupy the suite as "
                        "their primary residence (agreement signed by March 31, 2027); otherwise the list price applies "
                        "and investors pay the full HST. From the Q Tower Harbour Collection 2026 package. Subject to "
                        "change without notice. E.&amp;O.E.",
                "cols": ["Model", "Suite", "Type", "Sq ft", "Exposure", "List price", "Net of HST rebate*"],
                "plan_cols": {"model": 0, "sqft": 3, "price": 5, "net": 6},
                "groups": [
                    ("One bedroom &amp; one bedroom + den", [
                        ["Q562", "516", "1 bed + study", "562", "N", "$645,900", "$571,593"],
                        ["Q612", "522", "1 bed + den", "612", "E", "$691,900", "$612,301"],
                        ["Q635", "503", "1 bed + den", "635", "S", "$777,900", "$688,407"],
                        ["Q678", "521", "1 bed + den", "678", "N", "$766,900", "$678,673"],
                    ]),
                    ("Two bedroom", [
                        ["Q626", "513", "2 bed", "626", "N", "$735,900", "$651,239"],
                        ["Q647", "514", "2 bed", "647", "N", "$759,900", "$672,478"],
                        ["Q649", "512", "2 bed", "649", "N", "$762,900", "$675,133"],
                        ["Q654", "511", "2 bed", "654", "N", "$767,900", "$679,558"],
                        ["Q668", "501", "2 bed", "668", "S", "$851,900", "$753,894"],
                        ["Q668-T", "601", "2 bed &middot; terrace", "668", "S", "$867,900", "$768,053"],
                        ["Q684", "518", "2 bed", "684", "N", "$786,900", "$696,372"],
                        ["Q701", "530", "2 bed", "701", "S", "$858,900", "$760,088"],
                        ["Q737", "517", "2 bed", "737", "N", "$847,900", "$750,354"],
                        ["Q756", "502", "2 bed", "756", "S", "$925,900", "$819,381"],
                    ]),
                ],
            },
            {
                "title": "Fees, parking &amp; charges",
                "compact": True,
                "note": "From the Q Tower Harbour Collection 2026 package.",
                "cols": ["Item", "Detail"],
                "groups": [("", [
                    ["Maintenance fees", "Est. $0.69 per sq ft per month; hydro &amp; water individually metered"],
                    ["Parking", "$129,000 (was $139,000) &middot; two bedrooms and larger &middot; $149.95 / month"],
                    ["Locker", "Waitlist &middot; $49.95 / month"],
                    ["Smart home &amp; internet", "$65 plus HST per month"],
                    ["Development charges", "Capped: 1 bed &amp; 1 + den $15,500 + HST; 2 bed &amp; larger $17,500 + HST"],
                    ["Utility metering", "Capped at $3,000"],
                ])],
            },
        ],
        "incentives_title": "Current <em>incentives</em>",
        "incentives": [
            "$10,000 off parking: $129,000 instead of $139,000 (two bedrooms and larger)",
            "Free assignment",
            "Development charges capped: $15,500 + HST (one bed &amp; one + den), $17,500 + HST (two bed)",
            "Right to lease during occupancy",
            "Utility metering capped at $3,000",
        ],
        "deposit": {
            "title": "Extended deposit schedule",
            "rows": [
                ("On signing", "$10,000"),
                ("30 days", "Balance to 5%"),
                ("200 days", "2.5%"),
                ("365 days", "2.5%"),
                ("540 days", "2.5%"),
                ("630 days", "2.5%"),
                ("Occupancy", "5%"),
                ("Total", "20%"),
            ],
            "foot": "From the Q Tower Harbour Collection 2026 package. Subject to the vendor&rsquo;s conditions; "
                    "may change or end without notice.",
        },
        "commute": [
            ("1 min walk", "Queens Quay streetcar"),
            ("5 min walk", "Union Station: subway, GO, UP Express &amp; the PATH"),
            ("5 min walk", "Scotiabank Arena"),
            ("7 min walk", "Rogers Centre"),
            ("Steps away", "Harbourfront Centre, Queen&rsquo;s Quay Terminal &amp; the waterfront trail"),
            ("25 min", "Pearson Airport by UP Express from Union"),
        ],
        "setting": {
            "image": "q-tower-outdoor-dining",
            "image_alt": "Outdoor dining terrace at Q Tower",
            "eyebrow": "Amenities",
            "title": "27,000 sq ft of <em>amenities</em>",
            "text": [
                "A double-height lobby with concierge; on the 2nd floor, indoor/outdoor fitness with Freemotion "
                "equipment, a yoga studio, massage room, co-working space and a James Bond inspired games room.",
                "A 3rd-floor Q Lounge, private dining and theatre room with an outdoor dining terrace, BBQ and pizza "
                "oven; on the 6th, a view lounge, kid&rsquo;s zone with playground and a full-size pickleball court.",
            ],
        },
        "gallery_title": "Renderings &amp; <em>interiors</em>",
        "gallery": [
            ("q-tower-exterior", "Q Tower at dusk"),
            ("q-tower-worms-eye", "Q Tower from Queens Quay"),
            ("q-tower-arrival", "Arrival"),
            ("q-tower-porte-cochere", "Porte-coch&egrave;re"),
            ("q-tower-lobby", "Lobby"),
            ("q-tower-social-lounge", "Q Lounge"),
            ("q-tower-games-room", "Games room"),
            ("q-tower-outdoor-lounge", "Outdoor social lounge"),
            ("q-tower-pickleball", "Pickleball court"),
            ("q-tower-kids-zone", "Kid&rsquo;s zone"),
            ("q-tower-suite-day", "Suite by day"),
            ("q-tower-suite-evening", "Suite by night"),
            ("q-tower-kitchen-light", "Kitchen, light palette"),
            ("q-tower-kitchen-dark", "Kitchen, dark palette"),
            ("q-tower-view", "The view over the harbour"),
            ("q-tower-aerial", "Downtown and the waterfront"),
        ],
        "nearby_title": "More near the <em>CN Tower</em>",
        "nearby": [
            {"href": "../neighbourhoods/cn-tower.html", "image": "q-tower-aerial",
             "alt": "CN Tower neighbourhood", "label": "The neighbourhood", "name": "All CN Tower plans"},
        ],
        "cta_line": "Let&rsquo;s talk suites.",
        "source": "Lifetime Developments &amp; DiamondCorp Q Tower Harbour Collection 2026 broker and client packages, "
                  "Q Tower brochure and investor brochure.",
    },
}

# Condo towers in this neighbourhood. Their suites live on their own building page;
# the neighbourhood page shows one card and one floor-plan index row each.
CONDOS = [
    {
        "name": "Exhale Residences", "builder": "Brixen Developments",
        "href": "../buildings/exhale.html",
        "image": "exhale-aerial", "image_alt": "Aerial view of Exhale on Lakeshore",
        "flag": ("2026 occupancy", ""),
        "location": "1381 Lakeshore Rd E &middot; Lakeshore &amp; Dixie",
        "specs": [("Size", "390 &ndash; 1,515 sq ft"), ("Suites", "Bachelor &ndash; 3 bedroom"),
                  ("Penthouses", "4 plans"), ("Plans", "88 available")],
        "price": "$409,500",
        "index": {"plans": 88, "beds": "Bachelor &ndash; 3", "size": "390 &ndash; 1,515", "from": "$409,500",
                  "chips": [("Bachelor", 5, "../buildings/exhale.html?type=bachelor"), ("1 bed", 49, "../buildings/exhale.html?type=1-bedroom"),
                            ("2 bed", 27, "../buildings/exhale.html?type=2-bedroom"), ("3 bed", 3, "../buildings/exhale.html?type=3-bedroom"),
                            ("Penthouse", 4, "../buildings/exhale.html?type=penthouse")]},
    },
]

# Display order everywhere: newest launch first, sold-out communities last.
ORDER = ["south-banks", "westshore-long-branch", "exhale-towns", "aura-lakeview-towns",
         "pier-house-towns"]

SIBLINGS = {slug: PROJECTS[slug]["name"] for slug in ORDER}

# Pages built the same way that belong to another neighbourhood hub: written like the
# rest, but kept out of the Dixie & Lakeshore cards, compare table and counts.
# Built but hidden from the site for now (no listings, links or homepage cards; noindex).
HIDDEN = {"50-scollard", "xo2"}
EXTRA_PAGES = ["8-temple", "exhale", "50-scollard", "101-spadina", "akra", "xo2", "south-forest-hill", "aqualuna", "the-bedford", "q-tower"]
DEFAULT_HUB = {"name": "Dixie &amp; Lakeshore", "href": "../neighbourhoods/dixie-lakeshore.html#townhomes",
               "extra_label": "Compare townhomes", "extra_href": "../neighbourhoods/dixie-lakeshore.html#compare"}

# Meta Pixel -- identical to the snippet on every other page of the site, so
# visits to the townhome pages are counted (and can be retargeted) like the rest.
META_PIXEL_ID = "1688055534733639"
META_PIXEL = """<!-- Meta Pixel Code -->
<script>
!function(f,b,e,v,n,t,s)
{if(f.fbq)return;n=f.fbq=function(){n.callMethod?
n.callMethod.apply(n,arguments):n.queue.push(arguments)};
if(!f._fbq)f._fbq=n;n.push=n;n.loaded=!0;n.version='2.0';
n.queue=[];t=b.createElement(e);t.async=!0;
t.src=v;s=b.getElementsByTagName(e)[0];
s.parentNode.insertBefore(t,s)}(window, document,'script',
'https://connect.facebook.net/en_US/fbevents.js');
fbq('init', '%s');
fbq('track', 'PageView');
</script>
<noscript><img height="1" width="1" style="display:none"
src="https://www.facebook.com/tr?id=%s&ev=PageView&noscript=1"
/></noscript>
<!-- End Meta Pixel Code -->""" % (META_PIXEL_ID, META_PIXEL_ID)

NUMBER_WORDS = {2: "two", 3: "three", 4: "four", 5: "five", 6: "six", 7: "seven", 8: "eight"}

# Compare-table rows, in display order: (key in each project's "compare", label).
COMPARE_ROWS = [
    ("price", "Starting price"), ("ceiling", "Price ceiling"), ("size", "Size range"),
    ("ppsf", "$ / sq ft (from)"), ("beds", "Bedrooms"), ("storeys", "Storeys"),
    ("parking", "Parking"), ("outdoor", "Outdoor space"), ("deposit", "Deposit"),
    ("occupancy", "Occupancy"), ("fees", "Monthly fees"),
    ("incentive", "Headline incentive"), ("homes", "Total homes"),
]


# --------------------------------------------------------------------------
# helpers
# --------------------------------------------------------------------------

def have(name, w, ext):
    return os.path.exists(os.path.join(IMG_DIR, "%s-%d.%s" % (name, w, ext)))


def picture(name, alt, sizes, widths, cls="", eager=False, prefix="images/towns/", style="",
            phone_max=800, mid_max=None):
    """<picture> with AVIF + WebP sources and a JPEG fallback in <img src>.

    Phones (3x screens) would otherwise pick a 1280px file for a 375px-wide slot, so a
    media-scoped source caps them at `phone_max`; `mid_max` does the same for laptops
    (viewports up to 1600px), leaving the biggest files to large screens only."""
    def srcset(ext, cap):
        return ", ".join("%s%s-%d.%s %dw" % (prefix, name, w, ext, w)
                         for w in widths if have(name, w, ext) and (cap is None or w <= cap))
    loading = 'loading="eager" fetchpriority="high"' if eager else 'loading="lazy"'
    src = "%s%s.jpg" % (prefix, name)
    out = ["<picture>"]
    for ext in ("avif", "webp"):
        full = srcset(ext, None)
        if not full:
            continue
        for media, cap in (("(max-width: 700px)", phone_max), ("(max-width: 1600px)", mid_max)):
            capped = srcset(ext, cap) if cap else ""
            if capped and capped != full:
                out.append('  <source type="image/%s" media="%s" sizes="%s" srcset="%s">' % (ext, media, sizes, capped))
        out.append('  <source type="image/%s" sizes="%s" srcset="%s">' % (ext, sizes, full))
    out.append('  <img src="%s" alt="%s" %s decoding="async"%s%s>'
               % (src, html.escape(alt, quote=True), loading,
                  ' class="%s"' % cls if cls else "",
                  ' style="%s"' % style if style else ""))
    out.append("</picture>")
    return "\n      ".join(out)


def table_html(t):
    ncol = len(t["cols"])
    rows = []
    for gname, grows in t["groups"]:
        if gname:
            rows.append('        <tr class="grp"><td colspan="%d">%s</td></tr>' % (ncol, gname))
        pc = _plan_cols(t)
        for r in grows:
            if pc and pc.get("sqft") is not None and len(r) > max(pc["model"], pc["sqft"]):
                r = list(r)
                head, sep, tail = r[pc["model"]].partition(" <a")
                sq = re.sub(r"[^\d]", "", html.unescape(str(r[pc["sqft"]])).split("sq")[0])
                if sq:
                    r[pc["model"]] = size_name(head, sq) + sep + tail
            cells = "".join("<td%s>%s</td>" % (' class="num"' if i == len(r) - 1 else "", c)
                            for i, c in enumerate(r))
            rows.append("        <tr>%s</tr>" % cells)
    note = '\n    <p class="tbl-note">%s</p>' % t["note"] if t["note"] else ""
    return """  <div class="tbl-block">
    <h3 class="tbl-title">%s</h3>
    <div class="tbl-scroll">
      <table class="dt%s">
        <thead><tr>%s</tr></thead>
        <tbody>
%s
        </tbody>
      </table>
    </div>%s
  </div>""" % (
        t["title"],
        " compact" if t.get("compact") else "",
        "".join("<th>%s</th>" % c for c in t["cols"]),
        "\n".join(rows),
        note,
    )


def _money(n):
    return "${:,}".format(n)


def deposit_example_html(ex):
    """A dated, worked example of the deposit schedule, drawn as a timeline."""
    from datetime import date, timedelta
    payee = ex.get("payee", "Bratty&rsquo;s LLP, In Trust")
    signed = date.fromisoformat(ex["signed"])
    short = lambda d: "%s %d, %d" % (d.strftime("%b"), d.day, d.year)
    long_ = "%s %d, %d" % (signed.strftime("%B"), signed.day, signed.year)

    cards = []
    for sch in ex["schedules"]:
        total = sum(a for _, a in sch["steps"]) + sch["occupancy"]
        paid, rows = 0, []
        for days, amount in sch["steps"]:
            paid += amount
            when = signed + timedelta(days=days)
            rows.append("""        <li class="dx-step">
          <div class="dx-date">%s<span>%s</span></div>
          <div class="dx-amt">%s<span>%s paid to date</span></div>
          <div class="dx-bar"><i style="width:%.1f%%"></i></div>
        </li>""" % (short(when), "At signing" if days == 0 else "%d days" % days,
                    _money(amount), _money(paid), paid * 100.0 / total))
        last = signed + timedelta(days=sch["steps"][-1][0])
        rows.append("""        <li class="dx-step is-occ">
          <div class="dx-date">On occupancy<span>Date to be announced</span></div>
          <div class="dx-amt">%s<span>%s paid in full</span></div>
          <div class="dx-bar"><i style="width:100%%"></i></div>
        </li>""" % (_money(sch["occupancy"]), _money(total)))
        cards.append("""    <div class="dx-card">
      <div class="dx-head">
        <div><div class="dx-name">%s</div><div class="dx-sub">%d cheques, the last on %s &middot; then %s on occupancy</div></div>
        <div class="dx-total">%s<span>total deposit</span></div>
      </div>
      <ol class="dx-list">
%s
      </ol>
    </div>""" % (sch["label"], len(sch["steps"]), short(last), _money(sch["occupancy"]),
                 _money(total), "\n".join(rows)))

    return """<section>
  <div class="sec-eyebrow">Deposit example</div>
  <h2 class="sec-title">If you sign on <em>%s</em></h2>
  <p class="dx-intro">Real calendar dates, so you can see exactly when each deposit would fall due and how much you would have paid in at every step.</p>
  <div class="dx-grid">
%s
  </div>
  <p class="tbl-note">Illustration only, counted in calendar days from a %s signing. Your actual deposit dates are set out in your Agreement of Purchase and Sale; all post-dated cheques are provided at signing, payable to %s.</p>
</section>
""" % (long_, "\n".join(cards), long_, payee)


# --------------------------------------------------------------------------
# floor plan book (rendered by scripts/import_floorplans.py)
# --------------------------------------------------------------------------

PLAN_TYPE_ORDER = ["Flats", "Garden Flats", "Garden Towns", "Sky Towns"]


# A plan is shown by its size ("1,100 sq ft"), not the builder's suite code ("Suite E1100").
# Named models (Azure, Dunvegan 1079, The Flats 472, The Aveline) keep their names.
CODE_NAME = re.compile(r"^\s*(Yorkville \d|Sky \d|Loft \d|Suite\b|Plan\b|Home\b|PH\b|PH\.|Unit\b|TH-|Combo\b|Q\d|[TP]-\d|The \d|\d)", re.I)


def size_name(name, sqft):
    plain = html.unescape(re.sub(r"<[^>]+>", "", str(name))).strip()
    if sqft and (CODE_NAME.match(plain) or re.fullmatch(r"[A-Z0-9][A-Z0-9+\-.]{0,7}", plain)):
        return "%s sq ft" % "{:,}".format(int(str(sqft).replace(",", "")))
    return name


def load_plans(p):
    m = json.load(open(os.path.join(ROOT, p["plans"]), encoding="utf-8"))
    order = {t: i for i, t in enumerate(PLAN_TYPE_ORDER)}
    plans = sorted(m["plans"], key=lambda pl: (order.get(pl["type"], 99), pl["sqft"], pl["slug"]))
    for pl in plans:
        pl["_widths"] = m.get("widths")      # a manifest may point at an existing image ladder
        pl.setdefault("model", pl["name"])     # the builder's name, still used to match price-list rows
        pl["name"] = size_name(pl["model"], pl["sqft"])
    # image paths are written relative to buildings/
    rel = os.path.relpath(os.path.join(ROOT, m["out"]), OUT_DIR).replace(os.sep, "/")
    return plans, rel


def _plan_key(model, sqft):
    return (html.unescape(model).replace("The ", "").strip().lower(), int(str(sqft).replace(",", "")))


def _plan_cols(t):
    """Which columns of a price table hold the model, sq ft, price and net figure."""
    if t.get("plan_cols"):
        return t["plan_cols"]
    if t["cols"] and t["cols"][0] == "Model":
        return {"model": 0, "sqft": 2, "price": 3, "net": 4}
    return None


def _plan_lookup(plans):
    """Plans keyed both by name ('th-05') and by (type, sq ft) ('sky towns', 1238)."""
    by = {}
    for pl in plans:
        by.setdefault(("name", pl["name"].lower()), []).append(pl["slug"])
        if pl.get("model") and pl["model"] != pl["name"]:
            by.setdefault(("name", pl["model"].lower()), []).append(pl["slug"])
        for a in pl.get("aliases", []):
            by.setdefault(("name", a.lower()), []).append(pl["slug"])
        by.setdefault((pl["type"].lower(), pl["sqft"]), []).append(pl["slug"])
    return by


def _row_slugs(by, r, c):
    model = html.unescape(r[c["model"]]).split("<")[0].strip()
    return by.get(("name", model.lower())) or by.get(_plan_key(model, r[c["sqft"]]), [])


def price_index(tables, plans):
    """slug -> {"min": lowest list price, "net": ..., "blocks": [(group, price)]} from the price tables."""
    by = _plan_lookup(plans)
    by_slug = {pl["slug"]: pl for pl in plans}
    idx = {}
    for t in tables:
        c = _plan_cols(t)
        if not c:
            continue
        for gname, rows in t["groups"]:
            for r in rows:
                price = _price_number(r[c["price"]])
                # "was": a list price column shown struck through beside a promo price; a row with
                # no promo figure ("--" or "Open to offers") falls back to the list price alone
                was = _price_number(r[c["was"]]) if c.get("was") is not None else None
                if price is None:
                    price, was = was, None
                if price is None:
                    continue
                if was == price:
                    was = None
                net = _price_number(r[c["net"]]) if c.get("net") is not None and len(r) > c["net"] else None
                model = html.unescape(r[c["model"]]).split("<")[0].strip()
                for slug in _row_slugs(by, r, c):
                    e = idx.setdefault(slug, {"min": price, "net": net, "was": was, "blocks": []})
                    if price < e["min"]:
                        e["min"], e["net"], e["was"] = price, net, was
                    label = by_slug[slug].get("variant_labels", {}).get(model, gname)
                    e["blocks"].append((label, price, net))
    return idx


def block_prices_html(blocks):
    """'Block 1 & 7 $757,900 · Block 2 $769,900' (blocks grouped by price, cheapest first),
    or 'Interior $549,990 · End unit $559,990' when the labels are not blocks. Shows the
    net figure where the table has one, since that is what the card leads with."""
    if len(blocks) < 2:
        return ""
    blocky = all(str(g).startswith("Block ") for g, _, _ in blocks)
    by_price = {}
    for g, price, net in blocks:
        shown = net if net else price
        by_price.setdefault(shown, []).append(str(g).replace("Block ", "") if blocky else str(g))
    parts = []
    for shown in sorted(by_price):
        names = by_price[shown]
        label = (("Block " if len(names) == 1 else "Blocks ") + " &amp; ".join(names)) if blocky else " &amp; ".join(names)
        parts.append("%s <b>%s</b>" % (label, _money(shown)))
    return " &middot; ".join(parts)


def link_plan_rows(tables, plans):
    """Add a 'plan' link to every price-list row that has a matching drawing."""
    by = _plan_lookup(plans)
    out = []
    for t in tables:
        t = dict(t)
        c = _plan_cols(t)
        if c:
            groups = []
            for gname, rows in t["groups"]:
                new_rows = []
                for r in rows:
                    r = list(r)
                    slugs = _row_slugs(by, r, c)
                    if slugs:
                        pl = next(x for x in plans if x["slug"] == slugs[0])
                        shown = pl["name"] if pl["name"] != pl.get("model", pl["name"]) else r[c["model"]]
                        r[c["model"]] = '%s <a class="row-plan" href="#plan-%s">plan &rarr;</a>' % (shown, slugs[0])
                    new_rows.append(r)
                groups.append((gname, new_rows))
            t["groups"] = groups
        out.append(t)
    return out


PLAN_CARD = """    <figure class="plan%s" id="plan-%s" data-beds="%s" data-type="%s" data-key="%s" data-base="%s" data-widths="%s" data-name="%s" data-spec="%s"%s>
      <div class="plan-media">%s</div>
      <figcaption>
        <div class="plan-name">%s</div>
        <div class="plan-spec">%s</div>
        <div class="plan-level">%s</div>
        %s
      </figcaption>
    </figure>"""

PLANS_SECTION = """<section id="floor-plans" class="plans-sec"%s>
  <div class="sec-eyebrow">Floor plans &amp; prices</div>
  <h2 class="sec-title">%s</h2>
  <p class="plans-intro">%s %s</p>
  <div class="plans-bar">
    <div class="plan-chips">%s</div>
    <div class="plans-state" id="plans-state">%s</div>
  </div>
  %s
  <p class="tbl-note">%s</p>
  <div class="plan-lightbox" id="plan-lb" hidden>
    <button type="button" class="lb-close" aria-label="Close">&times;</button>
    <button type="button" class="lb-prev" aria-label="Previous plan">&#8249;</button>
    <div class="lb-media"></div>
    <button type="button" class="lb-next" aria-label="Next plan">&#8250;</button>
    <div class="lb-cap"></div>
  </div>
%s
</section>
"""


FEATURED_SECTION = """<section id="featured" class="plans-sec">
  <div class="sec-eyebrow">Featured</div>
  <h2 class="sec-title">%s</h2>
  <p class="plans-intro">%s</p>
  <div class="plan-grid">
%s
  </div>
</section>
"""


def plans_section(p, plans, plans_dir, register_html="", featured=False):
    prices = price_index(p["tables"], plans)
    gate = p.get("plans_gate", True)
    preview = ([x for x in p.get("plans_preview", []) if any(pl["slug"] == x for pl in plans)]
               if gate else [pl["slug"] for pl in plans])
    counts = {}
    for pl in plans:
        counts[pl["type"]] = counts.get(pl["type"], 0) + 1
    beds_of = lambda pl: 0 if str(pl["beds"]).lower().startswith("bach") else int(str(pl["beds"]).split()[0])
    type_slug = lambda pl: pl["type"].lower().replace(" ", "-")
    # groups (and the filter chips) are by bedroom count, or by collection/type when the
    # page mixes kinds of homes ("plans_group_by": "type")
    by_type = p.get("plans_group_by") == "type"
    if by_type:
        type_order = p.get("plans_type_order", PLAN_TYPE_ORDER)
        rank = lambda pl: (type_order.index(pl["type"]) if pl["type"] in type_order else 99)
        key_of, sort_key = type_slug, (lambda pl: (rank(pl), pl["sqft"], pl["slug"]))
    else:
        key_of, sort_key = beds_of, (lambda pl: (beds_of(pl), pl["sqft"], pl["slug"]))
    if featured:
        ordered = list(plans)
    elif gate:
        # open previews lead, in the order given; everything else follows in catalogue order
        ordered = [pl for x in preview for pl in plans if pl["slug"] == x] + [pl for pl in plans if pl["slug"] not in preview]
    else:
        # grouped, smallest first (a den stays with its bedroom count)
        ordered = sorted(plans, key=sort_key)
    cards = []
    for pl in ordered:
        base = "%s/%s" % (plans_dir, pl.get("file", pl["slug"]))
        widths = pl.get("_widths") or ([480, 800, 1280] + ([1920] if pl.get("half", "F") == "F" else []))
        beds = str(pl["beds"])
        beds_lbl = ("Bachelor" if beds.lower().startswith("bach")
                    else "%s bed + den" % beds.split("+")[0].strip() if "den" in beds else "%s bed" % beds)
        spec = " &middot; ".join(x for x in [beds_lbl, ("%s bath" % pl["baths"]) if pl.get("baths") else "",
                                              "" if "sq ft" in pl["name"] else "%s sq ft" % "{:,}".format(pl["sqft"])] if x)
        if pl["slug"] in prices:
            e = prices[pl["slug"]]
            blocks = block_prices_html(e["blocks"]) if any(g for g, _, _ in e["blocks"]) else ""
            several = len(set(pr for _, pr, _ in e["blocks"])) > 1
            # a promo price shows its struck-through list price beside it
            label = p.get("plans_promo_label", "Promo price") if e.get("was") else p.get("plans_price_label", "List price")
            was = " <s>%s</s>" % _money(e["was"]) if e.get("was") else ""
            if e.get("net"):
                # the net-of-HST figure leads; the list price sits under it in plain text
                price = ('<div class="plan-price"><b class="plan-net">%s%s</b> <i>net of HST rebate*</i>'
                         '<span class="plan-list">%s %s%s%s</span>%s</div>' % (
                             "From " if several else "", _money(e["net"]),
                             label, "from " if several else "", _money(e["min"]), was,
                             '<span class="plan-blocks">%s</span>' % blocks if blocks else ""))
            else:
                price = '<div class="plan-price"><b class="plan-net">%s%s</b>%s</div>' % (
                    "From " if several else "", _money(e["min"]),
                    '<span class="plan-blocks">%s</span>' % blocks if blocks else "")
        else:
            price = '<div class="plan-price muted">%s</div>' % p.get(
                "plans_unpriced_label", "Not on the current price list &middot; ask about availability")
        if pl["slug"] in preview:
            card_w = [w for w in widths if w <= 800] or widths[:1]     # a card is ~330px wide; 800 covers 2x screens
            media = ('<picture><source type="image/avif" sizes="(max-width: 700px) 50vw, (max-width: 1100px) 33vw, 25vw" srcset="%s">'
                     '<source type="image/webp" sizes="(max-width: 700px) 50vw, (max-width: 1100px) 33vw, 25vw" srcset="%s">'
                     '<img src="%s.jpg" alt="%s floor plan" loading="lazy" decoding="async"></picture>' % (
                         ", ".join("%s-%d.avif %dw" % (base, w, w) for w in card_w),
                         ", ".join("%s-%d.webp %dw" % (base, w, w) for w in card_w),
                         base, html.escape(pl["name"], quote=True)))
            cls = " is-open"
        else:
            media = ('<img class="plan-blur" src="%s-lock.webp" alt="" loading="lazy" decoding="async">'
                     '<div class="plan-lock"><span>&#128274;</span>Register to view</div>' % base)
            cls = ""
        cards.append(PLAN_CARD % (
            cls, pl["slug"], beds_of(pl), type_slug(pl), key_of(pl), base,
            ",".join(str(w) for w in widths), html.escape(pl["name"], quote=True),
            html.escape(html.unescape(spec), quote=True),
            ' style="--plan-ratio: %s"' % pl["ratio"] if pl.get("ratio") else "",   # e.g. one landscape card
            media, pl["name"], spec, pl["level"], price))

    if featured:
        # a hand-picked row of suites at the top of the page, in the order given
        return FEATURED_SECTION % (p.get("featured_title", "Featured <em>suites</em>"),
                                   p.get("featured_intro", ""), "\n".join(cards))
    by_key, first = {}, {}
    for pl in sorted(plans, key=sort_key):
        by_key.setdefault(key_of(pl), []).append(pl)
        first.setdefault(key_of(pl), pl)
    BED_WORDS = {1: "One bedroom", 2: "Two bedroom", 3: "Three bedroom", 4: "Four bedroom"}
    if by_type:
        labels = p.get("plans_type_labels", {})
        heading = lambda k: labels.get(first[k]["type"], first[k]["type"] + "s")
        chip_lbl = lambda k: p.get("plans_type_chips", {}).get(first[k]["type"], heading(k))
        group_id = lambda k: "plans-%s" % k
    else:
        heading = lambda k: BED_WORDS.get(k, "%d bedroom" % k)
        chip_lbl = lambda k: "%d bed" % k
        group_id = lambda k: "plans-%d-bed" % k
    chips = ['<button type="button" class="plan-chip is-on" data-filter="all">All %d</button>' % len(plans)]
    for k in by_key:
        chips.append('<button type="button" class="plan-chip" data-filter="%s">%s %d</button>'
                     % (k, chip_lbl(k), len(by_key[k])))
    chips.append('<a class="plan-jump" href="#gallery">See images &darr;</a>')
    locked = len(plans) - len(preview)
    smallest, largest = min(plans, key=lambda x: x["sqft"]), max(plans, key=lambda x: x["sqft"])
    singular = lambda t: "Flat" if t == "Flats" else t.rstrip("s")
    if gate:
        pitch = ("%d are open as a preview &mdash; register once and the rest unlock instantly, on this page."
                 % len(preview))
        state = "%d plans locked &middot; register to open them" % locked
    else:
        pitch = p.get("plans_pitch", "Grouped by %s; tap any plan to see it full size." % ("collection" if by_type else "bedroom count"))
        state = "%d plans &middot; tap to enlarge" % len(plans)
    lead, rest = cards[:len(preview)], cards[len(preview):]
    if register_html and gate:
        grid = ('<div class="plan-grid">\n%s\n  </div>\n  <div class="plans-gate">%s</div>\n  <div class="plan-grid">\n%s\n  </div>'
                % ("\n".join(lead), register_html, "\n".join(rest)))
    else:
        # one grid, with a full-width heading opening each bedroom group
        rows, seen = [], set()
        for pl, card in zip(ordered, cards):
            b = key_of(pl)
            if b not in seen:
                seen.add(b)
                group = by_key[b]
                lo, hi = min(x["sqft"] for x in group), max(x["sqft"] for x in group)
                nets = [prices[x["slug"]]["net"] for x in group if x["slug"] in prices and prices[x["slug"]].get("net")]
                listed = [prices[x["slug"]]["min"] for x in group if x["slug"] in prices]
                cheapest = min(nets) if nets else (min(listed) if listed else None)
                from_lbl = "from %s net of HST*" if nets else "from %s"
                size = "{:,}".format(lo) if lo == hi else "%s &ndash; %s" % ("{:,}".format(lo), "{:,}".format(hi))
                rows.append('    <div class="plan-group" data-key="%s" id="%s"><span>%s</span>'
                            '<small>%d plan%s &middot; %s sq ft &middot; %s</small></div>'
                            % (b, group_id(b), heading(b), len(group), "" if len(group) == 1 else "s",
                               size, from_lbl % _money(cheapest) if cheapest else "price on request"))
            rows.append(card)
        grid = '<div class="plan-grid">\n%s\n  </div>' % "\n".join(rows)
    title = p.get("plans_title", "%d plans on the <em>current price list</em>" % len(plans))
    intro = p.get("plans_intro", "Every layout on the current price list, from the %s sq ft %s to the %s sq ft %s." % (
        "{:,}".format(smallest["sqft"]), singular(smallest["type"]),
        "{:,}".format(largest["sqft"]), singular(largest["type"])))
    style = (' style="--plan-ratio: %s"' % p["plans_ratio"] if p.get("plans_ratio") else "") + \
            ' data-param="%s"' % ("type" if by_type else "beds")
    js = PLANS_JS
    if p.get("plan_aliases"):
        # ids from an earlier version of the page: rewrite ?plan= before the lightbox script reads it
        js = ('<script>(function(){var m=%s,u=new URL(location.href),v=u.searchParams.get("plan");'
              'u.searchParams.delete("filter");if(v&&m[v])u.searchParams.set("plan",m[v]);'
              'if(u.search!==location.search&&history.replaceState)history.replaceState(null,"",u.pathname+u.search+u.hash);})();</script>\n'
              % json.dumps(p["plan_aliases"], separators=(",", ":"))) + PLANS_JS
    note = p.get("plans_note", "Plans from the builder&rsquo;s floor plan set; prices from the current price list. "
                 "*Net of the estimated GST/HST rebate, which applies only if the purchaser qualifies. Layouts and "
                 "dimensions are approximate and subject to change without notice. E.&amp;O.E.")
    return PLANS_SECTION % (style, title, intro, pitch, "".join(chips), state, grid, note, js)


PLANS_CSS = """
    /* floor plan book */
    .plans-sec { scroll-margin-top: 70px; }
    .plans-intro { font-size: 1rem; line-height: 1.8; color: var(--text-mid); font-weight: 300; max-width: 640px; }
    .plans-bar { display: flex; justify-content: space-between; align-items: center; gap: 1rem; flex-wrap: wrap; margin: 1.5rem 0 1.25rem; }
    .plan-chips { display: flex; gap: 0.5rem; flex-wrap: wrap; }
    .plan-chip { border: 1px solid #d9d2c2; background: #fff; border-radius: 999px; padding: 0.45rem 0.9rem; font: inherit;
                 font-size: 0.7rem; letter-spacing: 0.06em; text-transform: uppercase; cursor: pointer; color: var(--text-mid); }
    .plan-chip.is-on { background: var(--navy); color: #fff; border-color: var(--navy); }
    .plans-state { font-size: 0.74rem; color: var(--text-muted); font-style: normal; }
    .plan-jump { border: 1px solid var(--gold); color: var(--navy); background: #fff; border-radius: 999px; padding: 0.45rem 0.9rem;
                 font-size: 0.7rem; letter-spacing: 0.06em; text-transform: uppercase; text-decoration: none; margin-left: 0.5rem; }
    .plan-jump:hover { background: var(--gold); color: #17130a; }
    .plan-group { grid-column: 1 / -1; display: flex; align-items: baseline; gap: 0.9rem; flex-wrap: wrap;
                  margin-top: 1.25rem; padding-bottom: 0.5rem; border-bottom: 1px solid #e3dccb; }
    .plan-group:first-child { margin-top: 0; }
    .plan-group[hidden] { display: none; }
    .plan-group span { font-family: 'Cormorant Garamond', serif; font-size: 1.6rem; color: var(--navy); }
    .plan-group small { font-size: 0.72rem; color: var(--text-muted); letter-spacing: 0.02em; }
    .plan-grid { display: grid; grid-template-columns: repeat(4, 1fr); gap: 1.25rem; }
    .plan { margin: 0; background: #fff; border: 1px solid #e8e4dc; border-radius: 10px; overflow: hidden; cursor: pointer;
            transition: border-color 0.2s, transform 0.2s; }
    .plan:hover { border-color: var(--gold); transform: translateY(-2px); }
    .plan[hidden] { display: none; }
    .plan-media { position: relative; aspect-ratio: var(--plan-ratio, 4/3); background: #fff; border-bottom: 1px solid #efebe2; overflow: hidden; }
    .plan-media picture { display: contents; }
    .plan-media img { width: 100%; height: 100%; object-fit: contain; display: block; }
    .plan-media .plan-blur { filter: blur(7px); transform: scale(1.06); opacity: 0.5; }
    .plan-lock { position: absolute; inset: 0; display: flex; flex-direction: column; align-items: center; justify-content: center;
                 gap: 0.4rem; font-size: 0.6rem; letter-spacing: 0.14em; text-transform: uppercase; color: var(--navy); }
    .plan-lock span { width: 34px; height: 34px; border-radius: 50%; background: var(--navy); color: #fff; display: grid;
                      place-items: center; font-size: 0.9rem; }
    .plan figcaption { padding: 0.9rem 1rem 1rem; }
    .plan-name { font-family: 'Cormorant Garamond', serif; font-size: 1.2rem; color: var(--navy); line-height: 1.15; }
    .plan-spec { font-size: 0.78rem; color: var(--text-mid); margin-top: 0.2rem; }
    .plan-level { font-size: 0.66rem; color: var(--text-muted); margin-top: 0.15rem; }
    .plan-price { margin-top: 0.55rem; font-size: 0.8rem; color: var(--text-mid); line-height: 1.45; }
    .plan-price .plan-net { font-weight: 600; font-size: 0.95rem; color: var(--navy); }
    .plan-price i { font-style: normal; font-size: 0.68rem; color: var(--text-muted); }
    .plan-price .plan-list { display: block; font-weight: 400; font-size: 0.8rem; color: var(--text-mid); margin-top: 0.1rem; }
    .plan-price .plan-blocks { display: block; font-weight: 400; font-size: 0.68rem; color: var(--text-muted); margin-top: 0.3rem; line-height: 1.5; }
    .plan-price .plan-blocks b { font-weight: 400; color: var(--text-mid); }
    .plans-gate { margin: 1.5rem 0; }
    .plans-gate section.reg { border-radius: 12px; padding: 2.75rem 2.5rem; }
    .plans-gate .reg-inner { max-width: none; }
    .plan-price.muted { color: var(--text-muted); font-weight: 400; font-size: 0.72rem; line-height: 1.4; }
    .row-plan { font-size: 0.62rem; letter-spacing: 0.08em; text-transform: uppercase; color: var(--gold);
                text-decoration: none; margin-left: 0.4rem; white-space: nowrap; }
    .row-plan:hover { text-decoration: underline; }
    .plan-lightbox { position: fixed; inset: 0; z-index: 1000; background: rgba(8,18,36,0.95); display: grid;
                     grid-template-rows: 1fr auto; place-items: center; padding: 3.25rem 1rem 1.25rem; }
    .plan-lightbox[hidden] { display: none; }
    .lb-media { width: min(100%, 1400px); height: 74vh; display: grid; place-items: center; }
    .lb-media picture { display: contents; }
    .lb-media img { max-width: 100%; max-height: 74vh; width: auto; height: auto; object-fit: contain; background: #fff; border-radius: 8px; }
    .lb-cap { color: #fff; font-size: 0.85rem; margin-top: 0.75rem; text-align: center; padding: 0 3.5rem; }
    .lb-cap b { font-family: 'Cormorant Garamond', serif; font-weight: 500; font-size: 1.3rem; margin-right: 0.5rem; }
    .lb-close, .lb-prev, .lb-next { position: fixed; background: rgba(255,255,255,0.14); color: #fff; border: none; width: 44px; height: 44px;
                                    border-radius: 50%; font-size: 1.7rem; line-height: 44px; cursor: pointer; z-index: 1001; }
    .lb-close { top: 14px; right: 14px; }
    .lb-prev { left: 10px; top: 50%; transform: translateY(-50%); }
    .lb-next { right: 10px; top: 50%; transform: translateY(-50%); }
    /* featured row: two big cards per row */
    #featured .plan-grid { grid-template-columns: repeat(2, 1fr); gap: 1.75rem; }
    #featured .plan-name { font-size: 1.5rem; }
    #featured .plan-spec { font-size: 0.86rem; }
    @media (max-width: 1100px) { .plan-grid { grid-template-columns: repeat(3, 1fr); } #featured .plan-grid { grid-template-columns: repeat(2, 1fr); } }
    @media (max-width: 700px) {
      .plan-grid { grid-template-columns: 1fr; gap: 1.4rem; }   /* one plan per row on phones */
      .plan figcaption { padding: 0.7rem 0.75rem 0.8rem; }
      .plan-name { font-size: 1.05rem; }
      .plan-spec { font-size: 0.72rem; }
      .plan-level { display: none; }
      .plans-gate section.reg { padding: 2rem 1.25rem; border-radius: 10px; }
      .plan-group span { font-size: 1.35rem; }
      .plan-jump { margin-left: 0; }
      .lb-media { height: 66vh; }
      .lb-media img { max-height: 66vh; }   /* whole plan fits on phones, nothing cut off */
      .lb-prev, .lb-next { top: auto; bottom: 14px; transform: none; }
      .lb-cap { padding: 0 3.5rem 2.75rem; }
    }
"""

PLANS_JS = r"""<script>
(function () {
  var sec = document.getElementById('floor-plans');
  if (!sec) return;
  var param = sec.getAttribute('data-param') || 'beds';   // ?beds=2 or ?type=townhome, per page
  function registered() { try { return localStorage.getItem('ca_registered') === 'true'; } catch (e) { return false; } }
  function pictureFor(fig, big) {
    var base = fig.getAttribute('data-base'), ws = fig.getAttribute('data-widths').split(',');
    var pic = document.createElement('picture');
    ['avif', 'webp'].forEach(function (ext) {
      var s = document.createElement('source'); s.type = 'image/' + ext;
      s.sizes = big ? '96vw' : '(max-width: 700px) 50vw, 25vw';
      s.srcset = ws.map(function (w) { return base + '-' + w + '.' + ext + ' ' + w + 'w'; }).join(', ');
      pic.appendChild(s);
    });
    var img = document.createElement('img');
    img.src = base + '.jpg'; img.alt = fig.getAttribute('data-name') + ' floor plan'; img.decoding = 'async';
    if (!big) img.loading = 'lazy';
    pic.appendChild(img);
    return pic;
  }
  function open(fig) {
    var media = fig.querySelector('.plan-media');
    media.innerHTML = ''; media.appendChild(pictureFor(fig, false)); fig.classList.add('is-open');
  }
  window.caUnlockPlans = function () {
    var locked = sec.querySelectorAll('.plan:not(.is-open)');
    if (!locked.length) return;                       // nothing is gated on this page
    sec.classList.add('is-unlocked');
    Array.prototype.forEach.call(locked, open);
    var st = document.getElementById('plans-state');
    if (st) st.textContent = 'All plans unlocked — tap any plan to enlarge.';
  };
  if (registered()) window.caUnlockPlans();

  // The chosen filter lives in the link (?beds=3#floor-plans), so a shared link opens the same view.
  function applyFilter(t, remember) {
    var chip = sec.querySelector('.plan-chip[data-filter="' + t + '"]');
    if (!chip) return false;
    Array.prototype.forEach.call(sec.querySelectorAll('.plan-chip'), function (c) { c.classList.toggle('is-on', c === chip); });
    Array.prototype.forEach.call(sec.querySelectorAll('.plan, .plan-group'), function (f) {
      var v = f.getAttribute('data-key');
      f.hidden = (t !== 'all' && v !== t);
    });
    if (remember) setParam(param, t === 'all' ? null : t);
    return true;
  }
  // Keep the address bar in step with what is on screen, so the link can be shared as-is.
  function setParam(key, value) {
    if (!window.history || !history.replaceState) return;
    var u = new URL(location.href);
    if (value === null) u.searchParams.delete(key); else u.searchParams.set(key, value);
    history.replaceState(null, '', u.pathname + u.search);
  }
  // Jump without the page's smooth-scroll animation (which a late layout shift can cancel).
  function jump(el) {
    var y = el.getBoundingClientRect().top + (document.scrollingElement || document.documentElement).scrollTop - 70;
    try { (document.scrollingElement || document.documentElement).scrollTo({ top: y, behavior: 'instant' }); }
    catch (e) { window.scrollTo(0, y); }
  }
  // A gentle scroll for the hero button; if images loading on the way moved the
  // target, a second gentle nudge lands it in the right place.
  function glide(el) {
    var se = document.scrollingElement || document.documentElement;
    var at = function () { return el.getBoundingClientRect().top + se.scrollTop - 70; };
    if (window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches) return jump(el);
    se.scrollTo({ top: at(), behavior: 'smooth' });
    setTimeout(function () { if (Math.abs(se.scrollTop - at()) > 6) se.scrollTo({ top: at(), behavior: 'smooth' }); }, 900);
  }
  Array.prototype.forEach.call(sec.querySelectorAll('.plan-chip'), function (ch) {
    ch.addEventListener('click', function () { applyFilter(ch.getAttribute('data-filter'), true); });
  });
  document.addEventListener('click', function (e) {
    var a = e.target.closest('a[href="#floor-plans"]');
    if (!a) return;
    e.preventDefault(); glide(sec);
    if (window.history && history.replaceState) history.replaceState(null, '', location.pathname + location.search);
  });

  var lb = document.getElementById('plan-lb'), lbMedia = lb.querySelector('.lb-media'), lbCap = lb.querySelector('.lb-cap'), current = null, before = null;
  function visible() { return Array.prototype.filter.call(document.querySelectorAll('.plans-sec .plan.is-open'), function (f) { return !f.hidden; }); }
  function show(fig) {
    if (lb.hidden) before = location.pathname + location.search + location.hash;   // what to go back to on close
    current = fig; lbMedia.innerHTML = ''; lbMedia.appendChild(pictureFor(fig, true));
    lbCap.innerHTML = '<b>' + fig.getAttribute('data-name') + '</b>' + fig.getAttribute('data-spec');
    lb.hidden = false; document.body.style.overflow = 'hidden';
    setParam('plan', fig.id.replace(/^plan-/, ''));
  }
  function close() {
    lb.hidden = true; document.body.style.overflow = '';
    // back to the exact link the visitor had before opening the plan (minus any plan= they arrived with)
    var u = new URL(before || (location.pathname + location.search), location.origin);
    u.searchParams.delete('plan');
    if (window.history && history.replaceState) history.replaceState(null, '', u.pathname + u.search);
    before = null;
  }
  function step(d) { var v = visible(), i = v.indexOf(current); if (i < 0 || v.length < 2) return; show(v[(i + d + v.length) % v.length]); }
  document.addEventListener('click', function (e) {
    var fig = e.target.closest('.plans-sec .plan'); if (!fig) return;
    if (!fig.classList.contains('is-open')) {
      var reg = document.getElementById('register');
      if (reg) { reg.scrollIntoView({ behavior: 'smooth', block: 'start' }); var inp = reg.querySelector('input[name=name]'); if (inp) setTimeout(function () { inp.focus({ preventScroll: true }); }, 700); }
      return;
    }
    show(fig);
  });
  lb.addEventListener('click', function (e) {
    if (e.target.closest('.lb-next')) return step(1);
    if (e.target.closest('.lb-prev')) return step(-1);
    if (e.target.closest('.lb-close') || e.target === lb || e.target === lbMedia) close();
  });
  document.addEventListener('keydown', function (e) {
    if (lb.hidden) return;
    if (e.key === 'Escape') close(); else if (e.key === 'ArrowRight') step(1); else if (e.key === 'ArrowLeft') step(-1);
  });

  // A shared link: ?beds=3 opens that bedroom group, ?plan=sky-towns-1238 opens that drawing.
  var q = new URLSearchParams(location.search), wantBeds = q.get(param), wantPlan = q.get('plan');
  var fig = wantPlan && document.getElementById('plan-' + wantPlan);
  if (fig && !fig.classList.contains('is-open')) fig = null;          // still locked
  var filtered = wantBeds && applyFilter(wantBeds, false);
  if (fig && fig.hidden) applyFilter('all', false);
  if (location.hash === '#floor-plans' && window.history && history.replaceState) {
    history.replaceState(null, '', location.pathname + location.search);   // keep the link clean
    if (!fig && !filtered) { jump(sec); window.addEventListener('load', function () { jump(sec); }); }
  }
  if (fig || filtered) {
    var target = fig || sec, land = function () { jump(target); };
    land(); window.addEventListener('load', land); setTimeout(land, 600);
    if (fig) show(fig);
  }
})();
</script>"""



SHOWCASE_ASSETS = """<style>
  .sc { padding: 2.5rem 3rem; }
  .sc-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 1.5rem; }
  .sc-box { position: relative; aspect-ratio: 4 / 3; max-height: 78vh; border-radius: 6px; overflow: hidden; background: #fff;
            border: 1px solid var(--border); }
  .sc-track { display: flex; height: 100%; overflow-x: auto; scroll-snap-type: x mandatory; scrollbar-width: none;
              -webkit-overflow-scrolling: touch; overscroll-behavior-x: contain; }
  .sc-track::-webkit-scrollbar { display: none; }
  .sc-slide { flex: 0 0 100%; height: 100%; scroll-snap-align: start; position: relative; display: block;
              color: inherit; text-decoration: none; cursor: pointer; }
  .sc-slide picture, .sc-slide img { display: block; width: 100%; height: 100%; }
  .sc-photos .sc-slide img { object-fit: cover; }
  .sc-plans .sc-slide img { object-fit: contain; padding: 3.6rem 1.5rem 6.5rem; box-sizing: border-box; }   /* clear of the label */
  .sc-tag { position: absolute; top: 1rem; left: 1rem; z-index: 2; background: rgba(255,255,255,0.94); color: var(--navy);
            font-size: 0.62rem; letter-spacing: 0.16em; text-transform: uppercase; padding: 0.45rem 0.75rem; border-radius: 999px;
            pointer-events: none; }
  .sc-photos .sc-tag { background: rgba(14,22,38,0.72); color: #fff; }
  .sc-cap { position: absolute; left: 0; right: 0; bottom: 0; padding: 1rem 1.25rem; pointer-events: none; }
  .sc-photos .sc-cap { color: #fff; font-size: 0.85rem; background: linear-gradient(transparent, rgba(0,0,0,0.55)); padding-top: 3rem; }
  .sc-plans .sc-cap { background: #fff; border-top: 1px solid var(--border); }
  .sc-cap b { display: block; font-family: 'Cormorant Garamond', serif; font-size: 1.35rem; font-weight: 500; color: var(--navy); line-height: 1.1; }
  .sc-cap span { display: block; font-size: 0.78rem; color: var(--muted, #6b6b6b); margin-top: 0.2rem; }
  .sc-cap i { display: block; font-style: normal; font-weight: 600; color: var(--navy); margin-top: 0.3rem; }
  .sc-nav { position: absolute; top: 50%; transform: translateY(-50%); z-index: 3; width: 40px; height: 40px; border-radius: 50%;
            border: 0; background: rgba(255,255,255,0.94); color: var(--navy); font-size: 1.1rem; cursor: pointer;
            box-shadow: 0 2px 10px rgba(0,0,0,0.15); display: grid; place-items: center; }
  .sc-prev { left: 0.75rem; } .sc-next { right: 0.75rem; }
  .sc-count { position: absolute; top: 1rem; right: 1rem; z-index: 2; background: rgba(14,22,38,0.72); color: #fff;
              font-size: 0.7rem; padding: 0.35rem 0.65rem; border-radius: 999px; pointer-events: none; }
  .sc-plans .sc-count { background: var(--navy); }
  /* arrows stay on phones too, so people know there is more to swipe */
  .sc-hint { position: absolute; left: 50%; bottom: 0.9rem; transform: translateX(-50%); z-index: 3; pointer-events: none;
             background: rgba(14,22,38,0.78); color: #fff; font-size: 0.68rem; letter-spacing: 0.12em; text-transform: uppercase;
             padding: 0.4rem 0.8rem; border-radius: 999px; transition: opacity 0.4s; white-space: nowrap; }
  .sc-plans .sc-hint { bottom: 6.9rem; }
  .sc-photos .sc-hint { bottom: auto; top: 3.4rem; left: 1rem; transform: none; }
  .sc-box.swiped .sc-hint { opacity: 0; }
  @media (max-width: 700px) {
    .sc { padding: 1.25rem 1rem; }
    .sc-grid { grid-template-columns: 1fr; gap: 1rem; }
    .sc-photos { aspect-ratio: 4 / 3; }
    .sc-plans { aspect-ratio: 4 / 5; }
    .sc-nav { width: 34px; height: 34px; font-size: 1rem; }
    .sc-prev { left: 0.4rem; } .sc-next { right: 0.4rem; }
    .sc-plans .sc-slide img { padding: 3.4rem 0.75rem 6.5rem; }
  }
</style>
<script>
(function () {
  Array.prototype.forEach.call(document.querySelectorAll('.sc-box'), function (box) {
    var track = box.querySelector('.sc-track'), count = box.querySelector('.sc-count');
    // slides a filter has hidden don't count
    function n() { return Array.prototype.filter.call(track.children, function (c) { return !c.hidden; }).length || 1; }
    function idx() { return Math.round(track.scrollLeft / track.clientWidth); }
    function go(i) { var k = n(); track.scrollTo({ left: ((i + k) % k) * track.clientWidth, behavior: 'smooth' }); }
    track.addEventListener('scroll', function () {
      count.textContent = (idx() + 1) + ' / ' + n();
      if (idx() > 0) box.classList.add('swiped');
    }, { passive: true });
    // a little nudge the first time the square comes into view: it slides, so there is more
    if ('IntersectionObserver' in window && n() > 1) {
      var io = new IntersectionObserver(function (es) {
        if (!es[0].isIntersecting) return;
        io.disconnect();
        setTimeout(function () {
          track.scrollTo({ left: track.clientWidth * 0.18, behavior: 'smooth' });
          setTimeout(function () { track.scrollTo({ left: 0, behavior: 'smooth' }); }, 650);
        }, 500);
      }, { threshold: 0.6 });
      io.observe(box);
    }
    box.querySelector('.sc-prev').addEventListener('click', function () { go(idx() - 1); });
    box.querySelector('.sc-next').addEventListener('click', function () { go(idx() + 1); });
  });
  document.addEventListener('click', function (e) {
    var s = e.target.closest('.sc-plans .sc-slide'); if (!s) return;
    var fig = document.getElementById('plan-' + s.getAttribute('data-plan'));
    if (fig) { e.preventDefault(); fig.click(); }
  });
})();
</script>
"""


def showcase_html(p, plans, plans_dir):
    """Two swipeable squares under the facts: renderings and floor plans, to catch the eye."""
    photos = "\n".join(
        '      <a class="sc-slide" href="#gallery">%s<div class="sc-cap">%s</div></a>'
        % (picture(n, a, "(max-width: 700px) 100vw, 50vw", CARD_W).replace("\n      ", ""), a)
        for n, a in p["gallery"])
    prices = price_index(p["tables"], plans) if plans else {}
    slides = []
    first = p.get("showcase_first", [])
    rank = lambda x: (first.index(x["slug"]) if x["slug"] in first else len(first), x["sqft"], x["slug"])
    for pl in sorted([x for x in plans if x["sqft"] >= 895], key=rank):   # only the bigger plans in the square
        base = "%s/%s" % (plans_dir, pl.get("file", pl["slug"]))
        widths = [w for w in (pl.get("_widths") or [480, 800, 1280]) if w <= 1280]
        beds = str(pl["beds"])
        beds_lbl = ("Bachelor" if beds.lower().startswith("bach")
                    else "%s bed + den" % beds.split("+")[0].strip() if "den" in beds else "%s bed" % beds)
        price = ("From %s" % _money(prices[pl["slug"]]["min"]) if pl["slug"] in prices else "Price on request")
        slides.append(
            '      <a class="sc-slide" href="#floor-plans" data-plan="%s"><picture>'
            '<source type="image/avif" sizes="(max-width: 700px) 100vw, 50vw" srcset="%s">'
            '<source type="image/webp" sizes="(max-width: 700px) 100vw, 50vw" srcset="%s">'
            '<img src="%s.jpg" alt="%s floor plan" loading="lazy" decoding="async"></picture>'
            '<div class="sc-cap"><b>%s</b><span>%s</span><i>%s</i></div></a>' % (
                pl["slug"],
                ", ".join("%s-%d.avif %dw" % (base, w, w) for w in widths),
                ", ".join("%s-%d.webp %dw" % (base, w, w) for w in widths),
                base, html.escape(pl["name"], quote=True), pl["name"],
                beds_lbl if "sq ft" in pl["name"] else "%s &middot; %s sq ft" % (beds_lbl, "{:,}".format(pl["sqft"])),
                price))
    box = ('    <div class="sc-box %s">\n      <div class="sc-tag">%s</div><div class="sc-count">1 / %d</div><div class="sc-hint">Swipe for more &rsaquo;</div>\n'
           '      <div class="sc-track">\n%s\n      </div>\n'
           '      <button type="button" class="sc-nav sc-prev" aria-label="Previous">&lsaquo;</button>'
           '<button type="button" class="sc-nav sc-next" aria-label="Next">&rsaquo;</button>\n    </div>')
    out = ['<section class="sc" aria-label="Renderings and floor plans">\n  <div class="sc-grid">']
    out.append(box % ("sc-photos", "Renderings", len(p["gallery"]), photos))
    if slides:
        out.append(box % ("sc-plans", "Floor plans &middot; tap to enlarge", len(slides), "\n".join(slides)))
    out.append("  </div>\n</section>\n" + SHOWCASE_ASSETS)
    return "\n".join(out)


def build(slug, p):
    facts = "\n".join(
        '      <div class="fact"><div class="fact-lbl">%s</div><div class="fact-val">%s</div></div>'
        % (k, v) for k, v in p["facts"])

    if p.get("about_rows"):
        # Short label/value rows (same look as "Getting around") instead of paragraphs.
        intro = "\n".join('      <div class="cm-row"><span class="cm-time">%s</span>'
                          '<span class="cm-place">%s</span></div>' % r for r in p["about_rows"])
        intro += '\n      <div style="height:1.5rem"></div>'
    else:
        intro = "\n".join("      <p>%s</p>" % t for t in p["intro"])

    plans, plans_dir = (load_plans(p) if p.get("plans") else ([], ""))
    if plans and p.get("plans_only_priced"):
        priced = price_index(p["tables"], plans)
        plans = [pl for pl in plans if pl["slug"] in priced]
    tables = "\n".join(table_html(t) for t in (link_plan_rows(p["tables"], plans) if plans else p["tables"]))

    plans_link = ""
    if p.get("plans_link"):
        href, label = p["plans_link"]
        plans_link = ('\n  <p class="plans-link"><a href="%s">%s &rarr;</a></p>' % (href, label))

    incentives = "\n".join("        <li>%s</li>" % i for i in p["incentives"])

    if p["deposit"]:
        drows = "\n".join(
            '          <div class="dep-row"><span class="dep-when">%s</span>'
            '<span class="dep-amt">%s</span></div>' % (w, a)
            for w, a in p["deposit"]["rows"])
        deposit = """      <div class="dep-card">
        <h3 class="side-title">%s</h3>
%s
        <p class="dep-foot">%s</p>
      </div>""" % (p["deposit"]["title"], drows, p["deposit"]["foot"])
    else:
        deposit = ""

    commute = "\n".join(
        '        <div class="cm-row"><span class="cm-time">%s</span>'
        '<span class="cm-place">%s</span></div>' % (t, pl) for t, pl in p["commute"])

    gallery = "\n".join(
        '      <figure class="gal-item">%s<figcaption>%s</figcaption></figure>'
        % (picture(n, a, "(max-width: 700px) 100vw, 50vw", CARD_W), a)
        for n, a in p["gallery"])

    hub = dict(DEFAULT_HUB, **p.get("hub", {}))
    if p.get("nearby"):
        others = "\n".join(
            '      <a class="sib" href="%s"><div class="sib-img">%s</div><div class="sib-body">'
            '<span class="sib-lbl">%s</span><span class="sib-name">%s &rarr;</span></div></a>'
            % (n["href"], picture(n["image"], n["alt"], "(max-width: 700px) 50vw, 25vw", CARD_W).replace("\n      ", ""),
               n["label"], n["name"])
            for n in p["nearby"])
    else:
        others = "\n".join(
            '      <a class="sib" href="%s.html"><div class="sib-img">%s</div><div class="sib-body">'
            '<span class="sib-lbl">Also in %s%s</span>'
            '<span class="sib-name">%s &rarr;</span></div></a>'
            % (s, picture(PROJECTS[s]["card"]["image"], PROJECTS[s]["card"]["image_alt"],
                          "(max-width: 700px) 50vw, 25vw", CARD_W).replace("\n      ", ""),
               hub["name"],
               " &middot; sold out" if PROJECTS[s].get("status") == "Sold out"
               else " &middot; coming soon" if PROJECTS[s].get("status_kind") == "new" else "",
               SIBLINGS[s])
            for s in ORDER if s != slug)

    status_badge = ""
    if p.get("status"):
        kind = p.get("status_kind", "")
        status_badge = ('<div class="hero-status%s">%s</div>\n    '
                        % (" " + kind if kind else "", p["status"]))

    logos = ""
    if p.get("logos"):
        logos = '      <div class="logo-row">%s</div>\n' % "".join(
            '<img src="images/towns/%s" alt="%s" height="%d" loading="lazy" decoding="async">'
            % (f, html.escape(alt, quote=True), h) for f, alt, h in p["logos"])

    register_section = hero_cta = ""
    if p.get("register"):
        rg = dict(p["register"])
        n_preview = len([x for x in p.get("plans_preview", []) if any(pl["slug"] == x for pl in plans)])
        counts = {"{n}": str(len(plans)), "{preview}": NUMBER_WORDS.get(n_preview, str(n_preview)).capitalize(),
                  "{locked}": str(len(plans) - n_preview)}
        for k in ("title", "text", "button", "done_title", "done_text"):
            if k in rg:
                for a, b in counts.items():
                    rg[k] = rg[k].replace(a, b)
        hero_cta = '\n    <a class="hero-cta" href="%s">%s &rarr;</a>' % (rg.get("hero_href", "#register"), rg["hero_button"])
        register_section = REGISTER_HTML % {
            "title": rg["title"], "text": rg["text"], "button": rg["button"],
            "building": html.escape(p["name"].replace("&amp;", "&"), quote=True),
            "done_title": rg.get("done_title", "You&rsquo;re on the list."),
            "done_text": rg.get("done_text", "You&rsquo;ll get the price list and floor plans as soon as "
                                "they&rsquo;re released. Questions before then? Call or text "
                                "<a href=\"tel:6479240848\">647-924-0848</a>."),
        }

    blocks = {}
    if p.get("deposit_example"):
        blocks["deposit_example"] = deposit_example_html(p["deposit_example"])
    if p.get("setting"):
        v = p["setting"]
        blocks["setting"] = ("""<section>
  <div class="setting">
    <div class="setting-media">%s</div>
    <div>
      <div class="sec-eyebrow">%s</div>
      <h2 class="sec-title">%s</h2>
%s
    </div>
  </div>
</section>
""" % (picture(v["image"], v["image_alt"], "(max-width: 1000px) 80vw, 320px", CARD_W),
       v["eyebrow"], v["title"],
       "\n".join("      <p>%s</p>" % t for t in v["text"])))
    if p.get("site_plan"):
        sp = p["site_plan"]
        blocks["site_plan"] = ("""<section>
  <div class="sec-eyebrow">Site plan</div>
  <h2 class="sec-title">%s</h2>
  <div class="siteplan">
    <figure>%s</figure>
    <div>
      <h3 class="side-title">%s</h3>
%s
    </div>
  </div>
</section>
""" % (sp["title"],
       picture(sp["image"], sp["alt"], "(max-width: 1000px) 100vw, 56vw", [480, 800, 1280, 1920],
               style="aspect-ratio: %s" % sp["ratio"] if sp.get("ratio") else ""),
       sp.get("side_title", "What surrounds it"),
       "\n".join('      <div class="cm-row"><span class="cm-time">%s</span>'
                 '<span class="cm-place">%s</span></div>' % r for r in sp["rows"])))
    split = p.get("hero_layout") == "split"
    hero_sizes = "(min-width: 1000px) 45vw, 100vw" if split else "100vw"
    hero_pic = picture(p["hero"], p["hero_alt"], hero_sizes, HERO_W, cls="hero-img", eager=True, phone_max=800, mid_max=1920)
    hero_preload = ""
    if have(p["hero"], 1280, "avif"):
        # preload the laptop ladder (up to 1920); phones and big screens fetch from the <picture>
        hero_preload = (
            '\n  <link rel="preload" as="image" type="image/avif" media="(min-width: 701px) and (max-width: 1600px)" '
            'imagesizes="%s" imagesrcset="%s">'
            % (hero_sizes, ", ".join("images/towns/%s-%d.avif %dw" % (p["hero"], w, w)
                                     for w in HERO_W if have(p["hero"], w, "avif") and w <= 1920)))

    blocks["pricing"] = """<section id="pricing">
  <div class="sec-eyebrow">Pricing</div>
  <h2 class="sec-title">%s</h2>
%s%s
</section>
""" % (p.get("pricing_title", "Models &amp; <em>prices</em>"), tables, plans_link)
    blocks["overview"] = """<section>
  <div class="overview">
    <div>
      <div class="sec-eyebrow">Overview</div>
      <h2 class="sec-title">About <em>%s</em></h2>
%s
%s    </div>
    <div>
      <h3 class="side-title">Getting around</h3>
%s
    </div>
  </div>
</section>
""" % (p["name"], intro, logos, commute)
    blocks["incentives"] = """<section>
  <div class="two-col">
    <div>
      <div class="sec-eyebrow">What&rsquo;s included</div>
      <h2 class="sec-title">%s</h2>
      <ul class="inc-list">
%s
      </ul>
    </div>
    <div>
%s
    </div>
  </div>
</section>
""" % (p.get("incentives_title", "Current <em>incentives</em>"), incentives, deposit)
    blocks["gallery"] = """<section id="gallery">
  <div class="sec-eyebrow">Gallery</div>
  <h2 class="sec-title">%s</h2>
  <div class="gal">
%s
  </div>
</section>
""" % (p.get("gallery_title", "Renderings"), gallery)
    blocks["nearby"] = """<section>
  <div class="sec-eyebrow">Nearby</div>
  <h2 class="sec-title">%s</h2>
  <div class="sibs">
%s
  </div>
</section>
""" % (p.get("nearby_title", "More townhomes in <em>%s</em>" % hub["name"]), others)
    if p.get("video"):
        # a YouTube clip loads only when tapped: a poster and a play button until then
        v = p["video"]
        start = "&start=%d" % v["start"] if v.get("start") else ""
        blocks["video"] = """<section id="video">
  <div class="sec-eyebrow">%s</div>
  <h2 class="sec-title">%s</h2>
  <div class="video" id="video-box" data-src="https://www.youtube-nocookie.com/embed/%s?autoplay=1&rel=0%s">
    <img src="https://i.ytimg.com/vi/%s/maxresdefault.jpg" alt="" loading="lazy" decoding="async">
    <button type="button" class="video-play" aria-label="Play video"><span></span></button>
  </div>
</section>
<script>
(function () {
  var box = document.getElementById('video-box'); if (!box) return;
  box.addEventListener('click', function () {
    var f = document.createElement('iframe');
    f.src = box.getAttribute('data-src'); f.title = 'Video'; f.allow = 'autoplay; encrypted-media; picture-in-picture'; f.allowFullscreen = true;
    box.innerHTML = ''; box.appendChild(f); box.classList.add('is-on');
  }, { once: true });
})();
</script>
""" % (v.get("eyebrow", "Video"), v["title"], v["id"], start, v["id"])
    gate = bool(plans) and p.get("plans_gate", True)
    if plans and p.get("featured"):
        feat = [pl for x in p["featured"] for pl in plans if pl["slug"] == x]
        blocks["featured"] = plans_section(p, feat, plans_dir, featured=True)
        plans = [pl for pl in plans if pl["slug"] not in p["featured"]]
    if p.get("showcase"):
        blocks["showcase"] = showcase_html(p, [pl for pl in plans if not gate], plans_dir)
    if plans:
        # gated: the form sits inside the plan section, between previews and locked plans
        blocks["plans"] = plans_section(p, plans, plans_dir, register_section if gate else "")
    if register_section and not gate:
        blocks["register"] = register_section
    order = p.get("order", ["register", "overview", "pricing", "plans", "incentives", "deposit_example",
                            "setting", "site_plan", "gallery", "nearby"])
    unknown = [k for k in order if k not in ("register", "overview", "pricing", "plans", "incentives",
                                             "deposit_example", "setting", "site_plan", "gallery", "nearby", "video", "featured", "showcase")]
    if unknown:
        raise SystemExit("%s: unknown section(s) in order: %s" % (slug, unknown))
    # photos sit right under the floor plans: swipe through plans, then swipe through pictures
    if "gallery" in order and "plans" in order:
        order = [k for k in order if k != "gallery"]
        order.insert(order.index("plans") + 1, "gallery")
    body = "\n".join(blocks[k] for k in order if k in blocks)

    return TEMPLATE.format(
        body=body,
        extra_css=PLANS_CSS if plans else "",
        name=p["name"], builder=p["builder"], tagline=p["tagline"],
        address=p["address"], area=p["area"], meta=p["meta"],
        hero_pic=hero_pic, hero_preload=hero_preload,
        facts=facts, source=p["source"], status_badge=status_badge,
        hero_cta=hero_cta,
        pixel=META_PIXEL, hero_class=" split" if split else "",
        cta_line=p.get("cta_line", "Sold out &mdash; ask what&rsquo;s coming next nearby."
                       if p.get("status") == "Sold out" else "Let&rsquo;s talk floor plans."),
        price_from=dict(p["facts"])["From"],
        name_url=quote(p["name"].replace("&amp;", "&")),
        hub_name=hub["name"], hub_href=hub["href"],
        hub_extra=('  <a href="%s" class="nav-back nav-compare">%s</a>\n' % (hub["extra_href"], hub["extra_label"])
                   if hub.get("extra_href") else ""),
    )


REGISTER_HTML = """
<section class="reg" id="register">
  <div class="reg-inner">
    <div class="reg-copy">
      <div class="sec-eyebrow">Register</div>
      <h2 class="sec-title">%(title)s</h2>
      <p>%(text)s</p>
    </div>
    <form class="reg-form" id="reg-form" novalidate>
      <label>Full name<input type="text" name="name" autocomplete="name" required></label>
      <label>Phone<input type="tel" name="phone" autocomplete="tel" inputmode="tel" required></label>
      <label>Email <span>(optional)</span><input type="email" name="email" autocomplete="email"></label>
      <input type="text" name="website" tabindex="-1" autocomplete="off" aria-hidden="true" class="reg-hp">
      <button type="submit">%(button)s</button>
      <p class="reg-msg" id="reg-msg" role="status"></p>
      <p class="reg-fine">No spam. Your details go only to Nikhil Oberoi, the broker behind CondosAround. <a href="../privacy.html" style="color:inherit">Privacy policy</a>.</p>
    </form>
    <div class="reg-done" id="reg-done" hidden>
      <div class="reg-done-mark">&#10003;</div>
      <h3>%(done_title)s</h3>
      <p>%(done_text)s</p>
    </div>
  </div>
</section>
<script>
(function () {
  var form = document.getElementById('reg-form');
  if (!form) return;
  var msg = document.getElementById('reg-msg');
  var qs = new URLSearchParams(location.search);
  form.addEventListener('submit', function (e) {
    e.preventDefault();
    var name = form.name.value.trim(), phone = form.phone.value.trim(), email = form.email.value.trim();
    if (name.length < 2) { msg.textContent = 'Please enter your name.'; form.name.focus(); return; }
    if (phone.replace(/\\D/g, '').length < 10) { msg.textContent = 'Please enter a 10-digit phone number.'; form.phone.focus(); return; }
    var btn = form.querySelector('button'); btn.disabled = true; msg.textContent = 'Sending\u2026';
    fetch('/.netlify/functions/save-lead', {
      method: 'POST', headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ name: name, phone: phone, email: email, building: '%(building)s',
        date: new Date().toISOString(), website: form.website.value,
        utm_source: qs.get('utm_source') || '', utm_campaign: qs.get('utm_campaign') || '' })
    }).then(function (r) {
      if (!r.ok) throw new Error(r.status);
      try { localStorage.setItem('ca_registered', 'true'); } catch (err) {}
      if (window.fbq) fbq('track', 'Lead', { content_name: '%(building)s' });
      form.hidden = true; document.getElementById('reg-done').hidden = false;
      if (window.caUnlockPlans) window.caUnlockPlans();
    }).catch(function () {
      btn.disabled = false;
      msg.textContent = 'That did not go through. Please try again, or text 647-924-0848.';
    });
  });
})();
</script>
"""


TEMPLATE = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>{name} &mdash; {builder} &middot; {hub_name} | CondosAround.com</title>
  <meta name="description" content="{meta}" />
  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
  <link href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:ital,wght@0,300;0,400;0,600;1,300;1,400&family=Outfit:wght@300;400;500;600&display=swap" rel="stylesheet" />{hero_preload}
  <style>
    em, i, cite {{ font-style: normal; }} .nav-logo em, .footer-logo em, .logo em {{ font-style: italic; }}
    :root {{ --navy: #002244; --navy-deep: #001a35; --gold: #c9a84c; --gold-soft: #e2c684;
             --white: #fff; --off-white: #faf8f4; --cream: #f3ede2; --text: #1a1a18;
             --text-mid: #4a4a46; --text-muted: #8a8a84; --border: rgba(0,34,68,0.13); }}
    * {{ margin: 0; padding: 0; box-sizing: border-box; }}
    html {{ scroll-behavior: smooth; }}
    html, body {{ overflow-x: hidden; max-width: 100%; }}
    body {{ font-family: 'Outfit', sans-serif; background: var(--off-white); color: var(--text); }}
    img {{ max-width: 100%; display: block; }}

    nav {{ display: flex; align-items: center; justify-content: space-between; gap: 1rem;
           padding: 1.15rem 3rem; background: rgba(250,248,244,0.95); backdrop-filter: blur(12px);
           border-bottom: 1px solid var(--border); position: sticky; top: 0; z-index: 100; }}
    .nav-logo {{ font-family: 'Cormorant Garamond', serif; font-size: 1.25rem; color: var(--text); text-decoration: none; }}
    .nav-logo em {{ font-style: italic; color: var(--navy); }}
    .nav-back {{ font-size: 0.7rem; letter-spacing: 0.1em; text-transform: uppercase;
                 color: var(--text-muted); text-decoration: none; }}
    .nav-back:hover {{ color: var(--navy); }}
    .nav-cta {{ background: var(--navy); color: #fff; padding: 0.6rem 1.4rem; border-radius: 2px;
                text-decoration: none; font-size: 0.82rem; white-space: nowrap; }}
    nav > a {{ white-space: nowrap; }}
    .nav-back .nb-short {{ display: none; }}

    .hero {{ position: relative; min-height: 66vh; display: flex; align-items: flex-end; background: var(--navy-deep); }}
    .hero picture, .hero .hero-img {{ position: absolute; inset: 0; width: 100%; height: 100%; }}
    .hero .hero-img {{ object-fit: cover; object-position: center 55%; }}
    .hero::after {{ content: ''; position: absolute; inset: 0; z-index: 1;
      background: linear-gradient(180deg, rgba(0,18,38,0.25) 0%, rgba(0,18,38,0.55) 45%, rgba(0,18,38,0.93) 100%); }}
    .hero-inner {{ position: relative; z-index: 2; padding: 5rem 3rem 2.5rem; width: 100%; }}
    .hero-builder {{ font-size: 0.66rem; letter-spacing: 0.2em; text-transform: uppercase; color: var(--gold); margin-bottom: 0.9rem; }}
    .hero-status {{ display: inline-block; background: rgba(122,38,38,0.95); color: #fff; font-size: 0.66rem;
                    font-weight: 600; letter-spacing: 0.16em; text-transform: uppercase; padding: 0.42rem 0.9rem;
                    border-radius: 2px; margin-bottom: 1rem; }}
    .hero-status.new {{ background: rgba(201,168,76,0.96); color: #17130a; }}
    .hero-status.live {{ background: rgba(0,34,68,0.92); color: #fff; }}
    .hero-title {{ font-family: 'Cormorant Garamond', serif; font-size: clamp(2.4rem, 5.5vw, 4.4rem);
                   font-weight: 300; line-height: 1.02; color: #fff; margin-bottom: 0.7rem; }}
    .hero-tag {{ font-family: 'Cormorant Garamond', serif; font-style: normal; font-weight: 500; font-size: 1.45rem; line-height: 1.35; color: #fff; text-shadow: 0 1px 12px rgba(0,0,0,0.55); margin-bottom: 0.9rem; }}
    .hero-addr {{ font-size: 0.88rem; color: rgba(255,255,255,0.62); }}
    .hero-credit {{ position: absolute; right: 1rem; bottom: 0.45rem; z-index: 2; font-size: 0.56rem; color: rgba(255,255,255,0.32); }}

    /* split hero (desktop only): for portrait renderings that a full-bleed band would butcher */
    @media (min-width: 1000px) {{
      .hero.split {{ display: grid; grid-template-columns: 1.25fr 1fr; align-items: stretch; min-height: 72vh;
                     background: linear-gradient(155deg, #001429 0%, #002244 100%); }}
      .hero.split::after {{ display: none; }}
      .hero.split picture {{ position: relative; inset: auto; order: 2; width: auto; height: auto; min-height: 72vh; }}
      .hero.split .hero-img {{ object-position: 62% 88%; }}
      .hero.split .hero-inner {{ order: 1; display: flex; flex-direction: column; justify-content: center;
                                 padding: 4rem 4rem 4rem 3rem; }}
      .hero.split .hero-title {{ font-size: clamp(3.2rem, 5vw, 5.4rem); margin-bottom: 1rem; }}
      .hero.split .hero-tag {{ font-size: 1.6rem; margin-bottom: 1.4rem; }}
      .hero.split .hero-addr {{ font-size: 0.95rem; padding-top: 1.4rem; border-top: 1px solid rgba(255,255,255,0.14); max-width: 460px; }}
      .hero.split .hero-status {{ align-self: flex-start; }}
    }}

    .hero-cta {{ display: inline-block; margin-top: 1.6rem; background: var(--gold); color: #17130a; text-decoration: none;
                 font-size: 0.74rem; font-weight: 600; letter-spacing: 0.1em; text-transform: uppercase;
                 padding: 0.95rem 1.7rem; border-radius: 2px; align-self: flex-start; transition: background 0.2s; }}
    .hero-cta:hover {{ background: #d6b85e; }}

    section.reg {{ background: var(--cream); padding-top: 3.5rem; padding-bottom: 3.5rem; scroll-margin-top: 70px; }}
    .reg-inner {{ display: grid; grid-template-columns: 1fr 1.05fr; gap: 4rem; align-items: center; max-width: 1180px; }}
    .reg-copy .sec-title {{ margin-bottom: 1rem; }}
    .reg-copy p {{ font-size: 1rem; line-height: 1.8; color: var(--text-mid); font-weight: 300; max-width: 460px; }}
    .reg-form, .reg-done {{ background: #fff; border: 1px solid #e3dccb; border-radius: 12px; padding: 1.75rem; }}
    .reg-form label {{ display: block; font-size: 0.66rem; letter-spacing: 0.11em; text-transform: uppercase;
                       color: var(--text-muted); margin-bottom: 1rem; }}
    .reg-form label span {{ text-transform: none; letter-spacing: 0; }}
    .reg-form input[type=text], .reg-form input[type=tel], .reg-form input[type=email] {{
      display: block; width: 100%; margin-top: 0.4rem; padding: 0.85rem 0.9rem; font: inherit; font-size: 16px;
      letter-spacing: 0; text-transform: none; color: var(--text); background: var(--off-white);
      border: 1px solid #ddd6c6; border-radius: 4px; }}
    .reg-form input:focus {{ outline: 2px solid var(--gold); outline-offset: 1px; border-color: var(--gold); }}
    .reg-hp {{ position: absolute !important; left: -9999px; width: 1px; height: 1px; opacity: 0; }}
    .reg-form button {{ width: 100%; margin-top: 0.35rem; padding: 1rem; border: none; border-radius: 3px; cursor: pointer;
                        background: var(--navy); color: #fff; font: inherit; font-size: 0.78rem; font-weight: 500;
                        letter-spacing: 0.1em; text-transform: uppercase; transition: background 0.2s; }}
    .reg-form button:hover {{ background: #0b3358; }}
    .reg-form button:disabled {{ opacity: 0.6; cursor: default; }}
    .reg-msg {{ min-height: 1.2em; margin-top: 0.7rem; font-size: 0.8rem; color: #7a2626; }}
    .reg-fine {{ font-size: 0.7rem; color: var(--text-muted); line-height: 1.6; margin-top: 0.35rem; }}
    .reg-done {{ text-align: center; padding: 2.5rem 1.75rem; }}
    .reg-done[hidden], .reg-form[hidden] {{ display: none; }}
    .reg-done-mark {{ width: 46px; height: 46px; line-height: 46px; border-radius: 50%; background: var(--navy); color: var(--gold-soft);
                      font-size: 1.3rem; margin: 0 auto 1rem; }}
    .reg-done h3 {{ font-family: 'Cormorant Garamond', serif; font-size: 1.7rem; font-weight: 400; margin-bottom: 0.6rem; }}
    .reg-done p {{ font-size: 0.92rem; line-height: 1.7; color: var(--text-mid); }}
    .reg-done a {{ color: var(--navy); font-weight: 600; }}

    .facts {{ display: grid; grid-template-columns: repeat(6, 1fr); background: var(--navy); }}
    .fact {{ padding: 1.5rem 1.25rem; border-right: 1px solid rgba(255,255,255,0.09); }}
    .fact:last-child {{ border-right: none; }}
    .fact-lbl {{ font-size: 0.58rem; letter-spacing: 0.13em; text-transform: uppercase; color: rgba(255,255,255,0.42); margin-bottom: 0.4rem; }}
    .fact-val {{ font-family: 'Cormorant Garamond', serif; font-size: 1.4rem; color: var(--gold-soft); line-height: 1.15; }}

    section {{ padding: 4.5rem 3rem; border-bottom: 1px solid var(--border); }}
    .sec-eyebrow {{ font-size: 0.63rem; letter-spacing: 0.2em; text-transform: uppercase; color: var(--gold); margin-bottom: 0.7rem; }}
    .sec-title {{ font-family: 'Cormorant Garamond', serif; font-size: clamp(1.9rem, 3vw, 2.7rem); font-weight: 300; line-height: 1.12; margin-bottom: 1.75rem; }}
    .sec-title em {{ font-style: normal; color: var(--navy); }}

    .overview {{ display: grid; grid-template-columns: 1.35fr 1fr; gap: 4rem; align-items: start; }}
    .overview p {{ font-size: 1rem; line-height: 1.85; color: var(--text-mid); font-weight: 300; margin-bottom: 1.15rem; }}
    .side-title {{ font-family: 'Cormorant Garamond', serif; font-size: 1.3rem; font-weight: 400; margin-bottom: 1.1rem; }}
    .cm-row {{ display: flex; gap: 1rem; padding: 0.72rem 0; border-bottom: 1px solid var(--border); font-size: 0.86rem; }}
    .cm-row:last-child {{ border-bottom: none; }}
    .cm-time {{ color: var(--navy); font-weight: 600; min-width: 6.5rem; }}
    .cm-place {{ color: var(--text-mid); }}

    .tbl-block {{ margin-bottom: 3rem; }}
    .tbl-block:last-child {{ margin-bottom: 0; }}
    .tbl-title {{ font-family: 'Cormorant Garamond', serif; font-size: 1.5rem; font-weight: 400; margin-bottom: 1rem; }}
    .tbl-scroll {{ overflow-x: auto; border: 1px solid #e8e4dc; border-radius: 10px; background: #fff; }}
    table.dt {{ width: 100%; border-collapse: collapse; min-width: 660px; font-size: 0.85rem; }}
    table.dt th, table.dt td {{ text-align: left; padding: 0.85rem 1.15rem; border-bottom: 1px solid #efebe2; }}
    table.dt thead th {{ background: var(--navy); color: #fff; font-weight: 500; font-size: 0.74rem;
                         letter-spacing: 0.07em; text-transform: uppercase; border-bottom: none; }}
    table.dt tbody tr:last-child td {{ border-bottom: none; }}
    table.dt tr.grp td {{ background: var(--cream); font-size: 0.66rem; letter-spacing: 0.14em;
                          text-transform: uppercase; color: var(--navy); font-weight: 600; }}
    table.dt td.num {{ color: var(--navy); font-weight: 600; white-space: nowrap; }}
    table.dt.compact {{ min-width: 0; }}
    @media (max-width: 700px) {{
      table.dt.compact th, table.dt.compact td {{ padding: 0.75rem 0.6rem; font-size: 0.8rem; }}
      table.dt.compact thead th {{ font-size: 0.6rem; letter-spacing: 0.04em; }}
      table.dt.compact td.num {{ white-space: normal; }}
      table.dt.compact tr.grp td {{ font-size: 0.6rem; }}
    }}
    .tbl-note {{ font-size: 0.72rem; color: var(--text-muted); font-style: normal; line-height: 1.65; margin-top: 0.85rem; }}
    .plans-link {{ margin-top: 1.5rem; }}
    .plans-link a {{ font-size: 0.72rem; letter-spacing: 0.11em; text-transform: uppercase;
                     color: var(--navy); text-decoration: none; border-bottom: 1px solid var(--gold); padding-bottom: 3px; }}

    .two-col {{ display: grid; grid-template-columns: 1.2fr 1fr; gap: 3.5rem; align-items: start; }}
    .inc-list {{ list-style: none; }}
    .inc-list li {{ position: relative; padding-left: 1.5rem; margin-bottom: 0.85rem; font-size: 0.92rem;
                    line-height: 1.7; color: var(--text-mid); }}
    .inc-list li::before {{ content: ''; position: absolute; left: 0; top: 0.62rem; width: 5px; height: 5px;
                            border-radius: 50%; background: var(--gold); }}
    .dep-card {{ background: #fff; border: 1px solid #e8e4dc; border-radius: 10px; padding: 1.75rem; }}
    .dep-row {{ display: flex; justify-content: space-between; gap: 1rem; padding: 0.7rem 0;
                border-bottom: 1px solid var(--border); font-size: 0.85rem; }}
    .dep-row:last-of-type {{ border-bottom: none; }}
    .dep-when {{ color: var(--text-muted); }}
    .dep-amt {{ color: var(--navy); font-weight: 600; text-align: right; }}
    .dep-amt .dim {{ color: var(--text-muted); font-weight: 300; font-size: 0.78rem; }}
    .dep-foot {{ font-size: 0.72rem; color: var(--text-muted); font-style: normal; line-height: 1.65;
                 margin-top: 1.1rem; padding-top: 1.1rem; border-top: 1px solid var(--border); }}

    .dx-intro {{ font-size: 1rem; line-height: 1.8; color: var(--text-mid); font-weight: 300; max-width: 640px; margin: -0.5rem 0 2.25rem; }}
    .dx-grid {{ display: grid; grid-template-columns: repeat(2, 1fr); gap: 1.75rem; align-items: start; }}
    .dx-card {{ background: #fff; border: 1px solid #e8e4dc; border-radius: 10px; overflow: hidden; }}
    .dx-head {{ display: flex; justify-content: space-between; align-items: flex-end; gap: 1rem; padding: 1.4rem 1.6rem; background: var(--navy); color: #fff; }}
    .dx-name {{ font-family: 'Cormorant Garamond', serif; font-size: 1.45rem; line-height: 1.15; }}
    .dx-sub {{ font-size: 0.7rem; color: rgba(255,255,255,0.55); margin-top: 0.35rem; line-height: 1.5; }}
    .dx-total {{ font-family: 'Cormorant Garamond', serif; font-size: 1.7rem; color: var(--gold-soft); text-align: right; white-space: nowrap; line-height: 1; }}
    .dx-total span {{ display: block; font-family: 'Outfit', sans-serif; font-size: 0.56rem; letter-spacing: 0.13em; text-transform: uppercase; color: rgba(255,255,255,0.45); margin-top: 0.4rem; }}
    .dx-list {{ list-style: none; position: relative; padding: 0.5rem 1.6rem 0.75rem 3.1rem; }}
    .dx-list::before {{ content: ''; position: absolute; left: 1.95rem; top: 1.6rem; bottom: 2.4rem; width: 1px; background: #d9d3c5; }}
    .dx-step {{ position: relative; display: grid; grid-template-columns: 1fr auto; gap: 0.55rem 1rem; padding: 0.95rem 0; border-bottom: 1px solid var(--border); }}
    .dx-step:last-child {{ border-bottom: none; }}
    .dx-step::before {{ content: ''; position: absolute; left: -1.5rem; top: 1.25rem; width: 11px; height: 11px; border-radius: 50%; background: var(--gold); box-shadow: 0 0 0 3px #fff; }}
    .dx-step.is-occ::before {{ background: var(--navy); }}
    .dx-date {{ font-size: 0.95rem; font-weight: 500; color: var(--text); }}
    .dx-date span, .dx-amt span {{ display: block; font-size: 0.7rem; font-weight: 300; color: var(--text-muted); margin-top: 0.15rem; }}
    .dx-amt {{ font-size: 0.95rem; font-weight: 600; color: var(--navy); text-align: right; }}
    .dx-bar {{ grid-column: 1 / -1; height: 3px; border-radius: 2px; background: var(--cream); overflow: hidden; }}
    .dx-bar i {{ display: block; height: 100%; background: var(--navy); border-radius: 2px; }}
    .dx-step.is-occ .dx-bar i {{ background: var(--gold); }}

    .gal {{ display: grid; grid-template-columns: repeat(2, 1fr); gap: 1.5rem; }}
    .gal-item {{ margin: 0; border-radius: 10px; overflow: hidden; background: var(--cream); }}
    .gal-item img {{ width: 100%; aspect-ratio: 16/10; object-fit: cover; transition: transform 0.5s; }}
    .gal-item:hover img {{ transform: scale(1.03); }}
    .gal-item figcaption {{ font-size: 0.7rem; color: var(--text-muted); padding: 0.7rem 0.15rem 0; }}

    .sibs {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(260px, 1fr)); gap: 1.25rem; }}

    .video {{ position: relative; max-width: 960px; aspect-ratio: 16/9; background: #000; border-radius: 10px; overflow: hidden; cursor: pointer; }}
    .video img, .video iframe {{ position: absolute; inset: 0; width: 100%; height: 100%; object-fit: cover; border: 0; }}
    .video-play {{ position: absolute; inset: 0; margin: auto; width: 74px; height: 74px; border-radius: 50%; border: none; cursor: pointer;
                   background: rgba(0,34,68,0.92); box-shadow: 0 6px 24px rgba(0,0,0,0.35); transition: transform 0.2s, background 0.2s; }}
    .video-play span {{ position: absolute; left: 30px; top: 22px; border-style: solid; border-width: 15px 0 15px 24px; border-color: transparent transparent transparent #fff; }}
    .video:hover .video-play {{ transform: scale(1.06); background: var(--navy); }}

    .logo-row {{ display: flex; align-items: center; gap: 2.25rem; flex-wrap: wrap; margin-top: 2.25rem;
                 padding-top: 1.75rem; border-top: 1px solid var(--border); }}
    .logo-row img {{ width: auto; opacity: 0.78; }}

    .setting {{ display: grid; grid-template-columns: minmax(220px, 320px) 1fr; gap: 4.5rem; align-items: center; }}
    .setting p {{ font-size: 1rem; line-height: 1.85; color: var(--text-mid); font-weight: 300;
                  margin-bottom: 1.15rem; max-width: 560px; }}
    .setting-media img {{ width: 100%; aspect-ratio: 4/5; object-fit: cover; border-radius: 12px; }}

    .siteplan {{ display: grid; grid-template-columns: 1.3fr 1fr; gap: 3.5rem; align-items: start; }}
    .siteplan figure {{ margin: 0; border-radius: 10px; overflow: hidden; border: 1px solid #e8e4dc; background: var(--cream); }}
    .siteplan img {{ width: 100%; height: auto; aspect-ratio: 1/1; }}
    .sib {{ display: block; background: #fff; border: 1px solid #e8e4dc; border-radius: 10px; overflow: hidden;
            text-decoration: none; transition: border-color 0.2s, transform 0.2s; }}
    .sib-img img {{ display: block; width: 100%; aspect-ratio: 16/10; object-fit: cover; }}
    .sib-body {{ padding: 1.1rem 1.35rem 1.25rem; }}
    .sib:hover {{ border-color: var(--gold); transform: translateY(-2px); }}
    .sib-lbl {{ display: block; font-size: 0.6rem; letter-spacing: 0.14em; text-transform: uppercase;
                color: var(--text-muted); margin-bottom: 0.4rem; }}
    .sib-name {{ display: block; font-family: 'Cormorant Garamond', serif; font-size: 1.3rem; color: var(--navy); }}

    .cta {{ background: var(--text); padding: 4rem 3rem; display: flex; align-items: center;
            justify-content: space-between; gap: 2rem; flex-wrap: wrap; border: none; }}
    .cta-h {{ font-family: 'Cormorant Garamond', serif; font-size: clamp(1.6rem, 2.5vw, 2.3rem); font-weight: 300; color: #fff; }}
    .cta-h em {{ font-style: normal; color: var(--gold); }}
    .cta-actions {{ display: flex; gap: 1rem; flex-wrap: wrap; }}
    .btn-w {{ background: #fff; color: var(--text); padding: 0.85rem 2rem; border-radius: 2px; text-decoration: none;
              font-size: 0.74rem; letter-spacing: 0.1em; text-transform: uppercase; font-weight: 500; }}
    .btn-o {{ color: var(--gold); border: 1px solid var(--gold); padding: 0.85rem 2rem; border-radius: 2px;
              text-decoration: none; font-size: 0.74rem; letter-spacing: 0.1em; text-transform: uppercase; }}

    .disclaimer {{ padding: 2.25rem 3rem; background: var(--cream); font-size: 0.7rem; line-height: 1.75;
                   color: var(--text-muted); font-style: normal; border: none; }}
    footer {{ background: var(--text); padding: 2rem 3rem; display: flex; justify-content: space-between;
              align-items: center; flex-wrap: wrap; gap: 1rem; font-size: 0.72rem; color: rgba(255,255,255,0.3); }}
    .footer-logo {{ font-family: 'Cormorant Garamond', serif; font-size: 1rem; color: rgba(255,255,255,0.5); }}
    .footer-logo em {{ font-style: italic; color: var(--gold); opacity: 0.75; }}

    @media (max-width: 1000px) {{
      .facts {{ grid-template-columns: repeat(3, 1fr); }}
      .fact:nth-child(3n) {{ border-right: none; }}
      .fact:nth-child(-n+3) {{ border-bottom: 1px solid rgba(255,255,255,0.09); }}
      .overview, .two-col, .siteplan {{ grid-template-columns: 1fr; gap: 2.5rem; }}
      .reg-inner {{ grid-template-columns: 1fr; gap: 1.75rem; }}
      .dx-grid {{ grid-template-columns: 1fr; }}
      .setting {{ grid-template-columns: 1fr; gap: 2.5rem; }}
      .setting-media {{ max-width: 340px; }}
    }}
    @media (max-width: 700px) {{
      nav {{ padding: 0.8rem 1rem; gap: 0.5rem; }}
      .nav-logo {{ display: none; }}
      .nav-compare {{ display: none; }}
      .nav-back .nb-long {{ display: none; }}
      .nav-back .nb-short {{ display: inline; }}
      .nav-cta {{ padding: 0.6rem 0.95rem; font-size: 0.8rem; }}
      .hero {{ min-height: 50vh; }}
      .hero .hero-img {{ object-position: center 62%; }}
      .hero-inner {{ padding: 3.5rem 1.25rem 2rem; }}
      section, .cta, .disclaimer, footer {{ padding-left: 1.25rem; padding-right: 1.25rem; }}
      section {{ padding-top: 3rem; padding-bottom: 3rem; }}
      .facts {{ grid-template-columns: repeat(2, 1fr); }}
      .fact:nth-child(3n) {{ border-right: 1px solid rgba(255,255,255,0.09); }}
      .fact:nth-child(2n) {{ border-right: none; }}
      .gal {{ grid-template-columns: 1fr; }}
      .sibs {{ grid-template-columns: 1fr 1fr; gap: 0.85rem; }}
      .sib-body {{ padding: 0.85rem 0.95rem 0.95rem; }}
      .sib-name {{ font-size: 1.1rem; }}
      .logo-row {{ gap: 1.5rem; }}
      .dx-head {{ padding: 1.2rem 1.1rem; }}
      .dx-name {{ font-size: 1.25rem; }}
      .dx-total {{ font-size: 1.45rem; }}
      .dx-list {{ padding: 0.35rem 1.1rem 0.6rem 2.6rem; }}
      .dx-list::before {{ left: 1.45rem; }}
      .logo-row img {{ max-height: 22px; }}
    }}
  {extra_css}</style>
{pixel}
</head>
<body>

<nav>
  <a href="../index.html" class="nav-logo">Condos<em>Around</em></a>
  <a href="{hub_href}" class="nav-back">&larr; <span class="nb-long">{hub_name}</span><span class="nb-short">Back</span></a>
{hub_extra}  <a href="tel:6479240848" class="nav-cta">647-924-0848</a>
</nav>

<header class="hero{hero_class}">
  {hero_pic}
  <div class="hero-inner">
    {status_badge}<div class="hero-builder">{builder} &middot; {area}</div>
    <h1 class="hero-title">{name}</h1>
    <div class="hero-tag">{tagline}</div>
    <div class="hero-addr">{address}</div>{hero_cta}
  </div>
  <div class="hero-credit">Artist&rsquo;s concept</div>
</header>

<div class="facts">
{facts}
</div>
{body}
<div class="cta">
  <div class="cta-h">Interested in {name}?<br><em>{cta_line}</em></div>
  <div class="cta-actions">
    <a href="tel:6479240848" class="btn-w">Call 647-924-0848</a>
    <a href="sms:6479240848?body=Hi%2C%20I%27d%20like%20information%20on%20{name_url}." class="btn-o">Text for details</a>
  </div>
</div>

<div class="disclaimer">
  Source: {source} Renderings are artist&rsquo;s concept. Prices, sizes, incentives,
  specifications and availability are subject to change without notice and may not reflect
  the current release. Any GST/HST rebate reference depends on purchaser eligibility and on
  legislation being enacted as anticipated. Confirm all figures with the sales office before
  relying on them. Brokers protected. E.&amp;O.E.
</div>

<footer>
  <div class="footer-logo">Condos<em>Around</em></div>
  <div>CondosAround.com &middot; &copy; 2025</div>
</footer>

<script src="../js/save.js"></script>
<script src="../js/sofia.js"></script>
<script src="../js/protect.js"></script>
</body>
</html>
"""


# --------------------------------------------------------------------------
# neighbourhood page: townhome cards + compare table
# --------------------------------------------------------------------------

NB_PAGE = os.path.join(ROOT, "neighbourhoods", "dixie-lakeshore.html")
NB_PREFIX = "../buildings/images/towns/"
NB_CARD_SIZES = "(max-width: 700px) 100vw, (max-width: 1399px) 50vw, 25vw"   # four across
NB_CARD_SIZES_3 = "(max-width: 700px) 100vw, (max-width: 1024px) 50vw, 33vw"  # three across

NB_CSS_START = "    /* towns:generated-css:start (scripts/build_town_pages.py) */"
NB_CSS_END = "    /* towns:generated-css:end */"
NB_CSS = NB_CSS_START + """
    .proj-flag.new { background: rgba(255,255,255,0.96); color: #002244; font-weight: 600; }
    .proj-card.is-new { border-color: #d8cfb8; }
    .proj-grid.n4 { grid-template-columns: repeat(4, 1fr); gap: 1.5rem; }
    .proj-grid.n4 .proj-name { font-size: 1.45rem; }
    .proj-grid.n4 .proj-body { padding: 1.25rem 1.25rem 1.35rem; }
    @media (max-width: 1399px) {
      .proj-grid.n4 { grid-template-columns: repeat(2, 1fr); gap: 1.75rem; }
      .proj-grid.n4 .proj-name { font-size: 1.6rem; }
      .proj-grid.n4 .proj-body { padding: 1.4rem 1.5rem 1.5rem; }
    }
    @media (max-width: 700px) { .proj-grid.n4 { grid-template-columns: 1fr; } }
    table.cmp.n4 { min-width: 1020px; }
    table.cmp.n5 { min-width: 1260px; }
    /* floor plan index: one row per community, plans live on the project pages */
    .fpi { border: 1px solid #e8e4dc; border-radius: 10px; background: #fff; overflow: hidden; }
    .fpi-row { display: grid; grid-template-columns: minmax(220px, 1.3fr) 2.4fr auto; align-items: center; gap: 0.5rem 2rem;
               padding: 1.35rem 1.6rem; border-bottom: 1px solid #efebe2; }
    .fpi-row:last-child { border-bottom: none; }
    .fpi-name { font-family: 'Cormorant Garamond', serif; font-size: 1.45rem; color: #002244; text-decoration: none; line-height: 1.15; }
    .fpi-name small { display: block; font-family: 'Outfit', sans-serif; font-size: 0.6rem; letter-spacing: 0.14em;
                      text-transform: uppercase; color: var(--text-muted); margin-top: 0.35rem; }
    .fpi-cells { display: grid; grid-template-columns: 0.7fr 1fr 1.3fr 1fr; gap: 1rem; }
    .fpi-cell b { display: block; font-weight: 600; font-size: 0.98rem; color: #002244; }
    .fpi-cell small { font-size: 0.58rem; letter-spacing: 0.13em; text-transform: uppercase; color: var(--text-muted); }
    .fpi-go { font-size: 0.68rem; letter-spacing: 0.12em; text-transform: uppercase; color: #002244; text-decoration: none;
              border: 1px solid #c8a96e; border-radius: 999px; padding: 0.6rem 1.1rem; white-space: nowrap; }
    .fpi-go:hover { background: #c8a96e; color: #17130a; }
    .fpi-beds { grid-column: 1 / -1; display: flex; gap: 0.5rem; flex-wrap: wrap; }
    .fpi-beds a, .fpi-beds span { font-size: 0.68rem; letter-spacing: 0.06em; text-transform: uppercase; text-decoration: none;
                                  color: var(--text-mid); background: #f7f3ea; border-radius: 999px; padding: 0.35rem 0.8rem; }
    .fpi-beds a:hover { background: #002244; color: #fff; }
    .fpi-beds b { font-weight: 600; margin-left: 0.2rem; }
    @media (max-width: 900px) {
      .fpi-row { grid-template-columns: 1fr auto; padding: 1.15rem 1.1rem; }
      .fpi-cells { grid-column: 1 / -1; grid-row: 2; grid-template-columns: repeat(4, auto); justify-content: space-between; gap: 0.75rem; }
      .fpi-cell b { font-size: 0.88rem; }
      .fpi-name { font-size: 1.25rem; }
      .fpi-go { padding: 0.5rem 0.85rem; font-size: 0.6rem; }
    }
    table.cmp .cmp-mini { display: block; font-weight: 400; color: var(--text-muted); font-size: 0.74rem; margin-top: 0.15rem; }
    table.cmp th.is-new { background: #0b3358; }
    /* phones: keep the row labels pinned while the communities scroll sideways */
    @media (max-width: 700px) {
      table.cmp th, table.cmp td { padding: 0.8rem 0.85rem; }
      table.cmp td:first-child, table.cmp th:first-child {
        position: sticky; left: 0; z-index: 2; white-space: normal;
        width: 86px; min-width: 86px; max-width: 86px;
        font-size: 0.56rem; letter-spacing: 0.08em; box-shadow: 1px 0 0 #e6e1d6; }
      table.cmp thead th:first-child { z-index: 3; }
      table.cmp tbody td:first-child { background: #fff; }
      table.cmp tbody tr:nth-child(even) td:first-child { background: #fbf9f5; }
      table.cmp.n4 { min-width: 880px; }
      table.cmp.n5 { min-width: 1090px; }
      .cmp-scroll { scroll-snap-type: x proximity; scroll-padding-left: 86px; }
      table.cmp thead th:not(:first-child) { scroll-snap-align: start; }
    }
""" + NB_CSS_END


def _price_number(text):
    digits = "".join(ch for ch in text.split("<")[0] if ch.isdigit())
    return int(digits) if digits else None


def townhomes_section():
    """The whole <section id="townhomes"> block: cards, then the compare table."""
    n = len(ORDER)
    word = NUMBER_WORDS.get(n, str(n))
    sold = [s for s in ORDER if PROJECTS[s].get("status") == "Sold out"]
    upcoming = [s for s in ORDER if PROJECTS[s].get("status_kind") == "new"]
    selling = n - len(sold) - len(upcoming)
    tally = "%d selling now" % selling
    if upcoming:
        tally += " &middot; %d launching" % len(upcoming)
    if sold:
        tally += " &middot; %d sold out" % len(sold)

    cards = []
    for slug in ORDER:
        p, c = PROJECTS[slug], PROJECTS[slug]["card"]
        flag_text, flag_kind = c["flag"]
        is_sold = p.get("status") == "Sold out"
        classes = "proj-card" + (" is-sold" if is_sold else "") + (" is-new" if flag_kind == "new" else "")
        specs = "\n".join(
            '          <div><div class="proj-spec-lbl">%s</div><div class="proj-spec-val">%s</div></div>'
            % kv for kv in c["specs"])
        cards.append("""    <a class="%s" href="../buildings/%s.html">
      <div class="proj-img">
        %s
        <span class="proj-flag%s">%s</span>
      </div>
      <div class="proj-body">
        <div class="proj-builder">%s</div>
        <div class="proj-name">%s</div>
        <div class="proj-loc">%s</div>
        <div class="proj-specs">
%s
        </div>
        <div class="proj-foot">
          <div><div class="proj-price-lbl">Starting from</div><div class="proj-price">%s</div></div>
          <span class="proj-go">View &rarr;</span>
        </div>
      </div>
    </a>""" % (classes, slug,
               picture(c["image"], c["image_alt"], NB_CARD_SIZES if n == 4 else NB_CARD_SIZES_3, CARD_W,
                       prefix=NB_PREFIX).replace("\n      ", ""),
               " " + flag_kind if flag_kind else "", flag_text,
               p["builder"], p["name"], c["location"], specs, c["price"]))

    # lowest starting price among communities you can still buy in
    live = {s: _price_number(PROJECTS[s]["compare"]["price"]) for s in ORDER if s not in sold}
    lowest = min((v, s) for s, v in live.items() if v)[1] if any(live.values()) else None

    head = "".join(
        '\n            <th%s>%s<small>%s%s</small></th>'
        % (' class="is-new"' if PROJECTS[s].get("status_kind") == "new" else "",
           PROJECTS[s]["compare"]["short"], PROJECTS[s]["compare"]["builder"],
           " &middot; Sold out" if s in sold else "")
        for s in ORDER)

    rows = []
    for key, label in COMPARE_ROWS:
        cells = []
        for s in ORDER:
            val = PROJECTS[s]["compare"][key]
            if key == "price":
                if s in sold:
                    cells.append('<td class="hi" style="color:#7a2626;">Sold out'
                                 '<span class="cmp-mini">was %s</span></td>' % val)
                else:
                    cells.append('<td class="hi%s">%s</td>'
                                 % (" cmp-best" if s == lowest else "", val))
            else:
                cells.append("<td>%s</td>" % val)
        rows.append("          <tr>\n            <td>%s</td>\n            %s\n          </tr>"
                    % (label, "\n            ".join(cells)))

    dated = [PROJECTS[s]["compare"]["dated"] for s in ORDER]
    note = ("Figures from builder price lists dated " + ", ".join(dated[:-1]) + " and " + dated[-1]
            + ". $/sq ft is calculated from the starting price and smallest plan. Prices, "
              "incentives and availability change without notice &mdash; confirm with the sales "
              "office before relying on any figure. E.&amp;O.E.")

    return """<section class="cat-band" id="townhomes">
  <div class="cat-head">
    <div>
      <div class="cat-eyebrow">In this neighbourhood</div>
      <h2 class="cat-title">Town<em>homes</em></h2>
      <p class="cat-sub">Ground-related living on the Mississauga waterfront &mdash; rooftop terraces, private garages and outdoor space, minutes from the lake.</p>
    </div>
    <div class="cat-count"><b>%d</b>Communities &middot; %s</div>
  </div>

  <div class="proj-grid n%d">

%s

  </div>

  <!-- ============ COMPARE ============ -->
  <div class="cmp-wrap" id="compare">
    <div class="cmp-title">Compare all <em>%s</em></div>
    <div class="cmp-sub">Side by side, from the current builder price lists.</div>
    <div class="cmp-scroll">
      <table class="cmp n%d">
        <thead>
          <tr>
            <th></th>%s
          </tr>
        </thead>
        <tbody>
%s
        </tbody>
      </table>
    </div>
    <p class="cmp-note">%s</p>
  </div>
</section>""" % (n, tally, n, "\n\n".join(cards), word, n, head, "\n".join(rows), note)


def _index_row(name, builder, href, cells, chips, go):
    chip_html = "".join(
        ('<a href="%s">%s <b>%d</b></a>' % (h, label, n)) if h else ('<span>%s <b>%d</b></span>' % (label, n))
        for label, n, h in chips)
    return """    <div class="fpi-row">
      <a class="fpi-name" href="%s">%s<small>%s</small></a>
      <div class="fpi-cells">%s</div>
      <a class="fpi-go" href="%s">%s &rarr;</a>
      %s
    </div>""" % (href, name, builder,
                 "".join('<div class="fpi-cell"><b>%s</b><small>%s</small></div>' % c for c in cells),
                 href, go, '<div class="fpi-beds">%s</div>' % chip_html if chip_html else "")


def town_plan_stats():
    """Per community: priced plans, bedroom range, size range, lowest price, count per bedroom."""
    out = []
    for slug in ORDER:
        p = PROJECTS[slug]
        if not p.get("plans"):
            continue
        plans, _ = load_plans(p)
        prices = price_index(p["tables"], plans)
        if p.get("plans_only_priced"):
            plans = [pl for pl in plans if pl["slug"] in prices]
        beds = [int(str(pl["beds"]).split()[0]) for pl in plans]
        per_bed = {}
        for b in beds:
            per_bed[b] = per_bed.get(b, 0) + 1
        per_type = []
        if p.get("plans_group_by") == "type":
            order = p.get("plans_type_order", PLAN_TYPE_ORDER)
            for t in sorted(set(pl["type"] for pl in plans), key=lambda t: order.index(t) if t in order else 99):
                per_type.append((p.get("plans_type_chips", {}).get(t, p.get("plans_type_labels", {}).get(t, t + "s")),
                                 sum(1 for pl in plans if pl["type"] == t), t.lower().replace(" ", "-")))
        out.append({"slug": slug, "p": p, "n": len(plans), "beds": (min(beds), max(beds)),
                    "sqft": (min(pl["sqft"] for pl in plans), max(pl["sqft"] for pl in plans)),
                    "from": min(prices[pl["slug"]]["min"] for pl in plans if pl["slug"] in prices),
                    "per_bed": per_bed, "per_type": per_type})
    return out


def plans_index_section():
    """Townhome floor plans, by project: counts and links only -- the plans live on the project pages."""
    stats = town_plan_stats()
    rows = []
    for st in stats:
        href = "../buildings/%s.html" % st["slug"]
        lo, hi = st["beds"]
        rows.append(_index_row(
            st["p"]["name"], st["p"]["builder"], href + "#floor-plans",
            [(st["n"], "plans"), ("%d" % lo if lo == hi else "%d &ndash; %d" % (lo, hi), "bedrooms"),
             ("%s &ndash; %s" % ("{:,}".format(st["sqft"][0]), "{:,}".format(st["sqft"][1])), "sq ft"),
             (_money(st["from"]), "from")],
            ([(lbl, n, "%s?type=%s" % (href, t)) for lbl, n, t in st["per_type"]] if st["per_type"]
             else [("%d bed" % b, n, "%s?beds=%d" % (href, b)) for b, n in sorted(st["per_bed"].items())]),
            "View plans"))
    with_plans = set(st["slug"] for st in stats)
    for slug in ORDER:
        p = PROJECTS[slug]
        if slug in with_plans or p.get("status") == "Sold out":
            continue
        rows.append(_index_row(
            p["name"], p["builder"], "../buildings/%s.html" % slug,
            [("&mdash;", "plans"), (dict(p["facts"]).get("Bedrooms", "&mdash;"), "bedrooms"),
             ("&mdash;", "sq ft"), (dict(p["facts"])["From"].rstrip("*"), "from")],
            [], "Floor plans coming"))
    total = sum(st["n"] for st in stats)
    return total, """<section class="cat-band fpi-band" id="floor-plans">
  <div class="cat-head">
    <div>
      <div class="cat-eyebrow">Floor plans</div>
      <h2 class="cat-title">Floor plans <em>by project</em></h2>
      <p class="cat-sub">Every plan lives on its community&rsquo;s page, grouped by bedrooms and priced from the current list. Pick a community, or jump straight to a bedroom count.</p>
    </div>
    <div class="cat-count"><b>%d</b>Townhome plans &middot; %d communities</div>
  </div>
  <div class="fpi">
%s
  </div>
</section>""" % (total, len(stats), "\n".join(rows))


def condos_section():
    cards, rows = [], []
    for c in CONDOS:
        flag_text, flag_kind = c["flag"]
        specs = "\n".join(
            '          <div><div class="proj-spec-lbl">%s</div><div class="proj-spec-val">%s</div></div>' % kv
            for kv in c["specs"])
        cards.append("""    <a class="proj-card" href="%s">
      <div class="proj-img">
        %s
        <span class="proj-flag%s">%s</span>
      </div>
      <div class="proj-body">
        <div class="proj-builder">%s</div>
        <div class="proj-name">%s</div>
        <div class="proj-loc">%s</div>
        <div class="proj-specs">
%s
        </div>
        <div class="proj-foot">
          <div><div class="proj-price-lbl">Starting from</div><div class="proj-price">%s</div></div>
          <span class="proj-go">View &rarr;</span>
        </div>
      </div>
    </a>""" % (c["href"], picture(c["image"], c["image_alt"], NB_CARD_SIZES_3, CARD_W, prefix=NB_PREFIX).replace("\n      ", ""),
               " " + flag_kind if flag_kind else "", flag_text, c["builder"], c["name"], c["location"], specs, c["price"]))
        ix = c["index"]
        rows.append(_index_row(c["name"], c["builder"], c["href"],
                               [(ix["plans"], "plans"), (ix["beds"], "bedrooms"), (ix["size"], "sq ft"), (ix["from"], "from")],
                               [(c[0], c[1], c[2] if len(c) > 2 else "") for c in ix["chips"]], "View plans"))
    total = sum(c["index"]["plans"] for c in CONDOS)
    return total, """<section class="cat-band" id="condos">
  <div class="cat-head">
    <div>
      <div class="cat-eyebrow">In this neighbourhood</div>
      <h2 class="cat-title">Condo <em>apartments</em></h2>
      <p class="cat-sub">Tower living at Lakeshore &amp; Dixie, across from the park and a short walk from the water.</p>
    </div>
    <div class="cat-count"><b>%d</b>Communit%s &middot; %d floor plans</div>
  </div>
  <div class="proj-grid">

%s

  </div>
  <div class="fpi" style="margin-top:2.5rem">
%s
  </div>
</section>""" % (len(CONDOS), "y" if len(CONDOS) == 1 else "ies", total, "\n\n".join(cards), "\n".join(rows))


def _fill(src, name, block):
    start, end = "<!-- nb:%s:start -->" % name, "<!-- nb:%s:end -->" % name
    a, b = src.find(start), src.find(end)
    if a == -1 or b == -1:
        raise SystemExit("dixie-lakeshore.html: marker %s not found" % name)
    return src[:a + len(start)] + "\n" + block + "\n" + src[b:]


def update_neighbourhood():
    """Regenerate the townhome section of the Dixie & Lakeshore page in place."""
    import re
    src = open(NB_PAGE, encoding="utf-8").read()
    start = src.find('<section class="cat-band" id="townhomes">')
    end = src.find("</section>", start)
    if start == -1 or end == -1:
        raise SystemExit("dixie-lakeshore.html: townhomes section not found "
                         "(run scripts/build_dixie_lakeshore.py first)")
    src = src[:start] + townhomes_section() + src[end + len("</section>"):]

    # generated CSS block: replace if present, otherwise append to the page <style>
    if NB_CSS_START in src:
        a = src.find(NB_CSS_START)
        b = src.find(NB_CSS_END, a) + len(NB_CSS_END)
        src = src[:a] + NB_CSS + src[b:]
    else:
        src = src.replace("</style>", NB_CSS + "\n</style>", 1)

    # The page hero is static markup: drop any srcset candidate whose file is gone
    # (e.g. the 2560px hero variants, removed because a full-bleed hero under a dark
    # overlay never needs them and retina screens would always pick the biggest).
    def _prune(match):
        kept = [c for c in match.group(2).split(", ")
                if os.path.exists(os.path.normpath(os.path.join(
                    os.path.dirname(NB_PAGE), c.strip().split(" ")[0])))]
        return match.group(1) + ", ".join(kept) + match.group(3)
    src = re.sub(r'((?:imagesrcset|srcset)=")((?:\.\./buildings/images/towns/[^"]+))(")', _prune, src)

    # floor plans: an index per project here, the plans themselves on the project pages
    town_total, index_html = plans_index_section()
    condo_total, condos_html = condos_section()
    src = _fill(src, "plans-index", index_html)
    src = _fill(src, "condos", condos_html)

    n = len(ORDER)
    word = NUMBER_WORDS.get(n, str(n)).capitalize()
    src = re.sub(r'<div class="sec-nav" id="sec-nav" role="tablist">.*?</div>',
                 lambda m: """<div class="sec-nav" id="sec-nav" role="tablist">
  <a href="#townhomes" class="on" data-panel="panel-townhomes" data-target="townhomes" role="tab" aria-selected="true">Townhomes<span class="sec-nav-count">%d</span></a>
  <a href="#compare" data-panel="panel-townhomes" data-target="compare" role="tab" aria-selected="false">Compare</a>
  <a href="#floor-plans" data-panel="panel-townhomes" data-target="floor-plans" role="tab" aria-selected="false">Floor Plans<span class="sec-nav-count">%d</span></a>
  <a href="#condos" data-panel="panel-condos" data-target="condos" role="tab" aria-selected="false">Condo Apartments<span class="sec-nav-count">%d</span></a>
</div>""" % (n, town_total, len(CONDOS)), src, count=1, flags=re.S)
    src = re.sub(r'(<div class="hero-nb-stat-val">)\d+(</div><div class="hero-nb-stat-lbl">Floor plans)',
                 r"\g<1>%d\2" % (town_total + condo_total), src)
    src = re.sub(r'(<div class="hero-nb-stat-val">)\d+(</div><div class="hero-nb-stat-lbl">Communities)',
                 r"\g<1>%d\2" % (n + len(CONDOS)), src)
    src = re.sub(r'(<div class="hero-nb-stat-val">)\d+(</div><div class="hero-nb-stat-lbl">Townhome projects)',
                 r"\g<1>%d\2" % n, src)
    src = re.sub(r'(Townhomes<span class="sec-nav-count">)\d+(</span>)', r"\g<1>%d\2" % n, src)
    src = re.sub(r"\b(Two|Three|Four|Five|Six|Seven|Eight) new townhome communities",
                 "%s new townhome communities" % word, src)
    open(NB_PAGE, "w", encoding="utf-8").write(src)
    print("  updated neighbourhoods/dixie-lakeshore.html  (%d townhome communities)" % n)

    # homepage card
    index = os.path.join(ROOT, "index.html")
    html_src = open(index, encoding="utf-8").read()
    new_src = re.sub(r"\d+ town communities", "%d town communities" % n, html_src)
    if new_src != html_src:
        open(index, "w", encoding="utf-8").write(new_src)
        print("  updated index.html")


def main():
    for slug in ORDER + EXTRA_PAGES:
        path = os.path.join(OUT_DIR, slug + ".html")
        page = build(slug, PROJECTS[slug])
        if slug in HIDDEN:
            # hidden for now: the page still opens from an old link, but search engines skip it
            page = page.replace("<head>", '<head>\n  <meta name="robots" content="noindex, nofollow" />', 1)
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(page)
        print("  wrote buildings/%s.html  (%.1f KB)" % (slug, os.path.getsize(path) / 1024))
    update_neighbourhood()
    # neighbourhood and collection pages carry copies of the plan cards: refresh them too
    import sync_listings
    sync_listings.main()


if __name__ == "__main__":
    main()
