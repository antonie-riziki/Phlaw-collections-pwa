"""Mock catalogue. Brands, prices, stock and reviews are invented for the prototype."""

CATEGORIES = [  # name, slug, description, image items, subcategories
    ("Kitchen & Dining", "kitchen-dining", "Cookware, tableware and storage", [("sufuria", "Steel"), ("pan", "Black"), ("cup", "Red")],
     ["Pots & Sufurias", "Frying Pans", "Cooking Utensils", "Cutlery", "Plates & Bowls", "Cups & Glasses", "Serving Dishes",
      "Food Storage", "Bottles & Flasks", "Kitchen Organizers", "Chopping Boards", "Kitchen Cleaning"]),
    ("Bathroom & Personal Care", "bathroom-personal-care", "Towels, mats and bathroom storage", [("towel", "Teal"), ("dispenser", "Beige")],
     ["Bath Towels", "Bathroom Mats", "Shower Curtains", "Soap Dispensers", "Toothbrush Holders", "Bathroom Storage", "Grooming Accessories", "Toiletry Bags"]),
    ("Home & Living", "home-living", "Bedding, curtains and decor", [("pillow", "White"), ("cushion", "Maroon"), ("vase", "Teal")],
     ["Bedsheets", "Blankets & Duvets", "Pillows", "Curtains", "Carpets & Rugs", "Cushions", "Home Decor"]),
    ("Cleaning & Laundry", "cleaning-laundry", "Mops, brooms and laundry care", [("mop", "Blue"), ("bucket", "Red"), ("detergent", "Green")],
     ["Mops", "Brooms", "Brushes", "Dustbins", "Detergents", "Cleaning Cloths", "Pegs & Hangers", "Laundry Baskets"]),
    ("Baby & Kids Essentials", "baby-kids", "Feeding, care, play and school", [("babybottle", "Teal"), ("toy", "Red")],
     ["Baby Feeding", "Baby Care", "Baby Blankets", "Toys", "Kids' Bags", "Kids' Household"]),
    ("Clothing & Fashion", "clothing-fashion", "For the whole family", [("dress", "Red"), ("shirt", "Navy")],
     ["Women", "Men", "Girls", "Boys", "Babies", "Teenagers", "Mothers", "Fathers"]),
    ("Footwear", "footwear", "Sneakers, school and office shoes", [("sneaker", "Red"), ("formal", "Brown")],
     ["Sneakers & Sports", "Official Shoes", "Casual Shoes", "Sandals & Slippers", "Heels", "Boots", "School Shoes", "Children's Shoes"]),
    ("Fashion Accessories", "fashion-accessories", "Bags, belts, caps and jewellery", [("handbag", "Brown"), ("sunglasses", "Black")],
     ["Handbags", "Wallets", "Belts", "Caps & Hats", "Sunglasses", "Jewellery", "Scarves"]),
    ("Household Goods", "household-goods", "Plastics, storage and seating", [("basin", "Blue"), ("stool", "Red")],
     ["Buckets & Basins", "Storage Containers", "Household Organizers", "Plastic Furniture", "Reusable Bags"]),
    ("Stationery & School", "stationery-school", "Back-to-school and office basics", [("backpack", "Navy"), ("pencil", "Red")],
     ["Books", "Pens & Pencils", "School Bags", "Lunch Boxes", "Geometry Sets", "Desk Organizers"]),
]

ADULT, MEN, KIDS = "S,M,L,XL,XXL", "M,L,XL,XXL", "3-4 yrs,5-6 yrs,7-8 yrs,9-10 yrs"
WS, MS, CS, SS = "37,38,39,40,41", "40,41,42,43,44", "26,28,30,32", "28,30,32,34,36"

# name | subcategory | price | previous | shape | colours | sizes | material | alternative names
PRODUCTS = f"""
Stainless Steel Sufuria Set of 5|Pots & Sufurias|2450|3100|sufuria|Steel||Stainless steel|cooking pots
Heavy Aluminium Sufuria 10L|Pots & Sufurias|1150||sufuria|Silver||Aluminium|cooking pot
Non-Stick Cooking Pot with Lid 6L|Pots & Sufurias|1890|2400|pot|Red,Black||Aluminium|sufuria casserole
Enamel Stew Pot 4L|Pots & Sufurias|980||pot|Blue,Red||Enamel steel|sufuria
Non-Stick Frying Pan 26cm|Frying Pans|850|1200|pan|Black,Red||Aluminium|skillet
Cast Iron Chapati Pan 30cm|Frying Pans|1450||pan|Black||Cast iron|chapati flat pan tawa
Egg and Pancake Pan 20cm|Frying Pans|520||pan|Green,Black||Aluminium|omelette pan
Wooden Cooking Spoon Set|Cooking Utensils|380||utensils|Wood||Hardwood|mwiko spatula
Silicone Kitchen Utensils 6-Piece|Cooking Utensils|990|1350|utensils|Teal,Grey||Silicone|spatula ladle
Stainless Cutlery Set 24-Piece|Cutlery|1600|2100|cutlery|Steel||Stainless steel|spoons forks knives
Table Spoons Pack of 12|Cutlery|420||cutlery|Silver||Stainless steel|kijiko
Ceramic Dinner Plates Set of 6|Plates & Bowls|1750|2200|plate|White,Blue||Ceramic|sahani
Melamine Plates Pack of 6|Plates & Bowls|720||plate|Green,Yellow||Melamine|sahani
Ceramic Soup Bowls Set of 6|Plates & Bowls|1100||bowl|White,Teal||Ceramic|bakuli
Ceramic Mugs Set of 6|Cups & Glasses|890|1150|cup|White,Yellow,Red||Ceramic|cups kikombe
Water Glasses Set of 6|Cups & Glasses|650||glass|Silver||Glass|tumblers
Insulated Hot Pot Serving Dish 3.5L|Serving Dishes|1980|2500|dish|Maroon,Navy||Insulated plastic and steel|hotpot casserole
Glass Serving Bowl with Lid|Serving Dishes|760||dish|Silver||Glass|salad bowl
Airtight Food Storage Containers 5-Piece|Food Storage|1250|1600|container|Green,Red||BPA-free plastic|storage containers tupperware
Cereal and Flour Containers Set of 3|Food Storage|1050||container|Grey,Teal||Plastic|storage containers jars
Insulated Vacuum Flask 1.8L|Bottles & Flasks|1350|1700|flask|Steel,Maroon,Black||Stainless steel|thermos chai flask
Sports Water Bottle 1L|Bottles & Flasks|350||bottle|Blue,Pink,Black||Tritan plastic|
3-Tier Kitchen Storage Rack|Kitchen Organizers|2200|2800|rack|Silver,Black||Powder-coated steel|shelf storage
Bamboo Chopping Board Large|Chopping Boards|680||board|Wood||Bamboo|cutting board
Colour-Coded Chopping Boards Set|Chopping Boards|590|750|board|Green,Red||Plastic|cutting board
Dish Scourers and Sponge Pack|Kitchen Cleaning|180||sponge|Yellow||Sponge and steel|steel wool scrubber
Cotton Bath Towel Large|Bath Towels|890|1200|towel|White,Blue,Maroon||100% cotton|taulo
Family Towel Set 4-Piece|Bath Towels|2300||towel|Beige,Grey||Cotton|
Quick-Dry Hand Towels 3-Pack|Bath Towels|450||towel|Teal,Pink||Microfibre|
Anti-Slip Bathroom Mat|Bathroom Mats|580|800|mat|Grey,Blue,Beige||Memory foam|bath rug
Waterproof Shower Curtain with Hooks|Shower Curtains|750||curtain|Blue,White,Teal||Polyester|
Refillable Soap Dispenser 450ml|Soap Dispensers|420||dispenser|White,Black,Teal||Plastic|sanitizer pump
Toothbrush Holder and Tumbler|Toothbrush Holders|290||holder|Grey,White||Plastic|
Over-Door Bathroom Caddy|Bathroom Storage|1150|1450|caddy|Silver,White||Steel|shower organiser
Hair Brush and Comb Set|Grooming Accessories|320||comb|Black,Pink||Plastic|
Travel Toiletry Bag|Toiletry Bags|650||pouch|Navy,Pink,Grey||Water-resistant nylon|wash bag
Cotton Bedsheet Set|Bedsheets|2200|2900|bedsheet|White,Blue,Maroon|4x6,5x6,6x6|Cotton blend|shuka bedding
Printed Microfibre Bedsheet Set|Bedsheets|1650||bedsheet|Teal,Pink|5x6,6x6|Microfibre|shuka
Woolly Fleece Blanket|Blankets & Duvets|1850|2400|blanket|Brown,Grey,Maroon||Fleece|blanketi
Warm Duvet 6x6|Blankets & Duvets|3900|4800|blanket|Beige,Navy||Polyester fill|comforter
Fibre Pillows Pair|Pillows|900|1200|pillow|White||Hollow fibre|mto
Memory Foam Pillow|Pillows|1400||pillow|White,Grey||Memory foam|
Blackout Curtains Pair|Curtains|2600|3400|curtain|Grey,Maroon,Navy||Polyester|pazia
Sheer Window Curtains Pair|Curtains|1200||curtain|White,Beige||Voile|pazia net
Living Room Carpet 5x7|Carpets & Rugs|4800|6200|rug|Grey,Maroon||Polypropylene|zulia
Non-Slip Door Mat|Carpets & Rugs|450||rug|Brown,Grey||Coir blend|doormat
Decorative Cushion Covers Set of 4|Cushions|1100|1400|cushion|Maroon,Teal,Yellow||Linen blend|throw pillow covers
Ceramic Flower Vase with Stems|Home Decor|980||vase|White,Teal||Ceramic|decoration
Silent Wall Clock 30cm|Home Decor|1200|1500|clock|Black,Red||Plastic and glass|
Spin Mop and Bucket Set|Mops|2100|2800|mop|Blue,Green||Microfibre|squeezer mop
Cotton String Mop|Mops|350||mop|White,Blue||Cotton|
Soft Indoor Broom|Brooms|280||broom|Red,Blue||Synthetic bristle|fagio
Outdoor Yard Broom|Brooms|420||broom|Beige||Natural fibre|fagio
Laundry Scrubbing Brush Pack|Brushes|220||brush|Blue,Red||Plastic|
Pedal Dustbin 20L|Dustbins|1350|1700|dustbin|Silver,Black||Steel|trash bin
Plastic Dustbin with Lid 60L|Dustbins|1600||dustbin|Green,Blue||Plastic|trash
Washing Powder 3kg|Detergents|690|820|detergent|Blue||Powder|soap sabuni
Multipurpose Liquid Soap 5L|Detergents|750||detergent|Green,Yellow||Liquid|sabuni
Microfibre Cleaning Cloths 10-Pack|Cleaning Cloths|480|650|cloth|Yellow,Blue||Microfibre|duster
Clothes Pegs Pack of 48|Pegs & Hangers|190||pegs|Blue||Plastic|
Non-Slip Hangers Pack of 20|Pegs & Hangers|520|700|hanger|Black,Grey||Plastic|
Foldable Laundry Basket|Laundry Baskets|850||basket|Grey,Beige,Navy||Fabric and steel|hamper
Woven Laundry Hamper with Lid|Laundry Baskets|1450|1850|basket|Brown,Beige||Woven plastic|
Anti-Colic Baby Bottles 3-Pack|Baby Feeding|950|1200|babybottle|Teal,Pink||BPA-free plastic|feeding bottle
Baby Feeding Bowl and Spoon|Baby Feeding|390||bowl|Yellow,Green||Silicone|weaning set
Baby Care Gift Set|Baby Care|1650|2100|lotion|Pink,Teal||Assorted|lotion oil jelly
Soft Baby Shawl Blanket|Baby Blankets|1100||blanket|Pink,Yellow,White||Cotton|baby shawl
Stacking Alphabet Blocks|Toys|680||toy|Red||Plastic|building blocks
Kids Trolley Backpack|Kids' Bags|1750|2200|backpack|Blue,Pink||Polyester|school bag
Toddler Day Bag|Kids' Bags|790||backpack|Yellow,Teal||Canvas|
Kids Step Stool|Kids' Household|480||stool|Blue,Pink||Plastic|
Women's Wrap Midi Dress|Women|1450|1900|dress|Maroon,Teal,Black|{ADULT}|Crepe|
Women's Ankara-Style A-Line Dress|Women|1850||dress|Orange,Purple|{ADULT}|Cotton|kitenge
Women's Fitted Ribbed Top|Women|650||top|White,Black,Pink|{ADULT}|Cotton rib|blouse
Women's Pleated Midi Skirt|Women|980|1300|skirt|Beige,Black,Green|{ADULT}|Polyester|
Women's High-Waist Jeans|Women|1600|2000|trousers|Blue,Black|{SS}|Stretch denim|denim pants
Women's Office Trousers|Women|1350||trousers|Black,Navy,Beige|{SS}|Polyviscose|
Women's Light Denim Jacket|Women|1900|2500|jacket|Blue,Black|{ADULT}|Denim|
Women's Cotton Briefs 3-Pack|Women|550||innerwear|Pink,Black|S,M,L,XL|Cotton|innerwear panties
Men's Formal Long-Sleeve Shirt|Men|1200|1550|shirt|White,Blue,Navy|{MEN}|Poly-cotton|official shirt
Men's Crew Neck T-Shirt|Men|550||top|Black,White,Green,Red|{MEN}|100% cotton|tshirt
Men's Slim Chino Trousers|Men|1550|1950|trousers|Beige,Navy,Black|{SS}|Cotton twill|khaki
Men's Straight Leg Jeans|Men|1700||trousers|Blue,Black|{SS}|Denim|
Men's Cargo Shorts|Men|900|1200|shorts|Green,Beige|{SS}|Cotton|
Men's Bomber Jacket|Men|2400|3200|jacket|Black,Green,Navy|{MEN}|Nylon|
Men's Boxer Briefs 3-Pack|Men|750||innerwear|Black,Navy|{MEN}|Cotton|boxers innerwear
Girls' Party Dress|Girls|1250|1600|dress|Pink,Purple,Red|{KIDS}|Cotton and tulle|
Girls' Printed Tops 2-Pack|Girls|700||top|Pink,Yellow|{KIDS}|Cotton|
Girls' Stretch Leggings|Girls|450||leggings|Black,Pink,Navy|{KIDS}|Cotton elastane|
Girls' Denim Skirt|Girls|750|950|skirt|Blue|{KIDS}|Denim|
Girls' Hooded Jacket|Girls|1300||jacket|Purple,Pink|{KIDS}|Fleece|
Boys' Plain T-Shirt 2-Pack|Boys|700|900|top|Blue,Red,Green|{KIDS}|Cotton|tshirt
Boys' Smart Shirt|Boys|750||shirt|White,Blue|{KIDS}|Poly-cotton|
Boys' Play Shorts|Boys|480||shorts|Navy,Grey|{KIDS}|Cotton|
Boys' Jeans|Boys|950|1200|trousers|Blue,Black|{KIDS}|Denim|
Boys' Zip Jacket|Boys|1400||jacket|Navy,Green|{KIDS}|Polyester|
Baby Cotton Rompers 3-Pack|Babies|1100|1400|romper|Pink,Blue,Yellow|0-3 m,3-6 m,6-12 m|Cotton|babygrow
Baby Onesie Sleepsuit|Babies|650||romper|White,Grey,Teal|0-3 m,3-6 m,6-12 m|Cotton|pyjamas sleepwear
Baby Outfit Set|Babies|1350||romper|Beige,Green|3-6 m,6-12 m,12-18 m|Cotton|clothing set
Teen Girls' Oversized Tee|Teenagers|750||top|White,Pink,Black|S,M,L|Cotton|tshirt
Teen Boys' Jogger Pants|Teenagers|1100|1400|trousers|Grey,Black|S,M,L|Cotton fleece|sweatpants
Teen Unisex Hoodie|Teenagers|1600|2100|jacket|Maroon,Black,Grey|S,M,L,XL|Fleece|sweatshirt
Maternity Wrap Dress|Mothers|1750|2200|dress|Teal,Navy|{ADULT}|Stretch jersey|pregnancy
Nursing Top with Easy Access|Mothers|950||top|Grey,Maroon|{ADULT}|Cotton|breastfeeding
Maternity Comfort Leggings|Mothers|850||leggings|Black,Grey|{ADULT}|Cotton elastane|pregnancy
Fathers' Polo Shirt|Fathers|950|1200|shirt|Maroon,Navy,Grey|{MEN}|Pique cotton|polo tshirt
Fathers' Classic Trousers|Fathers|1650||trousers|Black,Grey,Brown|{SS}|Polyester wool|formal
Unisex Running Sneakers|Sneakers & Sports|2600|3400|sneaker|Black,White,Red|{MS}|Mesh and rubber|sports shoes trainers
Women's Canvas Sneakers|Sneakers & Sports|1500||sneaker|White,Pink,Navy|{WS}|Canvas|trainers
Men's Leather Official Shoes|Official Shoes|3200|4100|formal|Black,Brown|{MS}|Genuine leather|formal office
Men's Casual Loafers|Casual Shoes|2100||formal|Brown,Navy|{MS}|Faux suede|moccasins
Women's Strappy Sandals|Sandals & Slippers|950|1250|sandal|Brown,Black|{WS}|Faux leather|
Men's Open Sandals|Sandals & Slippers|1100||sandal|Brown,Black|{MS}|Leather|akala
Soft Indoor Slippers|Sandals & Slippers|380||slipper|Grey,Pink,Navy|38,40,42|EVA and plush|bathroom slippers
Women's Block Heels|Heels|1850|2300|heel|Black,Beige,Red|{WS}|Faux leather|
Women's Ankle Boots|Boots|2900||boot|Black,Brown|{WS}|Faux leather|
Men's Work Boots|Boots|3600|4400|boot|Brown,Black|{MS}|Leather|safety
Black Leather School Shoes|School Shoes|1650|2000|formal|Black|32,34,36,38,40|Leather|school shoes
Girls' Strap School Shoes|School Shoes|1450||sandal|Black|28,30,32,34|Faux leather|school shoes mary jane
Kids' Velcro Sneakers|Children's Shoes|1200|1500|sneaker|Blue,Pink|{CS}|Mesh|trainers
Kids' Gumboots|Children's Shoes|750||boot|Yellow,Blue|{CS}|PVC|rain boots
Women's Structured Handbag|Handbags|1950|2600|handbag|Brown,Black,Maroon||Faux leather|purse
Women's Canvas Tote Bag|Handbags|850||handbag|Beige,Navy||Canvas|
Men's Leather Wallet|Wallets|780|1000|wallet|Brown,Black||Genuine leather|purse
Men's Reversible Belt|Belts|650||belt|Black,Brown||Faux leather|mshipi
Adjustable Baseball Cap|Caps & Hats|390||cap|Black,Navy,Red||Cotton|kofia
Wide Brim Sun Hat|Caps & Hats|620||hat|Beige,Black||Straw blend|kofia
UV400 Sunglasses|Sunglasses|550|800|sunglasses|Black,Brown||Polycarbonate|shades
Beaded Necklace and Earrings Set|Jewellery|720||necklace|Red,Blue,Green||Glass beads|jewelry
Soft Woven Scarf|Scarves|480||scarf|Maroon,Grey,Teal||Viscose|shawl
Plastic Bucket with Lid 20L|Buckets & Basins|390||bucket|Blue,Red,Green||Food-grade plastic|ndoo
Washing Basins Set of 3|Buckets & Basins|750|950|basin|Blue,Pink,Green||Plastic|karai beseni
Water Storage Drum 100L|Buckets & Basins|1900||dustbin|Blue||Plastic|pipa water container
Stackable Storage Boxes Set of 3|Storage Containers|1450|1850|container|Blue,Grey||Plastic|storage containers
Under-Bed Storage Bag|Storage Containers|620||pouch|Grey,Beige||Non-woven fabric|storage organiser
Multi-Pocket Hanging Organizer|Household Organizers|580||pouch|Grey,Navy||Fabric|shoe organiser
Desk and Vanity Organizer|Household Organizers|690||organiser|Beige,Grey||Plastic|
Plastic Stool|Plastic Furniture|450||stool|Red,Blue,Brown||Plastic|kiti
Reusable Shopping Bags 5-Pack|Reusable Bags|350||handbag|Green,Blue||Woven polypropylene|kiondo carrier
A4 Exercise Books 12-Pack|Books|720|850|book|Red,Blue||96 pages|kitabu
Hardcover Notebook A5|Books|280||book|Black,Teal,Maroon||Paper|journal diary
Ballpoint Pens Box of 50|Pens & Pencils|650|800|pen|Blue,Black||Plastic|biro kalamu
Coloured Pencils Set of 24|Pens & Pencils|420||pencil|Red||Wood|crayons
Durable School Backpack|School Bags|1400|1800|backpack|Navy,Black,Red||Polyester|school bag
Insulated Lunch Box with Flask|Lunch Boxes|890|1100|lunchbox|Blue,Pink,Green||Plastic and steel|snack tin
Mathematical Geometry Set|Geometry Sets|250||geometry|Blue||Metal tin|oxford set compass protractor
Stationery Desk Caddy|Desk Organizers|520||organiser|Black,Teal||Plastic|
"""

SIZE_CHARTS = {"Women": "women", "Mothers": "women", "Men": "men", "Fathers": "men", "Teenagers": "men",
               "Girls": "kids", "Boys": "kids", "Babies": "baby"}

GENDERS = {"Women": ("women", "adult"), "Men": ("men", "adult"), "Girls": ("girls", "kids"), "Boys": ("boys", "kids"),
           "Babies": ("unisex", "baby"), "Teenagers": ("unisex", "teen"), "Mothers": ("women", "adult"), "Fathers": ("men", "adult")}

ROOMS = [  # name, slug, description, subcategories, tile items, background
    ("Kitchen", "kitchen", "Cook, serve and store with ease.",
     ["Pots & Sufurias", "Frying Pans", "Cooking Utensils", "Cutlery", "Plates & Bowls", "Cups & Glasses", "Serving Dishes",
      "Food Storage", "Bottles & Flasks", "Kitchen Organizers", "Chopping Boards", "Kitchen Cleaning"],
     [("sufuria", "Steel"), ("flask", "Maroon"), ("container", "Green")], ("#f3e7d6", "#dcc7a8")),
    ("Bathroom", "bathroom", "Fresh towels, mats and tidy shelves.",
     ["Bath Towels", "Bathroom Mats", "Shower Curtains", "Soap Dispensers", "Toothbrush Holders", "Bathroom Storage", "Grooming Accessories", "Toiletry Bags"],
     [("towel", "Teal"), ("dispenser", "White"), ("holder", "Grey")], ("#e3eff0", "#bfd8da")),
    ("Bedroom", "bedroom", "Bedding and curtains for better rest.",
     ["Bedsheets", "Blankets & Duvets", "Pillows", "Curtains"],
     [("pillow", "White"), ("bedsheet", "Navy"), ("blanket", "Maroon")], ("#ece7ef", "#cfc6d8")),
    ("Living Room", "living-room", "Rugs, cushions and finishing touches.",
     ["Carpets & Rugs", "Cushions", "Home Decor", "Curtains"],
     [("cushion", "Yellow"), ("vase", "Teal"), ("clock", "Black")], ("#f1e9e4", "#d9c8bc")),
    ("Laundry Area", "laundry-area", "Wash, dry and keep it spotless.",
     ["Mops", "Brooms", "Brushes", "Detergents", "Cleaning Cloths", "Pegs & Hangers", "Laundry Baskets", "Buckets & Basins"],
     [("basket", "Navy"), ("detergent", "Blue"), ("bucket", "Red")], ("#e6efe6", "#c6dac6")),
    ("Baby & Kids Room", "baby-kids-room", "Gentle essentials for little ones.",
     ["Baby Feeding", "Baby Care", "Baby Blankets", "Toys", "Kids' Bags", "Kids' Household", "Babies", "Children's Shoes"],
     [("toy", "Red"), ("babybottle", "Pink"), ("romper", "Yellow")], ("#f6e9ee", "#e6cbd5")),
]

BUNDLES = [  # name, slug, percent, description, products
    ("New Home Kitchen Starter", "kitchen-starter", 8, "Sufurias, pan, plates, mugs and spoons to get cooking.",
     ["Stainless Steel Sufuria Set of 5", "Non-Stick Frying Pan 26cm", "Melamine Plates Pack of 6", "Ceramic Mugs Set of 6", "Wooden Cooking Spoon Set"]),
    ("Fresh Bathroom Set", "fresh-bathroom", 10, "Towel, mat, soap dispenser and toothbrush holder.",
     ["Cotton Bath Towel Large", "Anti-Slip Bathroom Mat", "Refillable Soap Dispenser 450ml", "Toothbrush Holder and Tumbler"]),
    ("Back to School Pack", "back-to-school", 7, "Bag, books, geometry set and lunch box.",
     ["Durable School Backpack", "A4 Exercise Books 12-Pack", "Mathematical Geometry Set", "Insulated Lunch Box with Flask"]),
    ("New Baby Welcome", "new-baby", 8, "Bottles, rompers, shawl and care set.",
     ["Anti-Colic Baby Bottles 3-Pack", "Baby Cotton Rompers 3-Pack", "Soft Baby Shawl Blanket", "Baby Care Gift Set"]),
]

COUNTIES_NEARBY = ["Kiambu", "Machakos", "Kajiado", "Murang'a"]
COUNTIES_TOWNS = ["Mombasa", "Kisumu", "Nakuru", "Uasin Gishu", "Nyeri", "Meru", "Kirinyaga", "Embu", "Nyandarua", "Laikipia",
                  "Kericho", "Bomet", "Nandi", "Kakamega", "Bungoma", "Vihiga", "Siaya", "Homa Bay", "Migori", "Kisii",
                  "Nyamira", "Narok", "Trans Nzoia", "Kilifi", "Makueni", "Tharaka-Nithi", "Kitui", "Busia"]
COUNTIES_FAR = ["Kwale", "Tana River", "Lamu", "Taita-Taveta", "Garissa", "Wajir", "Mandera", "Marsabit", "Isiolo", "Turkana",
                "West Pokot", "Samburu", "Elgeyo-Marakwet", "Baringo"]

ZONES = [  # name, counties, fee, free_over, min, max, cod
    ("Nairobi", ["Nairobi"], 200, 5000, 1, 2, True),
    ("Nairobi Metro", COUNTIES_NEARBY, 300, 7000, 1, 3, True),
    ("Upcountry", COUNTIES_TOWNS, 400, 10000, 2, 4, True),
    ("Far Counties", COUNTIES_FAR, 600, None, 3, 7, False),
]

KNOWLEDGE = [
    ("Returns", "return, refund, exchange, faulty, damaged, wrong item",
     "Unused items in their original packaging can be returned within 7 days of delivery. Innerwear, feeding bottles and opened care products cannot be returned unless faulty. Contact support with your order number."),
    ("Payments", "payment, pay, mpesa, m-pesa, card",
     "You can pay by M-Pesa, card or cash on delivery where available. In this prototype M-Pesa and card payments are simulated and no money moves."),
    ("Cash on delivery", "cash on delivery, cod, pay on arrival",
     "Cash on delivery is offered in most counties for orders up to KSh 15,000."),
    ("Sizing", "size chart, what size, sizing, measure",
     "Each clothing and footwear page has a size chart. If you are between sizes, choose the larger one."),
    ("Contact", "contact, call, phone number, whatsapp, human, agent",
     "Use the phone button on any page to call us or open WhatsApp."),
    ("What we do not sell", "alcohol, phones, electronics, television",
     "We do not sell alcohol, mobile phones, electronics or electrical appliances."),
]

REVIEW_TEXT = {
    5: ["Exactly as described and good quality.", "Very happy, delivery was quick.", "Better than I expected for the price.", "Will definitely order again."],
    4: ["Good value for money.", "Nice quality, packaging could be better.", "Works well so far.", "Colour is slightly different but I like it."],
    3: ["It is okay for the price.", "Average, does the job.", "Delivery took a day longer than I hoped."],
}
PEOPLE = ["Achieng O.", "Brian K.", "Caroline W.", "David M.", "Esther N.", "Faith A.", "George O.", "Halima S.",
          "Ian M.", "Joyce C.", "Kevin N.", "Lucy W.", "Mercy J.", "Noah K.", "Purity M.", "Samuel T."]
