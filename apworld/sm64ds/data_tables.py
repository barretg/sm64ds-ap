"""Static game data. Course/star numbering is the game's own: save byte = course, bit = star (0 = 100 coins)."""
COURSES = {
    0: ("BoB", "Bob-omb Battlefield"), 1: ("WF", "Whomp's Fortress"), 2: ("JRB", "Jolly Roger Bay"),
    3: ("CCM", "Cool, Cool Mountain"), 4: ("BBH", "Big Boo's Haunt"), 5: ("HMC", "Hazy Maze Cave"),
    6: ("LLL", "Lethal Lava Land"), 7: ("SSL", "Shifting Sand Land"), 8: ("DDD", "Dire, Dire Docks"),
    9: ("SL", "Snowman's Land"), 10: ("WDW", "Wet-Dry World"), 11: ("TTM", "Tall, Tall Mountain"),
    12: ("THI", "Tiny-Huge Island"), 13: ("TTC", "Tick Tock Clock"), 14: ("RR", "Rainbow Ride"),
    15: ("BitDW", "Bowser in the Dark World"), 16: ("BitFS", "Bowser in the Fire Sea"), 17: ("BitS", "Bowser in the Sky"),
    18: ("Goomboss", "Goomboss Battle"), 19: ("Big Boo", "Big Boo Battle"), 20: ("Chilly", "Chief Chilly Challenge"),
    21: ("PSS", "The Princess's Secret Slide"), 22: ("Aquarium", "The Secret Aquarium"), 23: ("Switch", "? Switch"),
    24: ("Moat", "The Secret Under the Moat"), 25: ("Waterfall", "Behind the Waterfall"), 26: ("Rainbows", "Over the Rainbows"),
    27: ("Fort", "The Secret of Battle Fort"), 28: ("Isles", "Sunshine Isles"), 29: ("Castle", "Castle"),
}

# course -> [(star bit, name, rule)]. Rule syntax is documented in rules.py. Sources: tools/reach (real collision and
# jump physics, run with SPD=.93 VY=.96 so nothing needs a near-perfect jump) and the game's own hit checks.
# Where moving platforms or poles matter, which reach does not model, the rule asks for a generous set of moves.
# The double jump comes with TJ, so a flip (BF, SF) gives height but not its distance: there such rules add LJ.
# Facts behind the odd ones: star switches only need standing on. Black bricks break for Wario only, plain bricks
# for anyone but Yoshi. Yoshi cannot hurt boos, and his tongue does nothing to bullies. Only Mario can win the
# Koopa races. The ice around two CCM red coins melts when Yoshi licks the fire next to it.
STARS = {
    0: [
        (1, "Big Bob-omb on the Summit", "Y:TG | MLW:PU"),
        (2, "Footrace with Koopa the Quick", "M"),
        (3, "5 Silver Stars!", "*:CL,GP | ML:TJ,GP | L:BF,GP | Y:TJ,GP | Y:FJ,GP && SILVER"),
        (4, "Big Bob-omb's Revenge", "M:PU"),
        (5, "Mario Wings to the Sky", "M:TJ ; SW,CN"),
        (6, "Find the 8 Red Coins", "L:BF | Y:FJ,CL | Y:FJ,TJ | *:CL,HI ; CN"),
        (7, "Behind Chain-Chomp's Gate", "*:GP"),
    ],
    1: [
        (1, "Chip off Whomp's Block", "*:GP,HI"),
        (2, "To the Top of the Fortress", "*:GP,HI"),
        (3, "Shoot into the Wild Blue", "*:HI | MLY ; CN | W:LG ; CN"),
        (4, "Red Coins on the Floating Isle", "M:LJ,LG,WK | M:LJ,LG,TJ | L:BF,LG | *:TJ,LG,CL | *:HI,LJ,LG,CL"),
        (5, "Fall onto the Caged Island", "*:TJ,CL,GP | *:HI,LJ,CL,GP"),
        (6, "Blast Away the Wall", "MLY ; CN | W:HI ; CN | W:LG ; CN"),
        (7, "Switch Star of the Fortress", "MLW:BR,HI | Y:KK,HI"),
    ],
    2: [
        (1, "Plunder in the Sunken Ship", "MLY | W:HI | W:LG"),
        (2, "Can the Eel Come out to Play?", ""),
        (3, "Treasure in the Ocean Cave", ""),
        (4, "Blast to the Stone Pillar", "*:CL ; CN"),
        (5, "Red Coins on the Ship Afloat", "MLY:TJ,LG | M:WK,LG,HI | L:BF"),
        (6, "Switch Star of the Bay", ""),
        (7, "Through the Jet Stream", "W ; SW"),
    ],
    3: [
        (1, "Slip Slidin' Away", "MLY | W:HI | W:LG"),
        (2, "Li'l Penguin Lost", "MLW:PU | Y:TG"),
        (3, "Big Penguin Race", "MLY | W:HI | W:LG"),
        (4, "Frosty Slide for 8 Red Coins", "Y:TG,HI | Y:TG,LG | Y:TG,FJ"),
        (5, "Snowman's Lost His Head", ""),
        (6, "Mario's Super Wall Kick", "M:WK | *:HI,LJ"),
        (7, "Switch Star of Cool, Cool Mountain", "W:GP,BF | W:GP,SF | W:GP,LJ"),
    ],
    4: [
        (1, "Go on a Ghost Hunt", "MLW:BR"),
        (2, "Ride Big Boo's Merry-Go-Round", "MLW:BR"),
        (3, "Secret of the Haunted Books", "ML:TJ,BR | M:WK,BR | L:BF,BR | Y:TJ,LG,BR | W:HI,BR"),
        (4, "Seek the 8 Red Coins", "ML:TJ | M:WK | L:BF | Y:TJ,LG | W:HI,BR"),
        (5, "Big Boo's Balcony", "M:TJ,LG,BR | M:WK,LG,BR | L:BF,BR"),
        (6, "Eye to Eye in the Secret Room", "L:BF ; SW"),
        (7, "Switch Star in the Basement", "W:BR"),
    ],
    5: [
        (1, "Swimming Beast in the Cavern", "*:GP"),
        (2, "Elevate for 8 Red Coins", "MLW:HI,CL,BR"),
        (3, "Metal-Head Wario Can Move", "W:LG ; SW"),
        (4, "Navigating the Toxic Maze", "*:LJ | ML:TJ | L:BF | L:LG | Y:FJ"),
        (5, "A-Maze-ing Emergency Exit", "ML:TJ | L:BF | *:TJ,LG,CL | *:HI,LJ,LG,CL"),
        (6, "Watch for Rolling Rocks", "M:WK,LJ | M:TJ | L:BF | *:LJ,HI | Y:FJ,HI"),
        (7, "Underground Switch Star", "W:BR,HI | W:BR,LJ | W:BR,LG"),
    ],
    6: [
        (1, "Boil the Big Bully", "*:HT,TJ | *:HT,LJ | L:HT,BF | Y:HT,FJ"),
        (2, "Bully the Bullies", "*:HT,TJ | *:HT,LJ | L:HT,BF | Y:HT,FJ"),
        (3, "8-Coin Puzzle with 15 Pieces", "*:TJ | L:BF | *:HI,LJ | M:LJ | Y:FJ"),
        (4, "Red-Hot Log Rolling", "*:TJ | L:BF | *:HI,LJ"),
        (5, "Hot-Foot-It into the Volcano", "MLY:TJ | W:TJ,CL | W:TJ,LG | L:BF | *:HI,LJ,CL | *:HI,LJ,LG | Y:HI,FJ,CL | Y:HI,FJ,LG"),
        (6, "Inside the Volcano", "*:TJ,CL | L:BF,CL | *:HI,LJ,CL | Y:HI,FJ,CL"),
        (7, "Flaming Silver Stars", "MLY:HI,LJ | L:BF | W:HI,LJ,LG && SILVER"),
    ],
    7: [
        (1, "In the Talons of the Big Bird", "*:HI,BR"),
        (2, "Shining Atop the Pyramid", ""),
        (3, "Inside the Ancient Pyramid", "*:HI,LG | *:HI,CL | ML:TJ | L:BF | Y:FJ,LG"),
        (4, "Stand Tall on the Four Pillars", "M:TJ,GP,PU ; SW,CN"),
        (5, "Tox Box Switch Star", "W:BR"),
        (6, "Pyramid Puzzle", "*:HI,LG | *:HI,CL | ML:TJ | L:BF | Y:FJ,LG && SILVER"),
        (7, "Free Flying for 8 Red Coins", "M:TJ,BR ; SW,CN"),
    ],
    8: [
        (1, "Board Bowser's Sub", "*:HI"),
        (2, "Chests in the Current", ""),
        (3, "Pole-Jumping for Red Coins", "*:TJ,CL ; FS | L:BF,CL ; FS | *:HI,LJ,CL ; FS"),
        (4, "Through the Jet Stream", "W ; SW"),
        (5, "Koopa Surfin' Switch Star", "W:BR,HI"),
        (6, "Inside the Cage", "L:HI ; SW"),
        (7, "The Manta Ray's Reward", ""),
    ],
    9: [
        (1, "Snowman's Big Head", "*:HI | MLY:LG"),
        (2, "Chill with the Bully", "*:HT"),
        (3, "Yoshi's Ice Sculpture", "Y:TG,TJ ; SW"),
        (4, "Whirl from the Freezing Pond", "*:HI"),
        (5, "Snowman's Silver Star", "MLY | W:HI | W:LG && SILVER"),
        (6, "Into the Igloo", "L:TJ ; SW | L:BF ; SW"),
        (7, "Red Coins in the House", "*:HI"),
    ],
    10: [
        (1, "Shocking Arrow Lifts!", "ML:TJ | L:BF | L:LG | MY:HI,LG | MY:LJ,LG | Y:HI,FJ | Y:LG,FJ | *:HI,LJ"),
        (2, "Top o' the Town", "MLY:TJ | L:BF | L:LG | M:HI,LG | MY:LJ,LG | Y:BF,LG | Y:HI,FJ | Y:LG,FJ | W:HI,LJ,LG"),
        (3, "5 Secrets in the Shallows & Sky", "MLY:TJ | L:BF | MLY:HI,LG | Y:HI,FJ | *:HI,LJ"),
        (4, "Express Elevator--Hurry Up!", "*:TJ | L:BF | *:HI,LJ"),
        (5, "Go to Town for the Red Coins", "L:BR,BF ; CN | L:BR,HI,LG ; CN | MW:BR,HI,LJ,LG ; CN"),
        (6, "Quick Race Through Downtown!", "L:HI,LG ; SW,CN"),
        (7, "Soaked Silver Stars", "L:BF,BR | M:TJ,BF,LG,BR && SILVER"),
    ],
    11: [
        (1, "Scale the Mountain", "L | *:HI | MY:LJ | MY:LG | M:WK | Y:FJ | W:LJ,LG"),
        (2, "Mystery of the Monkey Cage", "L:PU | MW:PU,HI | M:PU,LJ | M:PU,LG | M:PU,WK | W:PU,LJ,LG"),
        (3, "Scary 'Shrooms, Red Coins", "MLY | W:HI | W:LG"),
        (4, "Mysterious Mountainside", "MWY:HI | L:TJ | L:BF | MLY:LJ | MY:LG | M:WK | Y:FJ | W:LJ,LG"),
        (5, "Blast to the Lonely Mushroom", "MLY ; CN | W:HI ; CN | W:LJ ; CN | W:LG ; CN | MLY:LJ | L:BF | W:LJ,HI | W:LJ,LG"),
        (6, "5 Secrets of the Mountain", "M:TJ ; SW"),
        (7, "Breathtaking View from the Bridge", "W:BR,HI | W:BR,LJ,LG"),
    ],
    12: [
        (1, "Pluck the Piranha Flower", "MLY:BR | W:BR,HI"),
        (2, "The Tip Top of the Huge Island", "MLY:HI | M:LG | LY:LG,LJ | Y:LG,FJ | W:BF | W:SF | W:TJ,LG"),
        (3, "Rematch with Koopa the Quick", "M"),
        (4, "Klepto the Condor", "L:BF,BR | *:HI,LJ,LG,BR"),
        (5, "Wiggler's Red Coins", "M:WK,HI | L:BF"),
        (6, "Make Wiggler Squirm", "*:GP,HI"),
        (7, "Switch Star on the Island", "M:WK,HI,GP | L:BF,GP"),
    ],
    13: [
        (1, "Luigi in the Cage", "L:TJ,LG ; SW | L:BF,LG ; SW"),
        (2, "The Pendulum Switch Star", "ML:TJ | L:BF | Y:TJ,LG | *:TJ,LG,CL | *:HI,LJ,LG,CL"),
        (3, "Get a Hand", "ML:TJ | L:BF | Y:TJ,LG | *:TJ,LG,CL | *:HI,LJ,LG,CL"),
        (4, "Stomp on the Thwomp", "ML:TJ,LG | L:BF,LG | *:TJ,LG,CL | *:HI,LJ,LG,CL"),
        (5, "Timed Jumps on Moving Bars", "ML:TJ,LG | M:TJ,WK | L:BF,LG | Y:TJ,FJ,LG | *:TJ,LG,CL | *:HI,LJ,LG,CL"),
        (6, "Stop Time for Red Coins", "*:TJ,LG | *:HI,LJ,LG"),
        (7, "Tick Tock Silver Stars", "*:TJ,LG,CL | *:HI,LJ,LG,CL && SILVER"),
    ],
    14: [
        (1, "Cruiser Crossing the Rainbow", "*:TJ,LG,CL | *:HI,LJ,LG,CL"),
        (2, "The Big House in the Sky", "*:TJ,LG | *:HI,LJ,LG"),
        (3, "Coins Amassed in a Maze", "M:TJ,BF | M:TJ,SF | M:BF,LG | L:BF | L:TJ,SF | Y:TJ,FJ,LG | Y:TJ,BF,LG | Y:TJ,SF,LG"),
        (4, "Swingin' in the Breeze", "*:TJ,LG | *:HI,LJ,LG | L:BF"),
        (5, "Tricky Triangles!", "*:TJ,LG | *:HI,LJ,LG"),
        (6, "Somewhere over the Rainbow", "*:TJ,LG,CL ; CN | *:HI,LJ,LG,CL ; CN"),
        (7, "Switch Star of the Manor", "*:TJ,LG | *:HI,LJ,LG"),
    ],
    15: [
        (1, "Red Coins", "L:BF | *:TJ,LG | *:HI,LJ"),
        (2, "Switch Star", "L:BF | *:TJ,LG | *:HI,LJ"),
    ],
    16: [
        (1, "Red Coins", "*:TJ,LG,CL | *:HI,LJ,LG,CL"),
        (2, "Switch Star", "*:TJ,LG,CL | *:HI,LJ,LG,CL"),
    ],
    17: [
        (1, "Red Coins", "*:TJ,LG,CL | *:HI,LJ,LG,CL"),
        (2, "Switch Star", "*:TJ,LG,CL | *:HI,LJ,LG,CL"),
    ],
    18: [
        (1, "Red Coins", "~M:TJ,LJ,BF,WK,LG ; ~W:BR,HI,LG"),
        (2, "Switch Star", "M:TJ,WK,LG"),
    ],
    19: [
        (1, "Red Coins", "~W:BR,HI,LG ; Y:TJ,FJ | ~W:BR,HI,LG ; ~M:TJ | ~W:BR,HI,LG ; ~L:BF"),
        (2, "Hidden Star", "*:TJ,GP,LG | *:HI,LJ,GP,LG"),
    ],
    20: [
        (1, "Red Coins", "L:BF,LG | *:HI,LJ,LG"),
        (2, "Switch Star", "W:BR,HI,LJ,LG"),
    ],
    21: [
        (1, "Slide Block", ""),
        (2, "Slide Under 21 Seconds", ""),
    ],
    22: [
        (1, "Red Coins", ""),
    ],
    23: [
        (1, "Red Coins", "M:TJ ; SW"),
    ],
    24: [
        (1, "Red Coins", "L:BF,LG ; SW"),
        (2, "Switch Star", "L:BF,LG ; SW"),
    ],
    25: [
        (1, "Red Coins", "W ; SW"),
        (2, "Hidden Star", "W:HI,GP ; SW"),
    ],
    26: [
        (1, "Red Coins", "M:TJ ; SW,CN"),
        (2, "Block Star", "W:BR,LJ,LG"),
    ],
    27: [
        (1, "5 Silver Stars", "MLW:TJ,BR | MLW:HI,LJ,BR && SILVER"),
    ],
    28: [
        (1, "5 Silver Stars", "*:TJ,GP | *:HI,LJ,GP && SILVER"),
    ],
    29: [
        (1, "Courtyard Boo Star", "MLW:BR ; S15"),
        (2, "Toad (Basement)", "S20"),
        (3, "Toad (Second Floor)", "S40"),
        (4, "Toad (Third Floor)", "S60"),
        (5, "Mirror Room Star", "L ; SW"),
        (6, "White Door Star (8 Glowing Rabbits)", "ALL"),
    ],
}
CASTLE_REGION = {1: "Castle", 2: "Basement", 3: "Second Floor", 4: "Third Floor", 5: "Second Floor", 6: "Basement"}
SILVER_COURSES = [c for c, l in STARS.items() if any("SILVER" in r for _, _, r in l)]
COIN_RULE = "*:TJ,GP,AT | *:HI,LJ,GP,AT"   # 100 coins in any course

# Courses whose lid-covered cannon is opened by a pink Bob-omb, and how to reach him.
CANNONS = {
    0: "", 1: "MLY | W:HI | W:LG", 2: "", 3: "L | *:LJ | *:BF | *:SF | MY:TJ | Y:FJ", 7: "", 9: "*:HI", 10: "MLY:TJ | L:BF | L:LG | MY:HI,LG | MY:LJ,LG | Y:HI,FJ | Y:LG,FJ | *:HI,LJ", 11: "",
    12: "*:HI", 14: "*:TJ,LG | *:HI,LJ,LG", 26: "M:TJ ; SW | M:LJ,LG",
}

# Which characters' hats are placed in which course (from the level data).
HATS = {
    0: [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 14, 18, 19, 20, 24, 25, 26],
    1: [1, 2, 3, 5, 6, 7, 8, 9, 10, 11, 12, 14, 18, 19, 24, 25],
    2: [1, 2, 3, 4, 6, 7, 8, 9, 10, 11, 12, 13, 14, 18, 19, 20, 25, 26],
}
# What Yoshi needs to reach a hat that is not just lying on the way: (character, course) -> rule
HAT_RULES = {
    (0, 6): "Y:FJ | Y:LJ | Y:HI", (1, 6): "Y:FJ | Y:LJ | Y:TJ", (2, 6): "Y:FJ | Y:LJ | Y:HI", (1, 7): "Y:FJ | Y:HI",
    (2, 7): "Y:FJ | Y:HI", (2, 10): "Y:HI | Y:LJ | Y:FJ", (2, 11): "Y:HI | Y:LJ | Y:LG | Y:FJ", (1, 12): "Y:HI | Y:LJ | Y:LG,FJ", (2, 12): "Y:HI | Y:LJ | Y:LG,FJ",
    (2, 13): "Y:TJ,FJ,LG | Y:TJ,LG,CL | Y:HI,LJ,LG,CL", (0, 14): "Y:TJ,LG | Y:HI,LJ,LG", (1, 14): "Y:TJ,LG | Y:HI,LJ,LG", (2, 14): "Y:TJ,LG | Y:HI,LJ,LG",
    (2, 18): "Y:TJ | Y:LJ | Y:FJ | Y:HI,LG", (2, 19): "Y:TJ | Y:LJ | Y:BF | Y:LG | Y:FJ", (0, 20): "Y:HI,LJ,LG", (2, 20): "Y:HI,LJ,LG", (0, 24): "Y:FJ | Y:LJ", (1, 24): "Y:FJ,HI,LG",
    (2, 26): "Y:LJ,LG ; CN",
}
# 1-Up blocks, in the same order as mod/src/blocks.h: (course, name, rule)
BLOCKS = [
    (3, "1-Up Block on the Far Ledge", "*:HI"), (3, "1-Up Block on the Slope", "*:HI"), (3, "1-Up Block in the Slide", "*:HI,LG | MLY:TJ | L:BF | M:WK | Y:FJ,LG"),
    (4, "1-Up Block on the Roof", "M:TJ,LG | M:WK,LG | L:BF"), (5, "1-Up Block above the Pit", "ML:TJ | L:BF | *:TJ,LG,CL | *:HI,LJ,LG,CL"), (5, "1-Up Block Past the Rolling Rocks", "M:WK,LJ | M:TJ | L:BF | *:LJ,HI | Y:FJ,HI"),
    (7, "1-Up Block Outside the Pyramid", ""), (9, "1-Up Block Near Moneybags", ""), (9, "1-Up Block in the Igloo", "*:HI"),
    (10, "1-Up Block in the Tunnel", "*:TJ,LG ; CN | *:HI,LJ,LG ; CN"), (10, "1-Up Block in Downtown", "*:TJ,LG ; CN | *:HI,LJ,LG ; CN"), (11, "1-Up Block on the Red Mushroom", "*:HI"),
    (12, "1-Up Block in the Windy Area", "*:HI"), (13, "1-Up Block Midway Up", "ML:TJ,LG | M:TJ,WK | L:BF,LG | Y:TJ,FJ,LG | *:TJ,LG,CL | *:HI,LJ,LG,CL"), (14, "1-Up Block Past the Maze", "*:TJ,LG | *:HI,LJ,LG"),
    (14, "1-Up Block Under the Triangles", "L | *:LJ | M:TJ | M:BF,LG | Y:FJ"), (14, "1-Up Block on the House", "*:TJ,LG | *:HI,LJ,LG"), (24, "1-Up Block on the High Platform", "*:HI"),
    (25, "1-Up Block in the Stream", "*:HI"), (26, "1-Up Block on the Clouds", "M:TJ ; SW,CN"), (15, "1-Up Block on the Tower", "L:BF | *:TJ,LG | *:HI,LJ"),
    (15, "1-Up Block near the Start", "L:BF | *:TJ,LG | *:HI,LJ"), (16, "1-Up Block Swaying Stairs", "*:TJ,LG,CL | *:HI,LJ,LG,CL"), (16, "1-Up Block near the Poles", "*:TJ,LG,CL | *:HI,LJ,LG,CL"),
]
# 1-Up Mushrooms, in the same order as mod/src/oneups.h (tools/reach/oneups.py makes both): (course, name, rule)
ONEUPS = [
    (0, "1-Up in the Field", ""),
    (0, "Hidden 1-Up on the Ledge", "Y:FJ | *:HI | L:LG | MY:LG,LJ"),
    (0, "Coin Ring 1-Up", ""),
    (1, "Hidden 1-Up 1", "MLY | W:HI | W:LG"),
    (1, "Hidden 1-Up 2", "L:BF,LG"),
    (1, "1-Up 3", "*:GP,HI"),
    (2, "1-Up 1", "*:TJ,LG,CL ; CN | *:HI,LJ,LG,CL ; CN"),
    (2, "Hidden 1-Up 2", "L:BF | *:HI,LG"),
    (3, "Hidden 1-Up 1", "MLY | W:HI | W:LJ"),
    (4, "Hidden 1-Up 1", "L:BF | ML:TJ | M:BF,WK | Y:LG,TJ | M:SF,WK"),
    (4, "1-Up 2", "L:BF | ML:LJ,TJ | M:LJ,WK | Y:LG,LJ,TJ"),
    (5, "Hidden 1-Up 1", "L:BF,LG | ML:LG,TJ | M:LG,WK | M:LJ,WK | M:TJ,WK"),
    (6, "1-Up 1", "L:BF | Y:FJ | M:LJ | LY:LG,LJ"),
    (6, "1-Up 2", "L:BF | Y:FJ | M:HI,LJ | MLY:LG,LJ"),
    (6, "1-Up 3", "L:BF | Y:FJ | M:LJ | LY:LG,LJ"),
    (6, "1-Up 4", "L:BF | *:HI,LJ,LG"),
    (6, "1-Up 5", "L:BF | *:HI,LJ,LG"),
    (6, "1-Up 6", "L:BF | Y:FJ | M:LJ | LY:LG,LJ"),
    (6, "Hidden 1-Up 7", "L:BF | Y:FJ | M:LJ | LY:LG,LJ"),
    (6, "Hidden 1-Up 8", "L:BF | Y:FJ,TJ | M:LJ,TJ | Y:BF,FJ,LG | M:BF,LG,LJ | M:BF,LJ,WK | Y:FJ,LG,SF | Y:HI,LG,LJ | ML:LG,LJ,SF | L:LG,LJ,TJ | M:LG,LJ,WK | M:LJ,SF,WK"),
    (6, "1-Up 9", "L:BF | Y:FJ,TJ | M:LJ,TJ | Y:BF,FJ,LG | M:BF,LG,LJ | M:BF,LJ,WK | Y:FJ,LG,SF | Y:HI,LG,LJ | ML:LG,LJ,SF | L:LG,LJ,TJ | M:LG,LJ,WK | M:LJ,SF,WK"),
    (7, "1-Up 1", ""),
    (7, "1-Up 2", ""),
    (7, "Hidden 1-Up 3", "Y:FJ | *:HI"),
    (7, "1-Up 4", "W:BF | Y:FJ | MLY:HI | M:WK | W:LG,SF | W:LG,TJ | W:LJ,SF | W:SF,TJ"),
    (7, "1-Up 5", "L:BF | ML:TJ | Y:FJ,LJ | Y:LJ,TJ | M:LJ,WK | MY:BF,LG,LJ | W:HI,LG,LJ | MLY:LG,LJ,SF"),
    (7, "Hidden 1-Up 6", "L | W:BF | Y:FJ | MY:HI | MWY:LJ | W:SF | M:WK | W:LG,TJ"),
    (8, "Hidden 1-Up 1", "*:HI,LG"),
    (9, "Hidden 1-Up 1", "*:HI"),
    (9, "1-Up 2", "*:HI | *:LG"),
    (10, "Hidden 1-Up 1", ""),
    (10, "1-Up 2", "L:BF | L:LG | MLY:TJ | M:WK | Y:BF,FJ | MY:BF,LG | MY:BF,LJ | Y:FJ,LG | Y:FJ,SF | W:HI,LJ | MY:LG,LJ | MY:LG,SF | MLY:LJ,SF"),
    (10, "1-Up 3", "L:BF | L:LG | MLY:TJ | M:WK | Y:BF,FJ | MY:BF,LG | MY:BF,LJ | Y:FJ,LG | Y:FJ,SF | W:HI,LJ | MY:LG,LJ | MY:LG,SF | MLY:LJ,SF"),
    (11, "1-Up 1", "MLY | W:HI | W:LG"),
    (11, "1-Up 2", "MLY | W:HI | W:LG"),
    (11, "1-Up 3", ""),
    (11, "1-Up 4", "L | Y:FJ | MWY:HI | MY:LG | MY:LJ | M:WK | W:LG,LJ"),
    (12, "1-Up 1", ""),
    (12, "Hidden 1-Up 2", ""),
    (12, "1-Up 3", "M:WK,HI,LG | L:BF,LG"),
    (14, "1-Up 1", "L:BF,LG,LJ | *:TJ,LG,CL | *:HI,LJ,LG,CL"),
    (14, "1-Up 2", "*:TJ,LG,CL | *:HI,LJ,LG,CL"),
    (14, "1-Up 3", "*:TJ,LG,CL | *:HI,LJ,LG,CL"),
    (14, "1-Up 4", "*:TJ,LG,CL | *:HI,LJ,LG,CL"),
    (14, "Hidden 1-Up 5", "*:TJ,LG,CL | *:HI,LJ,LG,CL"),
    (14, "1-Up 6", "*:TJ,LG,CL | *:HI,LJ,LG,CL"),
    (14, "Hidden 1-Up 7", "*:TJ,LG,CL | *:HI,LJ,LG,CL"),
    (22, "Hidden 1-Up 1", ""),
    (24, "1-Up 1", "*:HI | M:WK"),
    (24, "1-Up 2", ""),
    (24, "1-Up 3", "L:BF,TJ"),
    (26, "1-Up 1", "M:TJ ; SW,CN"),
    (26, "1-Up 2", "M:TJ ; SW,CN"),
    (26, "Hidden 1-Up 3", "L:BF | M:LG,LJ,TJ"),
    (15, "1-Up 1", "L:BF | *:HI,LG,LJ"),
    (15, "1-Up 2", "L:BF | *:HI,LG,LJ"),
    (15, "1-Up 3", "L:BF | *:HI,LG,LJ"),
    (15, "1-Up 4", "L:BF | *:HI,LG,LJ"),
    (16, "1-Up 1", "L:BF | Y:FJ | L:LG | *:LJ | ML:TJ | Y:LG,TJ"),
    (16, "1-Up 2", "*:TJ,LG,CL | *:HI,LJ,LG,CL"),
    (16, "1-Up 3", "*:TJ,LG,CL | *:HI,LJ,LG,CL"),
    (16, "Hidden 1-Up 4", "*:TJ,LG,CL | *:HI,LJ,LG,CL"),
    (17, "1-Up 1", "*:TJ,LG,CL | *:HI,LJ,LG,CL"),
    (17, "1-Up 2", "*:TJ,LG,CL | *:HI,LJ,LG,CL"),
    (17, "1-Up 3", "*:TJ,LG,CL | *:HI,LJ,LG,CL"),
    (17, "1-Up 4", "*:TJ,LG,CL | *:HI,LJ,LG,CL"),
    (17, "Hidden 1-Up 5", "*:TJ,LG,CL | *:HI,LJ,LG,CL"),
    (28, "1-Up 1", "*:TJ,LG,CL | *:HI,LJ,LG,CL"),
    (27, "1-Up 1", "*:TJ,LG,CL | *:HI,LJ,LG,CL"),
    (18, "1-Up 1", ""),
    (18, "1-Up 2", ""),
    (18, "1-Up 3", "Y:FJ | *:HI | *:LG | M:WK"),
    (18, "Hidden 1-Up 4", "*:HI,LG,LJ,CL"),
    (19, "1-Up 1", "L | Y:BF | Y:FJ | M:HI | MY:LG | MWY:LJ | Y:TJ | W:HI,LG"),
    (19, "1-Up 2", ""),
    (19, "1-Up 3", "L | Y:BF | Y:FJ | M:HI | MY:LG | MWY:LJ | Y:TJ | W:HI,LG"),
]
CHARACTERS = ["Mario", "Luigi", "Wario", "Yoshi"]
# token -> (bit in the mod's move mask, name, characters that have it)
MOVES = {
    "TJ": (0, "Triple Jump", "MLWY"), "LJ": (1, "Long Jump", "MLWY"), "BF": (2, "Backflip", "MLWY"), "SF": (3, "Side Flip", "MLWY"),
    "WK": (4, "Wall Kick", "M"), "DV": (5, "Dive", "MLW"), "GP": (6, "Ground Pound", "MLWY"), "PU": (7, "Punch", "MLW"),
    "KK": (8, "Kick", "MLWY"), "CL": (9, "Climb", "MLWY"), "LG": (10, "Ledge Grab", "MLWY"), "FJ": (11, "Flutter Jump", "Y"), "TG": (12, "Tongue", "Y"),
}
MOVE_GROUPS = {"HI": ("TJ", "BF", "SF"), "AT": ("PU", "DV", "KK", "TG"),
               "BR": ("GP", "PU", "KK"), "HT": ("PU", "DV", "KK")}
# Rec Room minigames, bit = rabbit * 4 + character. Item names say who deals them.
MINIGAMES = [f"{CHARACTERS[i % 4]}'s Minigame Key {i // 4 + 1}" for i in range(28)]
