# Content for FindSGProperties.com. Edit this file, then run build.py to regenerate the site.

URA_FEED = "https://findsgproperties.replit.app/api/ura/transactions"  # your Replit app
HDB_RESOURCE = "d_8b84c4ee58e3cfc0ece0d773c8ca6abc"  # data.gov.sg HDB resale prices, Jan 2017 onwards

SITE = {
    "name": "FindSGProperties.com",
    "url": "https://findsgproperties.com",
    "ga_id": "G-E757ES5RF8",        # Google Analytics measurement ID (G-...); empty = no tracking
    "ga_property": "570932851",  # Google Analytics property ID (numbers), read by scripts/fetch_stats.py
    "agent": "Daniel Ho",
    "agent_reg": "R058874E",
    "agency": "ERA Realty Network Pte Ltd",
    "agency_licence": "L3002382K",
    "phone": "+65 9666 6653",
    "wa": "6596666653",
    "email": "admin@findsgproperties.com",
    "office": "60 Paya Lebar Road, #06-28, Paya Lebar Square, Singapore 409051",
    "facebook": "https://www.facebook.com/danhoProperties",
    "instagram": "https://www.instagram.com/find_sg_properties/",
    "tiktok": "https://www.tiktok.com/@findsgproperty",
    "youtube_channel": None,
}

ECOM = "https://cdn.zyrosite.com/cdn-cgi/image/format=auto,w={w}/cdn-ecommerce/store_01J6GXYCS8ARC3AHWWG0GW87JZ%2Fassets%2F"
ASSET = "https://assets.zyrosite.com/cdn-cgi/image/format=auto,w={w}/AGB4W899NVTZpZX7/"

def ecom(f, w=1000):
    return ECOM.format(w=w) + f

def asset(f, w=900):
    return ASSET.format(w=w) + f

KUULA = "https://kuula.co/share/collection/{}?logo=0&info=0&fs=1&vr=1&zoom=1&initload=0&thumbs=1"

LISTINGS = [
    {
        "id": "d12-whampoa-drive-walk-up",
        "title": "Whampoa Drive walk-up apartment",
        "district": "D12",
        "area": "Balestier / Whampoa",
        "type": "condo",
        "type_label": "Walk-up apartment, 9999-year lease",
        "beds": 2,
        "baths": 1,
        "sqft": 1001,
        "price": 1400000,
        "tenure": "9999-year lease",
        "summary": "2-bedroom walk-up on a 9999-year lease, 1,001 sqft on Whampoa Drive, fully furnished, with a balcony and modern kitchen. A short walk to Whampoa market.",
        "body": [
            "A roomy 2-bedroom walk-up apartment of 1,001 sqft on Whampoa Drive, recently renovated and fully furnished. The living and dining areas have large marble-look floor tiles, and the bedrooms have dark wood-look flooring, ceiling fans and air-conditioning.",
            "The master bedroom opens through full-height glass sliding doors onto a leafy balcony facing the street. The second bedroom has a full wall of built-in wardrobes. The kitchen has been redone with wood-finish cabinets and a separate laundry area, with a back door to a sheltered rear yard.",
            "As a walk-up, it has no lift or condo facilities, so the maintenance costs stay low, and you get a larger space for the price than a comparable new condo. The price is negotiable.",
            "Everyday needs are close by. Whampoa market and food centre are within walking distance, FairPrice at Shaw Plaza is about 400 m away, and Zhongshan Mall and Novena Square are a short trip for shopping.",
        ],
        "nearby": {
            "MRT": ["NE9 Boon Keng", "NE8 Farrer Park", "NS19 Toa Payoh"],
            "Shopping and food": ["Whampoa market and food centre", "FairPrice, Shaw Plaza (0.4 km)", "Zhongshan Mall (0.7 km)", "Novena Square"],
        },
        "images": ["whampoa-drive-01.jpg", "whampoa-drive-02.jpg", "whampoa-drive-03.jpg", "whampoa-drive-04.jpg", "whampoa-drive-05.jpg", "whampoa-drive-06.jpg", "whampoa-drive-07.jpg", "whampoa-drive-08.jpg", "whampoa-drive-09.jpg", "whampoa-drive-10.jpg", "whampoa-drive-11.jpg", "whampoa-drive-12.jpg", "whampoa-drive-13.jpg"],
        "tour": None,
        "video": None,
    },
    {
        "id": "d23-289g-bukit-batok-st-25",
        "sales": {"kind": "hdb", "town": "BUKIT BATOK", "street": "BT BATOK ST 25", "block": "289G", "flat_type": "4 ROOM"},
        "title": "289G Bukit Batok Street 25",
        "district": "D23", "area": "Bukit Batok",
        "type": "hdb", "type_label": "HDB 4-room (Model A)",
        "beds": 3, "baths": 2, "sqft": 1087, "price": 538888,
        "floor": "Ground floor",
        "tenure": "99-year HDB lease from 1997",
        "summary": "Spacious ground-floor 4A flat in Bukit Batok, 1,087 sqft with 3 bedrooms and 2 bathrooms. No ethnic quota restrictions and ready to move in.",
        "body": [
            "A generous 1,087 sqft 4A flat on the ground floor at 289G Bukit Batok Street 25. Three bedrooms and two bathrooms, with a bright living and dining area that opens straight out to greenery. Step-free entry makes it a good fit for elderly parents or anyone who prefers not to rely on the lift.",
            "Partially furnished, with air-conditioning and water heaters included. There are no ethnic quota restrictions, so the flat is open to a wide range of buyers, and it's available for immediate move-in. The price has room for negotiation.",
            "Bukit Batok is a mature estate with MRT stations, schools, markets and shops close by.",
        ],
        "nearby": {
            "MRT": ["NS2 Bukit Batok", "DT4 Hume", "NS3 Bukit Gombak"],
            "Primary schools": ["Keming Primary", "Bukit View Primary"],
        },
        "images": ["bukit-batok-289g-01-living.jpg", "bukit-batok-289g-02-dining.jpg", "bukit-batok-289g-03-living-2.jpg",
                   "bukit-batok-289g-04-kitchen.jpg", "bukit-batok-289g-05-kitchen-2.jpg", "bukit-batok-289g-06-master-bedroom.jpg",
                   "bukit-batok-289g-07-bedroom-2.jpg", "bukit-batok-289g-08-bedroom-3.jpg", "bukit-batok-289g-09-master-bath.jpg",
                   "bukit-batok-289g-10-common-bath.jpg"],
        "tour": None, "video": None,
    },
    {
        "id": "d19-punggol",
        "sales": {"kind": "hdb", "town": "PUNGGOL", "street": "PUNGGOL FIELD", "block": "269B", "flat_type": "4 ROOM"},
        "title": "269B Punggol Field",
        "district": "D19", "area": "Punggol",
        "type": "hdb", "type_label": "HDB 4-room",
        "beds": 3, "baths": 2, "sqft": 1001, "price": None,
        "tenure": "99-year HDB lease",
        "summary": "Bright 4-room flat a short walk from Waterway Point and Punggol MRT. Selling only, so no extension of stay is needed.",
        "body": [
            "A spacious, bright 3-bedroom, 2-bathroom flat at 269B Punggol Field with 1,001 sqft of living space. Waterway Point and Punggol MRT are within walking distance, and there are schools close by, which makes this a comfortable home for a growing family.",
            "The seller is selling only, so no extension of stay is required.",
        ],
        "nearby": {
            "MRT": ["Punggol MRT (about 1 km)"],
            "Schools": ["Punggol Green Primary (about 0.6 km)", "Compassvale Secondary (about 1.2 km)"],
            "Shopping": ["Waterway Point (about 0.9 km)", "Sheng Siong supermarket (about 0.5 km)", "U Stars Supermarket @ 261 (about 0.7 km)"],
        },
        "images": ["1738587057485-Living1_cleanup.jpg", "1738587057485-Living_cleanup.jpg", "1738587057483-Kitchen_cleanup.jpg",
                   "1738587057484-Kitchen1_cleanup.jpg", "1738587057484-Corridor1_cleanup.jpg", "1738587057484-CommonToilet_cleanup.jpg",
                   "1738587057486-MasterBR1_cleanup.jpg", "1738587057486-CommonBR1_cleanup.jpg", "1738587057486-CommonBR2a_cleanup.jpg",
                   "1738587057485-MasterToilet_cleanup.jpg"],
        "tour": None, "video": None,
    },
    {
        "id": "d22-673c-jurong-west-st-65",
        "sales": {"kind": "hdb", "town": "JURONG WEST", "street": "JURONG WEST ST 65", "block": "673C", "flat_type": "5 ROOM"},
        "title": "673C Jurong West St 65",
        "district": "D22", "area": "Jurong West",
        "type": "hdb", "type_label": "HDB 5-room",
        "beds": 3, "baths": 2, "sqft": 1184, "price": 630000,
        "floor": "High floor",
        "tenure": "99-year HDB lease",
        "summary": "High-floor 5-room flat near Pioneer Mall and the upcoming Jurong Region Line stations.",
        "body": [
            "A high-floor 5-room flat with 1,184 sqft of space, close to Pioneer Mall and market, a long list of schools and several Jurong Region Line stations now under construction. A practical family home in an established estate.",
        ],
        "nearby": {
            "MRT / LRT": ["EW27 Boon Lay", "EW28 Pioneer", "JS6 Jurong West (under construction)", "JS7 Bahar Junction (under construction)", "JS8 Boon Lay (under construction)", "JW1 Gek Poh (under construction)"],
            "Primary schools": ["West Grove Primary", "Westwood Primary", "Jurong West Primary", "Pioneer Primary", "Frontier Primary", "Corporation Primary"],
            "Secondary and others": ["Boon Lay Secondary", "River Valley High (IP)", "One World International School"],
        },
        "images": ["1736576338720-Living.jpg", "1736576338720-Living2.jpg", "1736576338719-Study.jpg", "1736576338719-Balcony.jpg",
                   "1736576338719-Masterbedroom1.jpg", "1736576338720-MasterBedroom2.jpg", "1736576338720-Master.jpg",
                   "1736576338720-MasterToilet.jpg", "1736576338718-Common2.jpg", "1736576338720-Common1a.jpg",
                   "1736576338720-Common1.jpg", "1736576338720-Commontoilet.jpg", "1736576338721-Kitchen.jpg"],
        "tour": "7b4VQ", "video": None,
    },
    {
        "id": "d03-one-pearl-bank",
        "sales": {"kind": "ura", "project": "ONE PEARL BANK"},
        "title": "One Pearl Bank",
        "district": "D03", "area": "Outram",
        "type": "condo", "type_label": "Condo, 1-bedroom",
        "beds": 1, "baths": 1, "sqft": 570, "price": None,
        "tenure": None,
        "summary": "1-bedroom unit at CapitaLand's landmark on Pearl's Hill, right at Outram Park interchange.",
        "body": [
            "One Pearl Bank sits at the top of Pearl's Hill on the edge of the CBD, between Marina Bay and the Singapore River. Developed by CapitaLand, its design reimagines the former Pearl Bank Apartments, one of the city's best-known landmarks.",
            "This bright, breezy 1-bedroom unit has open skyline views and a north-facing balcony, and is ready to rent out from day one.",
            "The kitchenette is by Italian maker Ernestomeda, with Swiss V-Zug appliances: integrated fridge, oven, induction hob, glass hood and washer-dryer. The bathroom has a Hansgrohe Raindance rain shower and a Laufen wall-hung toilet.",
        ],
        "nearby": {
            "MRT": ["Outram Park interchange (EWL, NEL, TEL) at the doorstep", "1 stop to HarbourFront", "3 stops to Orchard area"],
            "Primary schools": ["Cantonment Primary (within 1 km)", "Zhangde Primary", "River Valley Primary", "CHIJ (Kellock)", "Alexandra Primary", "Radin Mas Primary"],
            "Secondary schools": ["Outram Secondary", "Gan Eng Seng School"],
            "Shopping": ["People's Park Complex", "Chinatown Point", "Tanjong Pagar Centre", "Clarke Quay Central"],
        },
        "images": ["1726152335826-Hero.jpeg", "1726152335827-Kitchen%20to%20Main.jpeg", "1726152335827-Kitchen%20to%20Room2.jpeg",
                   "1726152335827-Kitchen%20to%20Balcony1.jpeg", "1726152335828-Master%20Bedroom3.jpeg", "1726152335828-Master%20Bedroom5.jpeg",
                   "1726152335827-Master%20Bedroom1.jpeg", "1726152335826-Bathroom.jpeg", "1726152335825-Balcony.jpeg",
                   "1726152335826-Hero3.jpeg", "1726152335828-Pool%20View1.jpeg", "1726152335828-Pool%20View2.jpeg", "1726152335826-Gym.jpeg"],
        "tour": "7Z5nS", "video": None,
    },
    {
        "id": "d18-187-pasir-ris-st-11-hdb",
        "sales": {"kind": "hdb", "town": "PASIR RIS", "street": "PASIR RIS ST 11", "block": "187", "flat_type": ""},
        "title": "187 Pasir Ris St 11",
        "district": "D18", "area": "Pasir Ris",
        "type": "hdb", "type_label": "HDB, 4 bedrooms",
        "beds": 4, "baths": None, "sqft": 1345, "price": 725000,
        "floor": "High floor",
        "tenure": "99-year HDB lease",
        "summary": "High-floor 4-bedroom flat, breezy, near the upcoming Pasir Ris East MRT.",
        "body": [
            "A high-floor 4-bedroom flat of 125 sqm (1,345 sqft). The home is windy and bright, and the upcoming Pasir Ris East station on the Cross Island Line is about 300 m away.",
        ],
        "nearby": {
            "MRT": ["CR4 Pasir Ris East, under construction (about 0.3 km)"],
            "Primary schools": ["White Sands Primary (0.2 km)", "Loyang Primary (0.8 km)", "Casuarina Primary (0.9 km)", "Pasir Ris Primary (0.9 km)"],
            "Secondary schools": ["Loyang Secondary (0.3 km)", "Dunman Secondary (0.6 km)", "Greenview Secondary (0.6 km)", "Pasir Ris Crest Secondary (0.9 km)", "East Spring Secondary (1.0 km)"],
        },
        "images": ["1726060179058-WhatsApp%20Image%202024-09-11%20at%2012.50.17%20PM.jpeg",
                   "1726060179057-WhatsApp%20Image%202024-09-11%20at%2012.50.17%20PM%20(3).jpeg",
                   "1726060179057-WhatsApp%20Image%202024-09-11%20at%2012.50.17%20PM%20(1).jpeg",
                   "1726060179057-WhatsApp%20Image%202024-09-11%20at%2012.50.17%20PM%20(2).jpeg",
                   "1726060179057-WhatsApp%20Image%202024-09-11%20at%2012.50.17%20PM%20(8).jpeg",
                   "1726060179058-WhatsApp%20Image%202024-09-11%20at%2012.50.18%20PM.jpeg",
                   "1726060179058-WhatsApp%20Image%202024-09-11%20at%2012.50.18%20PM%20(1).jpeg",
                   "1726060179058-WhatsApp%20Image%202024-09-11%20at%2012.50.18%20PM%20(2).jpeg"],
        "tour": None, "video": None,
        # This listing is handled by another salesperson. Add his CEA number before going live.
        "contact": {"name": "Peter Ho", "phone": "+65 9742 2441", "wa": "6597422441", "reg": "R009169G"},
    },
    {
        "id": "d10-royalgreen-condominium",
        "sales": {"kind": "ura", "project": "ROYALGREEN"},
        "title": "RoyalGreen",
        "district": "D10", "area": "Bukit Timah",
        "type": "condo", "type_label": "Condo, 2-bedroom",
        "beds": 2, "baths": 2, "sqft": None, "price": None,
        "tenure": "Freehold",
        "summary": "2-bedroom, 2-bathroom unit in a freehold condo off Bukit Timah Road, near Tan Kah Kee and Sixth Avenue MRT.",
        "body": [
            "RoyalGreen is a freehold condominium of 285 units at 2 Anamalai Avenue, in the heart of Bukit Timah. It was developed by Allgreen Properties and completes the developer's Bukit Timah trilogy with Fourth Avenue Residences and Juniper Hill.",
            "Tan Kah Kee and Sixth Avenue MRT stations are nearby, and Marina Bay and Orchard Road are a few stops away. Buses run along Bukit Timah and Dunearn Roads, and drivers are minutes from the PIE.",
        ],
        "nearby": {
            "Food": ["Bukit Timah Market & Food Centre", "Adam Road Food Centre", "Holland Village"],
            "Schools": ["Hwa Chong Institution", "Nanyang Girls' High", "Nanyang Primary", "Raffles Girls' Primary", "Henry Park Primary", "Ngee Ann Polytechnic"],
            "Shopping": ["Bukit Timah Plaza", "Coronation Shopping Plaza", "Beauty World Centre"],
        },
        "images": ["1725809731752-20220309_162855.jpg", "1725809971968-20220328_155108.jpg", "1725809971969-20220407_161423.jpg",
                   "1725809971967-20220328_153020.jpg", "1725809971969-20220407_161234.jpg", "1725809971962-20220304_114517.jpg",
                   "1725809971960-20220304_114034.jpg", "1725809971961-20220304_114435.jpg", "1725809971963-20220304_115241.jpg",
                   "1725809971963-20220304_115325.jpg", "1725809971967-20220304_115918.jpg", "1725809971964-20220304_115451.jpg",
                   "1725809971965-20220304_115657.jpg"],
        "tour": None, "video": None,
    },
    {
        "id": "d10-freehold-detached-house",
        "old_slug": "latest-singapore-property-listings",
        "title": "Freehold detached house",
        "district": "D10", "area": "District 10",
        "type": "landed", "type_label": "Detached house",
        "beds": 6, "baths": None, "sqft": 5818, "land_sqft": 4358, "price": None,
        "tenure": "Freehold",
        "summary": "3-storey freehold detached house with pool, koi ponds and parking for 3 cars, on 4,358 sqft of land.",
        "body": [
            "A 3-storey freehold detached house in prime District 10, on 4,358 sqft (404 sqm) of land with about 5,818 sqft built up.",
            "The first level has a car porch for 3 cars, 2 koi ponds, a leisure pool, landscaped garden, a large living hall, dry and wet kitchens, 2 poolside terraces, a bedroom, a helper's room with its own bath, and a store room.",
            "The second level has a family area, a large master suite with a luxurious bathroom, and 2 more en-suite bedrooms. The third level has another family area, an open roof terrace with planters, and 2 bedrooms sharing a bathroom.",
        ],
        "nearby": {},
        "images": ["1725452214440-HERO%20SHOT%201.jpeg", "1725452246211-L1-%20Main%20door%20view.jpeg", "1725467556036-L1-%20STUDY%20ROOM.jpeg",
                   "1725467569657-L1-%20Pool%20view%202.jpeg", "1725467589175-L1-%20Dry%20kitchen.jpeg", "1725467619405-L1-%20Dining%20area.jpeg",
                   "1725467683967-L2-%20COMMON%20BR%202.jpg", "1725467683967-L2-%20COMMON%20BR%201.jpeg", "1725467683967-L2-%20Common%20bedroom%201.jpeg",
                   "1725467683968-L1-%20Maid%20Storage.jpeg", "1725467683968-L3-%20Attic%20view%202.jpeg",
                   "1725467683968-L3-%20Attic%20bedroom%202%20view%202.jpeg", "1725467683968-L3-%20Attic%20Bedroom%201%20view%201.jpeg"],
        "tour": "7KSSf", "video": "Wz2VvDkYdiE",
    },
    {
        "id": "d05-425-clementi-ave-1-hdb",
        "sales": {"kind": "hdb", "town": "CLEMENTI", "street": "CLEMENTI AVE 1", "block": "425", "flat_type": "5 ROOM"},
        "old_slug": "latest-singapore-property-listings-2",
        "title": "425 Clementi Ave 1",
        "district": "D05", "area": "Clementi",
        "type": "hdb", "type_label": "HDB 5-room",
        "beds": 3, "baths": 2, "sqft": 1270, "price": None,
        "tenure": "99-year HDB lease",
        "summary": "Spacious 5-room flat by NUS High and Nan Hua, walking distance to Clementi Mall and MRT.",
        "body": [
            "A spacious 5-room flat of 1,270 sqft with 3 bedrooms (all with air-conditioning) and 2 bathrooms. The master bedroom is well laid out and generously sized.",
            "425 Clementi Avenue 1 sits in Clementi's education belt, with Clementi Mall, supermarkets and two MRT stations close by.",
        ],
        "nearby": {
            "MRT": ["Clementi MRT (1.2 km)", "Dover MRT (1.3 km)"],
            "Schools": ["NUS High School of Math and Science (0.4 km)", "Nan Hua High (0.6 km)"],
            "Shopping": ["Sheng Siong (0.2 km)", "FairPrice Clementi Ave (0.3 km)", "321 Clementi (0.9 km)", "West Coast Plaza (1.2 km)"],
        },
        "images": ["1725467081035-Living%20and%20Dining%204.jpeg", "1725467102180-Living%20and%20Dining%202.jpeg",
                   "1725467115695-Master%20Bedroom%202.jpeg", "1725467153751-Common%20Bedroom.jpeg", "1725467172520-Common%20Bedroom%201.jpeg"],
        "tour": "7KBh3", "video": "UcwgCfTTetw",
    },
    {
        "id": "d05-clavon-2-bedroom",
        "sales": {"kind": "ura", "project": "CLAVON"},
        "old_slug": "latest-property-listings-singapore",
        "title": "Clavon",
        "district": "D05", "area": "Clementi",
        "type": "condo", "type_label": "Condo, 2-bedroom (sub-sale)",
        "beds": 2, "baths": 1, "sqft": 678, "price": None,
        "tenure": None,
        "summary": "2-bedroom sub-sale unit in Clementi with infinity pool, sky lounge and childcare on site.",
        "body": [
            "A 2-bedroom, 1-bathroom sub-sale unit of 678 sqft in Clavon, in sought-after Clementi. It suits own stay or investment.",
            "The estate has a childcare centre at the arrival courtyard, an infinity pool framed by greenery, a kids' pool and playground on the lower deck, function rooms, music, games and karaoke rooms, and a sky lounge with BBQ pits on top of both towers.",
            "Demand from students, professionals and families in the area supports steady rental interest.",
        ],
        "nearby": {
            "Schools": ["Nan Hua High (0.2 km)", "New Town Secondary (0.7 km)", "Clementi Primary (0.9 km)", "Pei Tong Primary (0.9 km)"],
        },
        "images": ["1725467798961-001-%20Main%20Door_2024-08-22_13-05-52_screenshot.jpg", "1725467798962-002-%20Walkway_2024-08-22_13-06-13_screenshot.jpg",
                   "1725467798962-002-%20Walkway_2024-08-22_13-06-19_screenshot1.jpg", "1725467798972-007-%20Balcony_2024-08-22_13-06-46_screenshot.jpg",
                   "1725467798972-007-%20Balcony_2024-08-22_13-06-54_screenshot1.jpg", "1725467798972-012-%20Common%20Bedroom_2024-08-22_13-07-45_screenshot.jpg",
                   "1725467798973-012-%20Common%20Bedroom_2024-08-22_13-07-51_screenshot.jpg", "1725467798973-013-%20Kitchen_2024-08-22_13-08-03_screenshot.jpg",
                   "1725467798973-016-%20Master%20Bath_2024-08-22_13-08-24_screenshot.jpg"],
        "tour": "7KnTc", "video": "i-o2mfanw8M",
    },
]

ERA = "https://96666653-{}.eraprojects.sg/"

PROJECTS = [
    {"name": "The Orie", "dev": "Transcend Residential (Toa Payoh)", "units": 777, "district": "D12", "tenure": "99-year", "img": "the-orie--hero-Y4Lx8bMEbgS9LN2K.jpg", "slug": "the-orie", "note": "Expected completion 2030"},
    {"name": "The Collective at One Sophia", "dev": "Sophia Residential", "units": 367, "district": "D09", "tenure": "99-year", "img": None, "slug": "the-collective-at-one-sophia"},
    {"name": "Aurea", "dev": "Far East Organization & Perennial", "units": 188, "district": "D07", "tenure": "99-year", "img": "aurea-d95gb88bXWc6RMRw.png", "slug": "aurea-former-golden-mile-complex", "note": "Former Golden Mile Complex"},
    {"name": "The Lakegarden Residences", "dev": "Winville Investment", "units": 306, "district": "D22", "tenure": "99-year", "img": "the-lakegarden-residences-mePn8lWq7XTE1JgO.jpg", "slug": "the-lakegarden-residences"},
    {"name": "8@BT", "dev": "Bukit Sembawang (Bukit One)", "units": 158, "district": "D21", "tenure": "99-year", "img": "8-bt---hero-shot-YKbrBzeg1Vs99o4O.jpg", "slug": "8-at-bt"},
    {"name": "One Bernam", "dev": "MCC Land & HaoYuan Realty", "units": 351, "district": "D02", "tenure": "99-year", "img": "one-bernam-YNqrx6zzJqs69ppg.png", "slug": "one-bernam"},
    {"name": "SORA", "dev": "Lakeside Residential", "units": 440, "district": "D22", "tenure": "99-year", "img": "sora-A3QJzgL1Q9uDDkDL.jpg", "slug": "sora"},
    {"name": "Norwood Grand", "dev": "CDL", "units": 348, "district": "D25", "tenure": "99-year", "img": "norwood-grand-AE04DL8QzPi9gr17.png", "slug": "norwood-grand"},
    {"name": "Meyer Blue", "dev": "UOL & Singapore Land", "units": 226, "district": "D15", "tenure": "Freehold", "img": "meyer-blue-YZ9bJG6vXntqkPME.png", "slug": "meyer-blue"},
    {"name": "ELTA", "dev": "MCL Land & CSC Land", "units": 501, "district": "D05", "tenure": "99-year", "img": "elta1-YBge8Jn702uy0OD9.png", "slug": "elta"},
    {"name": "Chuan Park", "dev": "Kingsford Property Development", "units": None, "district": "D19", "tenure": "99-year", "img": "chuan-park-AQEp5bLBeWtZ6LKw.png", "slug": "chuan-park"},
    {"name": "Lentor Mansion", "dev": "GuocoLand", "units": 533, "district": "D26", "tenure": "99-year", "img": "lentor-mansion-hero-view-YbN9K8PlencW5MP6.jpg", "slug": "lentor-mansion"},
    {"name": "Kassia", "dev": "Tripartite Developers", "units": 276, "district": "D17", "tenure": "Freehold", "img": "kassia-A1aJ7GnqBauRWVw0.png", "slug": "kassia"},
    {"name": "Emerald of Katong", "dev": "Sim Lian (Katong)", "units": 846, "district": "D15", "tenure": "99-year", "img": "emerald-katong-A854JPvGVOsry4P6.png", "slug": "emerald-of-katong"},
]

SPOTLIGHT = [
    ("apr-may-2025-YZ982OWj56u6xJ8z.png", "New launch price guide, April to May 2025"),
    ("lake-garden-residences-YrDWaMaDeJcjv9PW.png", "Lakegarden Residences price guide"),
    ("pine-grove-A0xlNPNx8OIlbBM8.png", "Pine Grove price guide"),
    ("the-continuum-m2W8424WwQt1kxMp.png", "The Continuum price guide"),
    ("meyer-blue-YKb3JXJbBqTp1O97.png", "Meyer Blue price guide"),
    ("sora-dJoZJwJoROT0vjpn.png", "SORA price guide"),
]

# Projects to treat as executive condominiums on the New launches and EC pages, on top of
# the ones URA's records already mark as ECs. Add a name here if a new EC isn't picked up.
EC_NAMES = ["Coastal Cabana", "North Gaia", "Provence Residence", "Otto Place", "Novo Place", "Lumina Grand", "Altura",
            "Tenet", "Copen Grand", "Aurelle of Tampines", "Rivelle Tampines"]

ECS = [
    {"name": "Otto Place", "img": "otto-place-mnlW9GQZ4RuxoQBw.png", "link": "https://96666653.eraagent.sg/projects"},
    {"name": "Novo Place", "img": "novo-place-A3Q2JGRojDSGr5w4.png", "link": ERA.format("novo-place")},
    {"name": "Lumina Grand", "img": "lumina-grand-Yyv97l8EgRuaarky.png", "link": ERA.format("lumina-grand")},
    {"name": "Altura", "img": "altura-YrDWNwK9pbuZZNqa.png", "link": ERA.format("altura")},
    {"name": "Tenet", "img": "tenet-Aq2Wow41bLipvJJQ.png", "link": ERA.format("tenet")},
    {"name": "Copen Grand", "img": "copen-grand-YD0l4GRyW6UrpNeV.png", "link": ERA.format("copen-grand")},
]

FEO_PROMOS = [
    "whatsapp-image-2025-03-28-at-11.04.28-am-YleWyk1VBpse4rVB.jpeg",
    "whatsapp-image-2025-04-09-at-3.33.33-pm-A3Q2JKXVDqhzKp2Y.jpeg",
    "whatsapp-image-2025-03-15-at-4.18.33-pm-mP4OQvkrv1hKjek3.jpeg",
    "whatsapp-image-2024-12-22-at-5.23.27-pm-Aq2Woy7KZWSD1MaV.jpeg",
]

VIDEOS = {
    "home": [("BAUKxbzzpkU", "Find SG Properties introduction"), ("PY3r9SIeUxI", "Latest property updates from findsgproperties.com")],
    "tours": [("zFzoCBgtqcE", "Property video tour"), ("gARX4BqOIcs", "Property video tour"), ("qR_Xn1kpgHU", "Property video tour")],
    "ec": [("snG1yQ9Knl8", "Executive condominium video"), ("DFJPODCj5NY", "Executive condominium video"), ("J23Jq7oroUg", "Executive condominium video"), ("0k8kv5azknc", "Executive condominium video")],
    "sell": [("uu-rkZqNb5A", "Selling your HDB flat"), ("IkWFLWotL0Q", "Selling your HDB flat"), ("zn60x7VSusU", "Selling your HDB flat"), ("diu3yJf4C-w", "Selling your HDB flat")],
    "finance": [("JDbJqNsICXY", "Property financing explained")],
}

NEWS = [
    {
        "date": "2025-01-10", "source": "The Business Times",
        "title": "What the property industry wants from Budget 2025",
        "url": "https://www.businesstimes.com.sg/property/absd-tweak-housing-affordability-urban-rejuvenation-lead-property-players-budget-wish-list",
        "summary": [
            "Before Budget 2025, property players asked for three main things: ABSD changes for families who buy their next home before selling the current one, a review of the EC scheme because prices are rising faster than the income ceiling allows, and more help with renewing older estates, such as lowering the owner vote needed for en bloc sales of older leasehold condos.",
        ],
        "take": "If you're upgrading from HDB to private, the order in which you buy and sell still decides whether you pay ABSD upfront. Talk it through before you commit to an OTP.",
    },
    {
        "date": "2024-09-14", "source": "The Straits Times",
        "title": "Foreign buying of private homes keeps falling despite wealth inflows",
        "url": "https://www.straitstimes.com/singapore/housing/even-as-wealth-flows-into-s-pore-the-number-of-private-homes-bought-by-foreigners-continues-to-shrink",
        "summary": [
            "Foreigners bought 321 condo units between May 2023 and April 2024, down from 1,054 in the previous 12 months. Analysts say this is mainly because of the 60% ABSD for non-residents.",
            "Wealthy families and family offices are still moving to Singapore, but many put their money into commercial property, which has no ABSD. Others wait until they become PRs or citizens before buying a home.",
        ],
    },
    {
        "date": "2024-09-07", "source": "The Business Times",
        "title": "8@BT opens for preview from $2,530 psf",
        "url": "https://www.businesstimes.com.sg/property/bukit-sembawang-prices-8bt-s2530-psf",
        "summary": [
            "Bukit Sembawang's 158-unit, 99-year leasehold condo in Upper Bukit Timah (District 21) opened for preview with prices from $2,530 psf. About half the units are one- and two-bedroom. Bookings opened on 21 September 2024, and TOP is expected in Q4 2027.",
        ],
    },
    {
        "date": "2024-09-05", "source": "The Straits Times",
        "title": "HDB resale prices in mature estates dip in August 2024",
        "url": "https://www.straitstimes.com/singapore/housing/hdb-mature-estate-prices-dip-in-august-million-dollar-deals-slide-amid-ghost-month-lull-srx-99co",
        "summary": [
            "Early figures from SRX and 99.co show overall HDB resale prices rose 0.5% from July (7.5% from a year earlier), but mature estates fell 0.2%. Fewer flats changed hands during the Hungry Ghost Month: 2,605, about 15% fewer than in July. 104 of them sold for $1 million or more.",
            "HDB also lowered its loan limit from 80% to 75% from 20 August, which may slow buyers who depend on HDB loans.",
        ],
    },
    {
        "date": "2024-09-04", "source": "The Business Times",
        "title": "Foreign buying of luxury homes picks up slightly in Q2 2024",
        "url": "https://www.businesstimes.com.sg/property/rise-foreign-buying-luxury-homes-singapore-q2-sign-market-thawing-after-cooling",
        "summary": [
            "According to Savills, foreigners bought 47 non-landed homes in the Core Central Region in Q2 2024, up from 21 in Q1. Their share of buyers rose from 3.4% to 6.7%, the first quarterly increase after a year of decline.",
            "Analysts say it is too early to call this a recovery, because most demand for prime homes still comes from Singaporeans and PRs.",
        ],
    },
]

TESTIMONIALS = [
    ("Findsgproperties.com made my property search easy and efficient. Highly recommend their services for real estate needs!", "Ivan Yeo"),
    ("The timeline page was incredibly helpful! It clearly outlined each step of the property buying process, making everything easy to understand and follow.", "Jimmy Dou"),
]

# Far East Organization homes for sale (residential only), from the FEO sales portal, December 2026.
# Prices are guide prices; no unit numbers or tenancy details are shown, as the developer asks.
FEO_UPDATED = "8 Dec 2026"
FEO = [
    {"group": "launch", "name": "Amber House", "district": "D15", "area": "Amber Gardens, Katong", "tenure": "Freehold",
     "type": "Condo", "beds": "2, 3 and 4 bedrooms", "size": "635 to 1,744 sqft", "from": 2100280,
     "points": ["105 units in one 16-storey block", "About 4 minutes' walk to Tanjong Katong MRT", "Showflat at Marine Parade Road"]},
    {"group": "launch", "name": "The Serra Residences", "district": "D11", "area": "Bassein Road, Newton", "tenure": "Freehold",
     "type": "Condo", "beds": "2+Study to 5 bedrooms and penthouses", "size": "710 to 2,669 sqft", "from": None,
     "points": ["133 units, 28 storeys", "Private lift for the larger upper-floor homes", "Upper-floor 4-bedroom homes from about S$4.37 million"]},
    {"group": "launch", "name": "Aurea", "district": "D07", "area": "Golden Mile, Beach Road", "tenure": None,
     "type": "Condo", "beds": "2 to 5 bedrooms and penthouses", "size": "635 to 3,251 sqft", "from": None,
     "points": ["Homes above the conserved Golden Mile Complex", "Showflat at Central Lane"]},
    {"group": "launch", "name": "One Leonie Residences", "district": "D09", "area": "Leonie Hill", "tenure": "Freehold",
     "type": "Condo", "beds": "4, 5 and 6 bedrooms and a penthouse", "size": "2,578 to 7,717 sqft", "from": None, "soon": "Target launch 1Q 2027",
     "points": ["Only 25 homes, each with a private lift", "3.2m ceilings, 4.3m in the penthouse", "Register your interest now"]},

    {"group": "ready", "name": "Parksuites", "district": "D10", "area": "Holland Grove", "tenure": None,
     "type": "Condo", "beds": "1 to 3 bedrooms, plus a 4-bedroom triplex with lift", "size": "592 to 3,068 sqft", "from": 1574080,
     "points": ["Ready homes, some vacant", "Near Henry Park Primary School", "Triplex open to PRs and foreigners"]},
    {"group": "ready", "name": "Bijou", "district": "D05", "area": "Pasir Panjang", "tenure": None,
     "type": "Condo", "beds": "1 bedroom + study", "size": "603 sqft", "from": 1317960,
     "points": ["Immediate occupancy"]},
    {"group": "ready", "name": "Woodhaven", "district": "D25", "area": "Woodlands", "tenure": "99-year leasehold from 2011",
     "type": "Condo", "beds": "3 bedrooms", "size": "1,173 to 1,346 sqft", "from": 1966600,
     "points": ["Completed 2015", "Sold with existing tenancy, suited to investors", "5 minutes' walk to Woodgrove amenities"]},
    {"group": "ready", "name": "Centro Residences", "district": "D20", "area": "Ang Mo Kio Avenue 8", "tenure": "99-year leasehold from 2007",
     "type": "Condo", "beds": "2 to 4 bedrooms and penthouses", "size": "1,356 to 2,400 sqft", "from": 2240000,
     "points": ["Completed 2014, 329 units", "Mostly sold with existing tenancy", "Next to Ang Mo Kio town centre"]},
    {"group": "ready", "name": "Altez", "district": "D02", "area": "Enggor Street, Tanjong Pagar", "tenure": "99-year leasehold from 2008",
     "type": "Condo", "beds": "2 and 3 bedroom lofts, penthouses", "size": "From 1,109 sqft", "from": 2541825,
     "points": ["62-storey tower in the CBD", "Sea and city views from the upper floors", "Some homes with vacant possession"]},
    {"group": "ready", "name": "Alba", "district": "D09", "area": "Cairnhill", "tenure": None,
     "type": "Condo", "beds": "4 bedrooms and a 5-bedroom penthouse", "size": "2,303 to 6,437 sqft", "from": 8671000,
     "points": ["4-bedroom ready for immediate occupancy", "Penthouse with pool and terrace"]},
    {"group": "ready", "name": "Skyline @ Orchard Boulevard", "district": "D09", "area": "Orchard Boulevard", "tenure": None,
     "type": "Condo", "beds": "3 and 4 bedrooms, lofts and a penthouse", "size": "2,067 to 9,494 sqft", "from": 9906700,
     "points": ["2 car park lots for most homes", "Some homes bare, for your own fit-out"]},
    {"group": "ready", "name": "Cyan", "district": "D10", "area": "Keng Chin Road", "tenure": None,
     "type": "Condo", "beds": "4-bedroom penthouses", "size": "2,949 to 3,961 sqft", "from": 10997088,
     "points": ["Penthouses with terrace", "Sold with existing tenancy"]},
    {"group": "ready", "name": "Silversea", "district": "D15", "area": "Marine Parade Road", "tenure": None,
     "type": "Condo", "beds": "4-bedroom penthouses", "size": "3,767 to 4,962 sqft", "from": 12901252,
     "points": ["Penthouses with sea views", "Sold with existing tenancy"]},

    {"group": "landed", "name": "Cabana", "district": "D28", "area": "Sunrise Terrace", "tenure": "103-year leasehold from 2009",
     "type": "Cluster house", "beds": "4 bedrooms + guest room", "size": "2,917 to 3,854 sqft", "from": 3150360,
     "points": ["Terrace, corner and semi-detached homes", "About S$1,080 psf", "One home with vacant possession"]},
    {"group": "landed", "name": "Alana", "district": "D28", "area": "Sunrise Terrace", "tenure": None,
     "type": "Cluster house", "beds": "4 bedrooms", "size": "3,025 to 3,735 sqft", "from": 3274378,
     "points": ["Two homes with private lift, sold vacant as bare units", "Standard and flexible payment schemes"]},
    {"group": "landed", "name": "Greenwood Mews", "district": "D11", "area": "Bukit Timah", "tenure": None,
     "type": "Cluster house", "beds": "4 and 5 bedrooms", "size": "3,100 to 3,154 sqft", "from": 4155100,
     "points": ["Vacant 5-bedroom available", "Showflat home with immediate occupancy"]},
    {"group": "landed", "name": "74 Gentle Villas", "district": "D11", "area": "Gentle Drive", "tenure": "99-year leasehold from 1993",
     "type": "Detached house", "beds": "5 bedrooms + family area", "size": "2,900 sqft built-up, 4,415 sqft land", "from": 6843250,
     "points": ["Vacant, immediate occupancy", "South-east facing"]},
    {"group": "landed", "name": "154 Shelford Road", "district": "D11", "area": "Shelford Road", "tenure": "Freehold",
     "type": "Terrace house", "beds": "3 bedrooms + helper's room", "size": "2,277 sqft land", "from": 8388000,
     "points": ["Freehold inter-terrace", "Sold with existing tenancy, suited to rebuilding or renovating"]},
    {"group": "landed", "name": "Cashew Green", "district": "D23", "area": "Bukit Panjang", "tenure": None,
     "type": "Detached house", "beds": "5 bedrooms", "size": "6,437 to 6,900 sqft built-up", "from": 9445240,
     "points": ["Private lift and pool", "Sold with existing tenancy"]},
    {"group": "landed", "name": "Seahill Townhouses", "district": "D05", "area": "West Coast Crescent", "tenure": None,
     "type": "Townhouse", "beds": "4 bedrooms + family room", "size": "3,574 sqft", "from": 4806943,
     "points": ["Open to PRs and foreigners, no landed approval needed"]},
]

# One photo per FEO project, from the developer's sales portal. The nightly job saves resized copies to images/feo/.
FEO_PHOTOS = {
    "The Serra Residences": "images/p/87664608.jpg",
    "Aurea": "images/p/11737673.jpg",
    'Amber House': "https://firebasestorage.googleapis.com/v0/b/get-senna.appspot.com/o/users%2Fr6sQunLthYbN1sDkgTGPEr6ttdJ3%2F019bc6cd-c101-7475-b078-a3b5b0ce3f7a__jpg?alt=media&token=a99c8afa-2d5e-4587-8e79-217842994f82",
    'One Leonie Residences': "https://firebasestorage.googleapis.com/v0/b/get-senna.appspot.com/o/users%2Fr6sQunLthYbN1sDkgTGPEr6ttdJ3%2F01a21b79-d50e-7247-804c-367309844dbf__jpg?alt=media&token=d231cd2f-bee2-44a2-af70-16c6c3619c8c",
    'Parksuites': "https://firebasestorage.googleapis.com/v0/b/get-senna.appspot.com/o/users%2Fr6sQunLthYbN1sDkgTGPEr6ttdJ3%2Fd240d8cf-018c-47e0-8990-3d050f307ad2__jpg?alt=media&token=7fe85699-7248-42b0-b041-e7ea6d5fe049",
    'Centro Residences': "https://firebasestorage.googleapis.com/v0/b/get-senna.appspot.com/o/users%2Fr6sQunLthYbN1sDkgTGPEr6ttdJ3%2F1371a5ad-7499-4f4e-9946-1aeb3814a94b__jpg?alt=media&token=12b727a4-0945-49f8-acf1-ecb50b030701",
    'Bijou': "https://firebasestorage.googleapis.com/v0/b/get-senna.appspot.com/o/users%2Fr6sQunLthYbN1sDkgTGPEr6ttdJ3%2Fffd8a5d5-1ef5-4f10-84d6-5edac820fa14__jpg?alt=media&token=a42027ee-0c57-4e7d-b210-2eaee3d8ac90",
    'Woodhaven': "https://firebasestorage.googleapis.com/v0/b/get-senna.appspot.com/o/users%2Fr6sQunLthYbN1sDkgTGPEr6ttdJ3%2F019db94b-dca7-7ccd-a33f-9581c05dd38b__jpg?alt=media&token=525c835e-4b68-41b0-85ac-32b18699b4ea",
    'Altez': "https://firebasestorage.googleapis.com/v0/b/get-senna.appspot.com/o/users%2Fr6sQunLthYbN1sDkgTGPEr6ttdJ3%2F5c4f9768-de55-44fb-bf98-7e9adf0af15e__jpg?alt=media&token=3e0d2d4e-a351-4427-ab98-bfe208e47923",
    'Alana': "https://firebasestorage.googleapis.com/v0/b/get-senna.appspot.com/o/users%2Fr6sQunLthYbN1sDkgTGPEr6ttdJ3%2F98289d4a-a872-4d7f-8b8e-f12a5f1aff64__jpg?alt=media&token=53d2a4ae-e3b0-4780-87d3-93e930cce39b",
    '74 Gentle Villas': "https://firebasestorage.googleapis.com/v0/b/get-senna.appspot.com/o/users%2Fr6sQunLthYbN1sDkgTGPEr6ttdJ3%2Fe9ae7411-7a80-4184-913b-03d48ffbe765__jpg?alt=media&token=cc248bba-6962-4409-84b9-4535b3927f64",
    'Greenwood Mews': "https://firebasestorage.googleapis.com/v0/b/get-senna.appspot.com/o/users%2Fr6sQunLthYbN1sDkgTGPEr6ttdJ3%2F019ee7f3-2ce6-7b54-b109-2ec8c40bfaa5__jpg?alt=media&token=ea36cf0b-934e-440d-903d-3e5d339bc36f",
    '154 Shelford Road': "https://firebasestorage.googleapis.com/v0/b/get-senna.appspot.com/o/users%2Fr6sQunLthYbN1sDkgTGPEr6ttdJ3%2F01a0fb06-08e0-7ccc-bbc3-78a02c1b0057__jpg?alt=media&token=89cde136-489a-4e42-a762-a8ece1772a51",
    'Cashew Green': "https://firebasestorage.googleapis.com/v0/b/get-senna.appspot.com/o/users%2Fr6sQunLthYbN1sDkgTGPEr6ttdJ3%2F6c7f7435-4edc-4ee4-8762-6d1c7f6c6982__jpg?alt=media&token=08a0f914-c245-486a-9337-2c72622a515f",
    'Seahill Townhouses': "https://firebasestorage.googleapis.com/v0/b/get-senna.appspot.com/o/users%2Fr6sQunLthYbN1sDkgTGPEr6ttdJ3%2Fab59fd8f-14fd-4ff0-9978-034ab44bedd7__png?alt=media&token=3c408cf2-d70c-4458-a28b-da08ba334060",
    'Skyline @ Orchard Boulevard': "https://firebasestorage.googleapis.com/v0/b/get-senna.appspot.com/o/users%2Fr6sQunLthYbN1sDkgTGPEr6ttdJ3%2F019bc027-77e4-7616-86ca-c9fa94d88726__webp?alt=media&token=838f8f90-7501-4417-adaf-22089b3e8ab9",
    'Alba': "https://firebasestorage.googleapis.com/v0/b/get-senna.appspot.com/o/users%2Fr6sQunLthYbN1sDkgTGPEr6ttdJ3%2F27a79ee1-4cf0-4c1b-b9bf-b4d9f3525eef__jpg?alt=media&token=eab54d8e-230c-4aa5-8033-e74fe3982ed8",
    'Cyan': "https://firebasestorage.googleapis.com/v0/b/get-senna.appspot.com/o/users%2Fr6sQunLthYbN1sDkgTGPEr6ttdJ3%2F4c96d8a2-1bfc-482d-82b5-eca6a7c8d30e__jpg?alt=media&token=307a10c1-0cfa-407b-baff-6fe0fb2240df",
    'Silversea': "https://firebasestorage.googleapis.com/v0/b/get-senna.appspot.com/o/users%2Fr6sQunLthYbN1sDkgTGPEr6ttdJ3%2Facf6dc80-cfcb-4101-b515-2d59baf08862__jpg?alt=media&token=bcaa81f5-b872-4873-9410-9e497e2cc125",
}


# Photos to fetch into images/l/ on the next site build (the listing owner's own PropertyGuru photos).
LISTING_PHOTO_SOURCES = {
}

# ---------------------------------------------------------------- upcoming launches (target dates)
# Target dates as planned by developers and reported in launch calendars; they can change.
# "when" sorts the calendar; "preview"/"booking" are shown as written. Update as dates are confirmed.
UPCOMING_CHECKED = "17 Dec 2026"
UPCOMING = [
    {"name": "Wynwood Grand", "ec": True, "when": "2026-12", "preview": "11 to 27 Dec 2026 (e-applications)", "booking": "16 Jan 2027"},
    {"name": "Solano Grand", "ec": True, "when": "2027-01", "preview": "Jan 2027", "booking": "Feb 2027"},
    {"name": "Chencharu Central Residences", "when": "2027-01", "preview": "16 Jan 2027", "booking": "30 Jan 2027"},
    {"name": "One Chuan Grove", "when": "2027-02", "preview": "13 Feb 2027", "booking": "27 Feb 2027"},
    {"name": "Lentor Signature", "when": "2027-02", "preview": "Feb 2027", "booking": "Feb to Mar 2027"},
    {"name": "The River Opus", "when": "2027-02", "preview": "End Feb 2027", "booking": "Q1 2027"},
    {"name": "Fablewoode Residences", "ec": True, "when": "2027-02", "preview": "Feb 2027, after Chinese New Year", "booking": ""},
    {"name": "Dorset Gardens", "when": "2027-03", "preview": "", "booking": "Q1 2027"},
    {"name": "Telok Blangah Road GLS", "when": "2027-03", "preview": "", "booking": "Q1 2027"},
    {"name": "Impressions At Dairy Farm", "when": "2027-05", "preview": "", "booking": "Q2 2027"},
    {"name": "North Park Central", "when": "2027-05", "preview": "", "booking": "Q2 2027"},
    {"name": "Dover Drive GLS", "when": "2027-05", "preview": "", "booking": "Q2 2027"},
    {"name": "Tanjong Rhu Road GLS", "when": "2027-05", "preview": "", "booking": "Q2 2027"},
    {"name": "Bedok Rise Residences", "when": "2027-07", "preview": "", "booking": "Q2 to Q3 2027"},
    {"name": "Hougang Central GLS", "when": "2027-09", "preview": "", "booking": "2H 2027"},
    {"name": "Kallang Close GLS", "when": "2027-09", "preview": "", "booking": "2H 2027"},
]

# Corrections and our own write-up for new launch pages. The nightly feed (data/launches.json) is replaced
# every night, so edits go here: any field set below replaces the feed's value for that project.
#   about:  our "About the project" paragraphs (replaces the feed's description)
#   sister: a related past launch whose sales (from URA's records) are shown for comparison
#   offer:  a short note shown after the key dates
LAUNCH_EDITS = {
    "Wynwood Grand": {
        "developer": "City Developments Limited (CDL)",
        "type": "Executive Condominium",
        "area": "Woodlands",
        "address_full": "Woodlands Drive 17 (near Woodlands South MRT)",
        "units": 430,
        "top": "2030 (expected)",
        "top_year": 2030,
        # indicative starting price released by the developer on 9 Dec 2026
        "price": 1478000,
        "psf_from": 1783,
        "facts": [("Blocks", "14 blocks of 8 storeys"), ("Site area", "About 271,330 sq ft"), ("Car park", "352 lots in a basement, 4 with EV chargers")],
        "unit_mix": [
            {"type": "3-Bedroom Deluxe (24 units)", "size": "829 sq ft", "price": "From S$1.478M (S$1,783 psf)"},
            {"type": "3-Bedroom Premium + Study (136 units)", "size": "883 to 915 sq ft", "price": ""},
            {"type": "4-Bedroom Premium (136 units)", "size": "1,066 to 1,076 sq ft", "price": "From S$1.908M (S$1,790 psf)"},
            {"type": "4-Bedroom Premium + Study (112 units)", "size": "1,163 to 1,173 sq ft", "price": ""},
            {"type": "5-Bedroom Premium (22 units)", "size": "1,313 sq ft", "price": "From S$2.348M (S$1,788 psf)"},
        ],
        # the feed's photos and site plan carry the agency's watermark, so show none; the fly-through stands in
        "image": None,
        "gallery": [],
        "plan": None,
        "flythrough": {
            "dir": "images/flythrough/wynwood-grand", "sheets": 8, "frames": 120, "fw": 800, "fh": 450,
            "caps": [
                (0, .12, "Executive condo · Woodlands Drive 17", "Wynwood Grand, from the air", "Keep scrolling to fly in."),
                (.14, .29, "Getting around", "Woodlands South MRT", "About a 5-minute walk, on the Thomson–East Coast Line."),
                (.31, .45, "Neighbourhood", "Along Woodlands Drive 17", "Near Woodlands Health Campus and ACE The Place CC."),
                (.48, .69, "The development", "14 blocks, 8 storeys", "430 homes, 3 to 5 bedrooms, on a 271,330 sq ft site."),
                (.71, .835, "Facilities", "50 m lap pool and gardens", "Tennis court, kids' pool and themed garden areas."),
                (.845, .95, "Next door", "Woodlands Healing Garden", "A landscaped park right beside the site."),
                (.955, 1.01, "Booking day 16 Jan 2027", "Register your interest", "We'll send the price list and floor plans."),
            ],
        },
        "about": [
            "Wynwood Grand is an executive condominium (EC) by City Developments Limited (CDL) on Woodlands Drive 17, the first new EC in Woodlands in about ten years. It has 430 homes in 14 blocks of 8 storeys, on a site of about 271,330 sq ft.",
            "There are no 1- or 2-bedroom units: homes range from 3-bedroom (829 sq ft) to 5-bedroom (1,313 sq ft). Facilities include a 50 m lap pool, a kids' pool, a tennis court, a gym and themed garden areas, with Woodlands Healing Garden right next door.",
            "Woodlands South MRT on the Thomson–East Coast Line is about a 5-minute walk away. Woodlands Health Campus, ACE The Place CC and Singapore Sports School are nearby.",
            "The land tender closed in August 2025, before the May 2026 changes to the EC rules, so Wynwood Grand comes under the existing rules: a 5-year minimum occupation period and the Deferred Payment Scheme. Eligible first-time buyers may get a CPF Housing Grant of up to S$30,000.",
            "Prices here are the developer's indicative starting prices released on 9 December 2026. The full price list is due on 14 and 15 January 2027 and prices can change.",
        ],
        "seo_title": "Wynwood Grand EC (D25): Prices, Booking 16 Jan 2027 | FindSGProperties.com",
        "seo_desc": "Wynwood Grand EC by CDL at Woodlands Drive 17: 430 homes, 3 to 5 bedrooms from S$1.478M. E-applications 11 to 27 Dec 2026, booking day 16 Jan 2027. Fly through the site, unit mix and EC rules.",
        "faq": [
            ("When is Wynwood Grand's booking day?", "Booking day is 16 January 2027. E-applications are open from 11 to 27 December 2026, and the developer plans to show the price list on 14 and 15 January 2027."),
            ("How much does Wynwood Grand cost?", "The developer's indicative starting prices are S$1.478M for a 3-bedroom (829 sq ft), S$1.908M for a 4-bedroom (1,066 sq ft) and S$2.348M for a 5-bedroom (1,313 sq ft), about S$1,783 to S$1,790 psf. Prices can change when the full list is released."),
            ("Can I buy Wynwood Grand?", "It's an EC, so HDB's eligibility rules apply: for example, a household income ceiling and citizenship rules for the applicants. Use our EC page to check, or ask us to check your case."),
            ("Is there a grant for Wynwood Grand?", "Eligible first-time buyers may get a CPF Housing Grant of up to S$30,000, depending on household income."),
            ("What is the minimum occupation period?", "5 years. Wynwood Grand's site was sold before the May 2026 changes to the EC rules, so the existing 5-year MOP and the Deferred Payment Scheme apply."),
            ("What is the nearest MRT station?", "Woodlands South MRT on the Thomson–East Coast Line, about a 5-minute walk away."),
            ("How many units are there?", "430: 24 3-bedroom Deluxe, 136 3-bedroom Premium + Study, 136 4-bedroom Premium, 112 4-bedroom Premium + Study and 22 5-bedroom Premium."),
        ],
        "offer": "Register with us before booking day and we'll check your EC eligibility and grant, and send the price list as soon as it's out.",
    },
    "The River Opus": {
        "developer": "Frasers Property and Mitsubishi Estate",
        "area": "River Valley",
        "address_full": "489 to 497 River Valley Road (former Valley Point)",
        "top": "2031 (target)",
        "top_year": 2031,
        # free-licence photos of the area (credits are read from scripts/area_photos.json)
        "area_photos": [
            ("Singapore_River_at_River_Valley_facing_west.jpg", "River Valley from above, with today's Fraser Suites tower (left), on the site of The River Opus"),
            ("Singapore_River_at_Robertson_Quay_2022_08_14.jpg", "The Singapore River at Robertson Quay"),
            ("Alkaff_Bridge.jpg", "Alkaff Bridge, on the river walk"),
            ("Robertson_Bridge_2022_08_14.jpg", "Robertson Bridge and the riverside park connector"),
            ("TE15_Great_World_MRT_upper_concourse_20221221_122155.jpg", "Great World MRT station, Thomson–East Coast Line"),
            ("Singapore_river_in_River_Valley_facing_North_west.jpg", "Condos along the river in River Valley"),
        ],
        "map_q": "Valley Point, 491 River Valley Road, Singapore 248371",
        "map_note": "On River Valley Road, on the site of Valley Point and Fraser Suites, next to Great World mall.",
        "facts": [("Towers", "3, of 20 to 26 storeys"), ("Unit types", "1-bedroom + study to 5-bedroom, including 30 sky villas")],
        # the feed's images carry the agency's watermark, so show none until we have clean ones
        "image": None,
        "gallery": [],
        "about": [
            "The River Opus is the redevelopment of Valley Point and Fraser Suites Singapore on River Valley Road, by a joint venture of Frasers Property (51%) and Mitsubishi Estate (49%). The site has a 999-year lease dating from 1877, which is unusual for a new launch this close to Orchard and the city.",
            "Frasers Property and Mitsubishi Estate have announced about 407 homes, including sky villas, alongside a new 184-unit Fraser Suites and shops and restaurants facing the Singapore River. Valley Point and Fraser Suites are due to close on 31 March 2027.",
            "Great World MRT on the Thomson–East Coast Line is about 800 m away, with Tiong Bahru (East–West Line) and Havelock close by, and Great World mall is next door.",
            "Unit sizes, floor plans and prices aren't out yet. The details here are from the developer's announcements and can change.",
        ],
        "sister": {"name": "THE ROBERTSON OPUS", "district": 9, "label": "The Robertson Opus",
                   "why": "Frasers Property's other 999-year launch on the Singapore River, launched in July 2025, is the closest guide to how The River Opus may be priced."},
        "seo_title": "The River Opus Condo (D10): 999-Year, Launch Date, Prices | FindSGProperties.com",
        "seo_desc": "The River Opus at River Valley Road: 999-year, about 407 homes by Frasers Property and Mitsubishi Estate. Target preview end Feb 2027, nearest MRT, and how The Robertson Opus sold.",
        "guide": "knowledge/the-river-opus-what-we-know.html",
        "faq": [
            ("When is The River Opus launching?", "The developer is targeting a preview in end February 2027. Dates can change: register with us and we'll tell you as soon as they're confirmed."),
            ("What is the tenure of The River Opus?", "999 years. The land lease dates from 1877, which is rare for a new launch this close to Orchard and the city."),
            ("How many units does The River Opus have?", "About 407 homes, including sky villas, in 3 towers of 20 to 26 storeys, according to Frasers Property and Mitsubishi Estate. A new 184-unit Fraser Suites and shops are also planned on the site."),
            ("Who is the developer of The River Opus?", "A joint venture of Frasers Property (51%) and Mitsubishi Estate (49%), announced on 30 September 2026."),
            ("What is the nearest MRT station to The River Opus?", "Great World MRT on the Thomson–East Coast Line, about 800 m away. Havelock and Tiong Bahru are also close by."),
            ("How much will The River Opus cost?", "Prices aren't out yet. Its closest guide is The Robertson Opus, Frasers Property's other 999-year launch on the Singapore River: see how it sold above. We'll update this page when indicative prices are released."),
            ("When will The River Opus be completed?", "The developer is targeting completion in 2031. Valley Point and Fraser Suites close on 31 March 2027 to make way for it."),
        ],
        "offer": "Register with us and on booking day we'll send you an estimated price for every unit that fits your budget, ranked, so you can choose quickly when your ballot number is called.",
    },
}

# A new launch to feature on the home page until the given date (YYYY-MM-DD). Set to None to hide.
HOME_LAUNCH = {"name": "The River Opus", "until": "2027-03-31",
               "photo": "Singapore_River_at_Robertson_Quay_2022_08_14.jpg",
               "eyebrow": "Upcoming new launch · District 10",
               "big": "999",
               "line": "A 999-year new home by the Singapore River, from Frasers Property and Mitsubishi Estate, next to Great World.",
               "stats": [("999-year", "lease"), ("About 407", "homes"), ("0.8 km", "to Great World MRT"), ("End Feb 2027", "target preview")]}
