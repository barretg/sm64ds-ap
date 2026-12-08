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

# course -> [(star bit, name, rule)]. Rule syntax is documented in rules.py. Rules are deliberately
# conservative: they describe an intended, comfortable route, never a trick.
STARS = {
    0: [(1, "Big Bob-omb on the Summit", "Y:TG | MLW:PU"), (2, "Footrace with Koopa the Quick", ""), (3, "5 Silver Stars!", "*:HI,GP ; SILVER"),
        (4, "Big Bob-omb's Revenge", "M:PU"), (5, "Mario Wings to the Sky", "M:TJ ; SW,CN"), (6, "Find the 8 Red Coins", "*:HI"),
        (7, "Behind Chain-Chomp's Gate", "*:GP")],
    1: [(1, "Chip off Whomp's Block", "*:GP"), (2, "To the Top of the Fortress", "*:GP,HI"), (3, "Shoot into the Wild Blue", "CN"),
        (4, "Red Coins on the Floating Isle", "*:HI"), (5, "Fall onto the Caged Island", "*:HI,CL,GP"), (6, "Blast Away the Wall", "CN"),
        (7, "Switch Star of the Fortress", "*:HI,LJ,GP")],
    2: [(1, "Plunder in the Sunken Ship", ""), (2, "Can the Eel Come out to Play?", ""), (3, "Treasure in the Ocean Cave", ""),
        (4, "Blast to the Stone Pillar", "*:CL ; CN"), (5, "Red Coins on the Ship Afloat", "*:HI"), (6, "Switch Star of the Bay", "*:HI,GP"),
        (7, "Through the Jet Stream", "W ; SW")],
    3: [(1, "Slip Slidin' Away", ""), (2, "Li'l Penguin Lost", "MLW:PU | Y:TG"), (3, "Big Penguin Race", ""),
        (4, "Frosty Slide for 8 Red Coins", "*:HI"), (5, "Snowman's Lost His Head", "*:HI"), (6, "Mario's Super Wall Kick", "M:WK,HI"),
        (7, "Switch Star of Cool, Cool Mountain", "*:HI,GP")],
    4: [(1, "Go on a Ghost Hunt", "*:GP"), (2, "Ride Big Boo's Merry-Go-Round", "*:GP"), (3, "Secret of the Haunted Books", "*:HI,AT"),
        (4, "Seek the 8 Red Coins", "*:HI"), (5, "Big Boo's Balcony", "M:WK,LG,GP,LJ | L:BF,LG,GP"), (6, "Eye to Eye in the Secret Room", "L:BF,LG ; SW"),
        (7, "Switch Star in the Basement", "*:HI,GP")],
    5: [(1, "Swimming Beast in the Cavern", "*:GP"), (2, "Elevate for 8 Red Coins", "*:HI,CL"), (3, "Metal-Head Wario Can Move", "W:LJ ; SW"),
        (4, "Navigating the Toxic Maze", "*:HI"), (5, "A-Maze-ing Emergency Exit", "*:TJ,CL"), (6, "Watch for Rolling Rocks", "M:WK | L:BF"),
        (7, "Underground Switch Star", "*:HI,GP")],
    6: [(1, "Boil the Big Bully", "*:AT"), (2, "Bully the Bullies", "*:AT"), (3, "8-Coin Puzzle with 15 Pieces", ""), (4, "Red-Hot Log Rolling", "*:HI"),
        (5, "Hot-Foot-It into the Volcano", "*:CL"), (6, "Inside the Volcano", "*:CL,HI"), (7, "Flaming Silver Stars", "*:HI,LJ ; SILVER")],
    7: [(1, "In the Talons of the Big Bird", "*:HI,AT"), (2, "Shining Atop the Pyramid", "*:HI"), (3, "Inside the Ancient Pyramid", "*:HI,CL"),
        (4, "Stand Tall on the Four Pillars", "M:TJ,GP ; SW,CN"), (5, "Tox Box Switch Star", "*:HI,GP"), (6, "Pyramid Puzzle", "*:HI,CL ; SILVER"),
        (7, "Free Flying for 8 Red Coins", "M:TJ ; SW,CN")],
    8: [(1, "Board Bowser's Sub", "*:HI"), (2, "Chests in the Current", ""), (3, "Pole-Jumping for Red Coins", "*:CL,HI ; FS"),
        (4, "Through the Jet Stream", "W ; SW"), (5, "Koopa Surfin' Switch Star", "*:HI,GP"), (6, "Inside the Cage", "L:HI ; SW"), (7, "The Manta Ray's Reward", "")],
    9: [(1, "Snowman's Big Head", "*:HI"), (2, "Chill with the Bully", "*:AT"), (3, "Yoshi's Ice Sculpture", "Y:TG,HI ; SW"), (4, "Whirl from the Freezing Pond", "*:HI"),
        (5, "Snowman's Silver Star", "*:HI,LJ ; SILVER"), (6, "Into the Igloo", "L:HI ; SW"), (7, "Red Coins in the House", "*:HI")],
    10: [(1, "Shocking Arrow Lifts!", "*:HI"), (2, "Top o' the Town", "*:HI"), (3, "5 Secrets in the Shallows & Sky", "*:HI,GP"), (4, "Express Elevator--Hurry Up!", "*:HI"),
         (5, "Go to Town for the Red Coins", "*:HI,LG ; CN"), (6, "Quick Race Through Downtown!", "L:HI,LG ; SW,CN"), (7, "Soaked Silver Stars", "*:HI,GP ; SILVER")],
    11: [(1, "Scale the Mountain", "*:HI,LJ"), (2, "Mystery of the Monkey Cage", "MLW:HI,LJ,PU"), (3, "Scary 'Shrooms, Red Coins", "*:HI"), (4, "Mysterious Mountainside", "*:HI,LJ"),
         (5, "Blast to the Lonely Mushroom", "CN"), (6, "5 Secrets of the Mountain", "*:HI,LJ"), (7, "Breathtaking View from the Bridge", "*:HI,LJ")],
    12: [(1, "Pluck the Piranha Flower", "*:HI,AT"), (2, "The Tip Top of the Huge Island", "*:HI"), (3, "Rematch with Koopa the Quick", "*:HI"), (4, "Klepto the Condor", "*:HI,AT"),
         (5, "Wiggler's Red Coins", "M:WK,HI | L:BF"), (6, "Make Wiggler Squirm", "*:GP,HI"), (7, "Switch Star on the Island", "*:HI,GP")],
    13: [(1, "Luigi in the Cage", "L:HI,LG,GP ; SW"), (2, "The Pendulum Switch Star", "*:HI,LG,GP"), (3, "Get a Hand", "*:HI,LG"), (4, "Stomp on the Thwomp", "*:HI,LG,CL"),
         (5, "Timed Jumps on Moving Bars", "*:HI,LG,CL"), (6, "Stop Time for Red Coins", "*:HI"), (7, "Tick Tock Silver Stars", "*:HI,LG,CL ; SILVER")],
    14: [(1, "Cruiser Crossing the Rainbow", "*:HI,LG"), (2, "The Big House in the Sky", "*:HI,LG"), (3, "Coins Amassed in a Maze", "M:WK,HI | L:BF,LJ"), (4, "Swingin' in the Breeze", "*:HI,LG"),
         (5, "Tricky Triangles!", "*:HI,LG"), (6, "Somewhere over the Rainbow", "*:HI,LG ; CN"), (7, "Switch Star of the Manor", "*:HI,LG,GP")],
    15: [(1, "Red Coins", "*:HI"), (2, "Switch Star", "*:HI,GP")],
    16: [(1, "Red Coins", "*:HI,CL,LG"), (2, "Switch Star", "*:HI,CL,LG,GP")],
    17: [(1, "Red Coins", "*:HI,CL,LG"), (2, "Switch Star", "*:HI,CL,LG,GP")],
    18: [(1, "Red Coins", "Y:TG,HI"), (2, "Switch Star", "Y:TG,HI,GP")],
    19: [(1, "Red Coins", "*:HI,GP"), (2, "Hidden Star", "*:HI,GP,LG")],
    20: [(1, "Red Coins", "*:HI"), (2, "Switch Star", "*:HI,GP")],
    21: [(1, "Slide Block", ""), (2, "Slide Under 21 Seconds", "")],
    22: [(1, "Red Coins", "")],
    23: [(1, "Red Coins", "M:TJ ; SW")],
    24: [(1, "Red Coins", "L:HI,GP ; SW"), (2, "Switch Star", "L:HI,GP ; SW")],
    25: [(1, "Red Coins", "W:HI,GP ; SW"), (2, "Hidden Star", "W:HI,GP ; SW")],
    26: [(1, "Red Coins", "M:TJ,GP ; SW,CN"), (2, "Block Star", "M:TJ,GP ; SW,CN")],
    27: [(1, "5 Silver Stars", "*:HI,GP ; SILVER")],
    28: [(1, "5 Silver Stars", "*:HI,GP ; SILVER")],
    29: [(1, "Courtyard Boo Star", "*:GP ; S15"), (2, "Toad (Basement)", "S20"), (3, "Toad (Second Floor)", "S40"), (4, "Toad (Third Floor)", "S60"),
         (5, "Mirror Room Star", "L ; SW"), (6, "White Door Star (8 Glowing Rabbits)", "ALL")],
}
CASTLE_REGION = {1: "Castle", 2: "Basement", 3: "Second Floor", 4: "Third Floor", 5: "Second Floor", 6: "Basement"}
SILVER_COURSES = [c for c, l in STARS.items() if any("SILVER" in r for _, _, r in l)]
COIN_RULE = "*:HI,GP,AT"   # 100 coins in any course

# Courses whose lid-covered cannon is opened by a pink Bob-omb, and how to reach him.
CANNONS = {0: "", 1: "", 2: "", 3: "", 7: "", 9: "*:HI", 10: "*:HI,LG", 11: "", 12: "*:HI", 14: "*:HI,LG", 26: ""}

# Which characters' hats are placed in which course (from the level data).
HATS = {
    0: [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 14, 18, 19, 20, 24, 25, 26],
    1: [1, 2, 3, 5, 6, 7, 8, 9, 10, 11, 12, 14, 18, 19, 24, 25],
    2: [1, 2, 3, 4, 6, 7, 8, 9, 10, 11, 12, 13, 14, 18, 19, 20, 25, 26],
}
# 1-Up blocks, in the same order as mod/src/blocks.h: (course, name, rule)
BLOCKS = [
    (3, "1-Up Block on the Far Ledge", "*:HI"), (3, "1-Up Block on the Slope", "*:HI"), (3, "1-Up Block in the Slide", ""),
    (4, "1-Up Block on the Roof", "M:WK,LG,LJ | L:BF,LG"), (5, "1-Up Block above the Pit", "*:TJ,CL"), (5, "1-Up Block Past the Rolling Rocks", "*:HI"),
    (7, "1-Up Block Outside the Pyramid", "*:HI"), (9, "1-Up Block Near Moneybags", "*:HI"), (9, "1-Up Block in the Igloo", "*:HI"),
    (10, "1-Up Block in the Tunnel", "*:HI ; CN"), (10, "1-Up Block in Downtown", "*:HI,LG ; CN"), (11, "1-Up Block on the Red Mushroom", "*:HI,LJ"),
    (12, "1-Up Block in the Windy Area", "*:HI"), (13, "1-Up Block Midway Up", "*:HI,LG,CL"), (14, "1-Up Block Past the Maze", "*:HI,LG"),
    (14, "1-Up Block Under the Triangles", "*:HI,LG"), (14, "1-Up Block on the House", "*:HI,LG"), (24, "1-Up Block on the High Platform", "L:HI,GP ; SW"),
    (25, "1-Up Block in the Stream", "*:HI"), (26, "1-Up Block on the Clouds", "M:TJ,GP ; SW,CN"), (15, "1-Up Block on the Tower", "*:HI"),
    (15, "1-Up Block near the Start", "*:HI"), (16, "1-Up Block Swaying Stairs", "*:HI,CL,LG"), (16, "1-Up Block near the Poles", "*:HI,CL,LG"),
]
CHARACTERS = ["Mario", "Luigi", "Wario", "Yoshi"]
# token -> (bit in the mod's move mask, name, characters that have it)
MOVES = {
    "TJ": (0, "Triple Jump", "MLWY"), "LJ": (1, "Long Jump", "MLWY"), "BF": (2, "Backflip", "MLWY"), "SF": (3, "Side Flip", "MLWY"),
    "WK": (4, "Wall Kick", "M"), "DV": (5, "Dive", "MLW"), "GP": (6, "Ground Pound", "MLWY"), "PU": (7, "Punch", "MLW"),
    "KK": (8, "Kick", "MLWY"), "CL": (9, "Climb", "MLWY"), "LG": (10, "Ledge Grab", "MLWY"), "FJ": (11, "Flutter Jump", "Y"), "TG": (12, "Tongue", "Y"),
}
MOVE_GROUPS = {"HI": ("TJ", "BF", "SF"), "AT": ("PU", "DV", "KK", "TG")}
# Rec Room minigames, bit = rabbit * 4 + character. Item names say who deals them.
MINIGAMES = [f"{CHARACTERS[i % 4]}'s Minigame Key {i // 4 + 1}" for i in range(28)]
