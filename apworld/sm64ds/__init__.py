import logging
from collections.abc import Iterator
from typing import Any, TextIO

from BaseClasses import Item, ItemClassification as IC, Location, LocationProgressType, Region, Tutorial
from worlds.AutoWorld import WebWorld, World
from worlds.LauncherComponents import Component, Type, components, launch as launch_component

from .data_tables import (BLOCKS, CANNONS, CASTLE_REGION, CHARACTERS, COIN_RULE, COURSES, HATS, MINIGAMES, MOVES, ONEUPS, SILVER_COURSES, STARS)
from .options import SM64DSOptions, option_groups
from .rules import LETTERS, Logic
from .settings import SM64DSSettings

GAME = "Super Mario 64 DS"
BASE = 6405000
# Location offsets; these match the LOC_* constants in mod/src/ap.cpp.
KEY, SWITCH, CANNON, RABBIT, SILVER, BLOCK, ONEUP = 300, 310, 320, 400, 500, 800, 850


# Entrances and areas, named by the sublevel an entrance normally loads -> course number (same pools as Super Mario 64's world)
PAINTINGS = {6: 0, 7: 1, 8: 2, 10: 3, 12: 4, 13: 5, 14: 6, 16: 7, 18: 8, 19: 9, 21: 10, 22: 11, 24: 12, 25: 12, 27: 13, 28: 14}
SECRETS = {29: 21, 30: 22, 31: 23, 32: 24, 33: 25, 34: 26, 35: 15, 37: 16, 42: 28, 43: 27, 44: 18, 46: 19, 48: 20}
AREAS = {**PAINTINGS, **SECRETS}
THI_PIPES = "ML:TJ | L:BF | M:BF,LG | Y:TJ,LJ | Y:TJ,FJ | Y:LG,FJ"
INSIDE = {33: 5, 46: 4, 37: 8}         # entrance -> course it is in (the Fire Sea hole opens after Dire, Dire Docks' first star)


def entrance_name(sub: int) -> str:
    return {24: "Tiny-Huge Island (Huge)", 25: "Tiny-Huge Island (Tiny)"}.get(sub) or COURSES[AREAS[sub]][1]


def launch_client(*args: str) -> None:
    from .client import launch
    launch_component(launch, name="SM64DSClient", args=args)


components.append(Component("Super Mario 64 DS Client", func=launch_client, component_type=Type.CLIENT,
                            game_name=GAME, supports_uri=True, description="Connect and launch the SM64DS PC port."))


class SM64DSItem(Item):
    game = GAME


class SM64DSLocation(Location):
    game = GAME


def star_location(course: int, name: str) -> str:
    return f"{COURSES[course][0]}: {name}"


ITEMS: dict[str, tuple[int, IC]] = {
    "Power Star": (0, IC.progression_deprioritized_skip_balancing), "Progressive Castle Key": (1, IC.progression),
    "Basement Key": (2, IC.progression), "Second Floor Key": (3, IC.progression), "? Switch": (4, IC.progression),
    "1-Up Mushroom": (5, IC.filler),
    **{c: (10 + i, IC.progression) for i, c in enumerate(CHARACTERS)},
    **{f"{CHARACTERS[c]}'s Hat": (20 + c, IC.progression) for c in HATS},
    **{f"{CHARACTERS[c]}'s Hat ({COURSES[l][0]})": (30 + 30 * c + l, IC.progression) for c in HATS for l in HATS[c]},
    **{f"{CHARACTERS[c]} {n}": (130 + 16 * c + b, IC.progression) for b, n, who in MOVES.values() for c in range(4) if LETTERS[c] in who},
    **{f"Cannon Unlock ({COURSES[c][0]})": (200 + c, IC.progression) for c in CANNONS},
    **{f"Silver Star ({COURSES[c][0]})": (240 + c, IC.progression_skip_balancing) for c in SILVER_COURSES},
    **{n: (300 + i, IC.filler) for i, n in enumerate(MINIGAMES)},
}
BOSS_KEYS = {  # key kind -> (course, name, rule)
    0: (15, "BitDW: Bowser's Key", "M:PU,TJ | M:PU,HI,LJ"), 1: (16, "BitFS: Bowser's Key", "M:PU,TJ,CL,LG | M:PU,HI,LJ,CL,LG"), 2: (18, "Goomboss: Mario's Key", "Y:TG,HI,LG | Y:TG,TJ,FJ"),
    3: (19, "Big Boo: Luigi's Key", "MLW:BR,TJ,LG | MLW:BR,HI,LJ,LG"), 4: (20, "Chilly: Wario's Key", "L:BF,LG,HT | *:HI,LJ,LG,HT"),
}
LOCATIONS: dict[str, int] = {
    **{star_location(c, n): c * 8 + b for c, l in STARS.items() for b, n, _ in l},
    **{star_location(c, "100 Coins"): c * 8 for c in range(15)},
    **{n: KEY + k for k, (_, n, _) in BOSS_KEYS.items()}, "Switch: ? Switch": SWITCH,
    **{star_location(c, "Bob-omb Buddy"): CANNON + c for c in CANNONS},
    **{f"Castle: {n} Rabbit": RABBIT + i for i, n in enumerate(MINIGAMES)},
    **{star_location(c, f"Silver Star {i + 1}"): SILVER + c * 8 + i for c in SILVER_COURSES for i in range(5)},
    **{star_location(c, n): BLOCK + i for i, (c, n, _) in enumerate(BLOCKS)},
    **{star_location(c, n): ONEUP + i for i, (c, n, _) in enumerate(ONEUPS)},
}


class SM64DSWeb(WebWorld):
    theme = "partyTime"
    option_groups = option_groups
    tutorials = [Tutorial("Setup Guide", "How to play Super Mario 64 DS in Archipelago.", "English", "setup_en.md", "setup/en", ["sm64ds-ap"])]


class SM64DSWorld(World):
    """Super Mario 64 DS: four heroes, 150 stars, and a castle full of doors that only open for the right one.
    Played on the native PC port."""
    game = GAME
    web = SM64DSWeb()
    options_dataclass = SM64DSOptions
    options: SM64DSOptions
    settings: SM64DSSettings
    item_name_to_id = {n: BASE + i for n, (i, _) in ITEMS.items()}
    location_name_to_id = {n: BASE + i for n, i in LOCATIONS.items()}
    item_name_groups = {"Characters": set(CHARACTERS), "Moves": {n for n, (i, _) in ITEMS.items() if 130 <= i < 200},
                        "Hats": {n for n in ITEMS if "'s Hat" in n}, "Minigame Keys": set(MINIGAMES)}
    origin_region_name = "Castle"

    def generate_early(self) -> None:
        o, start = self.options, self.options.starting_character.value
        self.push(CHARACTERS[start])
        self.start_moves: set[str] = set()
        if o.randomize_moves:
            who = LETTERS[start]
            mine = [t for t, (_, _, w) in MOVES.items() if who in w]
            picks = [self.random.choice(("TJ", "BF", "SF")), "TG" if who == "Y" else "PU"]
            rest = [t for t in mine if t not in picks]
            self.random.shuffle(rest)
            picks = (picks + rest)[:o.starting_moves.value]
            self.start_moves = {f"{CHARACTERS[start]} {MOVES[t][1]}" for t in picks}
            for name in sorted(self.start_moves):
                self.push(name)
        self.logic = Logic(self)
        self.entrances = {e: e for e in (*PAINTINGS, *SECRETS)}        # entrance -> destination, both as first sublevels
        if o.area_rando:
            open_checks = {d: self.count_open(c) for d, c in PAINTINGS.items() if c != 12}
            good = [d for d, n in open_checks.items() if n >= min(3, sorted(open_checks.values())[-4])]
            pools = {1: [PAINTINGS], 2: [PAINTINGS, SECRETS], 3: [{**PAINTINGS, **SECRETS}]}[o.area_rando.value]
            while True:
                for pool in pools:
                    targets = list(pool)
                    self.random.shuffle(targets)
                    self.entrances.update(zip(pool, targets))
                # The first two entrances must lead to courses with something to do with the starting moves.
                for e, d in zip((6, 7), self.random.sample(good, min(2, len(good)))):
                    i = next(k for k, v in self.entrances.items() if v == d)
                    self.entrances[i], self.entrances[e] = self.entrances[e], d
                if self.all_connected():
                    break
        first = AREAS[self.entrances[6]]
        if self.count_open(first) < 2 and not o.one_up_mushrooms:
            logging.warning(f"{self.player_name}: almost nothing is reachable at the start with these options, so 1-Up Mushroom Checks was turned on.")
            o.one_up_mushrooms.value = 1
        if o.randomize_moves and o.starting_moves < 2:
            # A cramped start: put a star for the one-star doors within reach, and a high jump if there is room.
            early = self.multiworld.local_early_items[self.player]
            early["Power Star"] = 1
            if not self.start_moves and self.count_open(first) > 2:
                early[f"{CHARACTERS[start]} {MOVES[self.random.choice(('TJ', 'BF', 'SF'))][1]}"] = 1
        self.plan_pool()

    def all_connected(self) -> bool:
        """Three entrances need another course first; none of them may end up (directly or in a circle) holding that course."""
        seen: set[int] = set()
        while new := {AREAS[d] for e, d in self.entrances.items() if INSIDE.get(e, 0) in seen or e not in INSIDE} - seen:
            seen |= new
        return seen == set(AREAS.values())

    def count_open(self, course: int) -> int:
        return sum(self.logic.test(self.multiworld.state, rule, c) for _, _, rule, c in self.checks() if c == course)

    def checks(self) -> Iterator[tuple[str, str, str, int]]:
        """Every location these options create: (name, region, rule, course)"""
        o = self.options
        for c, stars in STARS.items():
            for bit, name, rule in stars:
                yield star_location(c, name), CASTLE_REGION[bit] if c == 29 else COURSES[c][1], rule, c
            if c < 15 and o.coin_stars:
                yield star_location(c, "100 Coins"), COURSES[c][1], COIN_RULE, c
        for c, name, rule in BOSS_KEYS.values():
            yield name, COURSES[c][1], rule, c
        yield "Switch: ? Switch", COURSES[23][1], "", 23
        for on, table in ((o.buddy_checks, [(c, "Bob-omb Buddy", r) for c, r in CANNONS.items()]), (o.one_up_blocks, BLOCKS), (o.one_up_mushrooms, ONEUPS)):
            for c, name, rule in table if on else ():
                yield star_location(c, name), COURSES[c][1], rule, c
        for c in SILVER_COURSES if o.silver_star_sanity else ():
            rule = next(r for _, _, r in STARS[c] if "SILVER" in r).removesuffix("SILVER").removesuffix(" && ")
            for i in range(5):
                yield star_location(c, f"Silver Star {i + 1}"), COURSES[c][1], rule, c

    def push(self, name: str) -> None:
        self.multiworld.push_precollected(self.create_item(name))

    def plan_pool(self) -> None:
        """Decide the pool up front: star door costs are a percentage of the stars that really fit."""
        o, start = self.options, self.options.starting_character.value
        pool = ["? Switch"] + [c for i, c in enumerate(CHARACTERS) if i != start]
        pool += ["Progressive Castle Key"] * 2 if o.progressive_keys else ["Basement Key", "Second Floor Key"]
        if o.randomize_moves:
            pool += [n for n in ITEMS if 130 <= ITEMS[n][0] < 200 and n not in self.start_moves]
        if o.character_hats == "global":
            pool += [f"{CHARACTERS[c]}'s Hat" for c in HATS]
        elif o.character_hats == "per_level":
            pool += [f"{CHARACTERS[c]}'s Hat ({COURSES[l][0]})" for c in HATS for l in HATS[c]]
        if o.buddy_checks:
            pool += [f"Cannon Unlock ({COURSES[c][0]})" for c in CANNONS]
        if o.silver_star_sanity:
            pool += [f"Silver Star ({COURSES[c][0]})" for c in SILVER_COURSES for _ in range(5)]
        count = sum(1 for _ in self.checks())
        # The white door star is excluded, so one slot must be left for filler (rabbits bring their own keys).
        room = count - len(pool) - 1
        stars = min(o.amount_of_stars.value, room)
        self.dropped_toads = [b for b, n in ((2, 20), (3, 40), (4, 60)) if n > stars - 3]  # keep a few spare
        stars = min(stars, room - len(self.dropped_toads))
        self.pool = pool + ["Power Star"] * stars
        self.filler = count - len(self.dropped_toads) - len(self.pool)
        if o.minigame_keys:
            self.pool += MINIGAMES
        self.gates = [min(stars * x.value // 100, 120) for x in (o.first_door, o.basement_door, o.third_floor_door, o.final_door)]

    def create_item(self, name: str) -> SM64DSItem:
        i, c = ITEMS[name]
        return SM64DSItem(name, c, BASE + i, self.player)

    def get_filler_item_name(self) -> str:
        return "1-Up Mushroom"

    def create_items(self) -> None:
        self.multiworld.itempool += [self.create_item(n) for n in self.pool] + [self.create_filler() for _ in range(self.filler)]

    def create_regions(self) -> None:
        o, p = self.options, self.player
        castle_areas = ["Castle", "Basement", "Second Floor", "Third Floor"]
        self.multiworld.regions += [Region(n, p, self.multiworld) for n in castle_areas + [n for c, (_, n) in COURSES.items() if c != 29]]
        g = self.gates
        doors = {  # course -> (from, rule evaluated with castle rules)
            0: ("Castle", ""), 1: ("Castle", "S1"), 2: ("Castle", "S3"), 3: ("Castle", "S3"), 4: ("Castle", "MLW:BR ; S15"), 21: ("Castle", "S1"),
            22: ("Castle", "*:HI ; S3"), 18: ("Castle", "S8"), 15: ("Castle", f"M ; S{g[0]}"), 23: ("Castle", "S14"),
            27: ("Castle", "ALL"), 28: ("Castle", "ALL"), 5: ("Basement", ""), 6: ("Basement", ""), 7: ("Basement", ""), 8: ("Basement", f"M ; S{g[1]}"),
            16: ("Basement", f"M ; S{g[1]} ; FD"), 24: ("Basement", "*:GP"), 25: (COURSES[5][1], "WY:TJ | M:BF | M:SF | M:LJ,LG | L:BF | L:LG"), 19: (COURSES[4][1], "M:WK,LG | L:BF,LG"),
            9: ("Second Floor", ""), 10: ("Second Floor", ""), 11: ("Second Floor", ""), 12: ("Second Floor", ""), 20: ("Second Floor", "L ; SW"),
            13: ("Third Floor", "*:HI"), 14: ("Third Floor", "*:HI"), 26: ("Third Floor", "*:HI"), 17: ("Third Floor", f"M ; S{g[3]}"),
        }
        for a, b, n in (("Castle", "Basement", 1), ("Castle", "Second Floor", 2)):
            one = f"{b} Key"
            self.region(a).connect(self.region(b), b, lambda s, n=n, one=one: s.has("Progressive Castle Key", p, n) or s.has(one, p))
        self.region("Second Floor").connect(self.region("Third Floor"), "Third Floor", self.logic.rule(f"M ; S{g[2]}", 29))
        for c, (src, rule) in doors.items():
            parts = rule.replace(" ; FD", "")
            test = self.logic.rule(parts, 29)
            if "FD" in rule:
                rule_fn = lambda s, t=test: t(s) and s.has("Docks Sub Boarded", p)
            else:
                rule_fn = test
            door = rule_fn
            for sub in [k for k, v in AREAS.items() if v == c] or [0]:
                rule_fn = door
                area, name = (COURSES[AREAS[self.entrances[sub]]][1], entrance_name(sub)) if sub else (COURSES[c][1],) * 2
                if self.entrances.get(sub) == 24:      # the pipes out of the huge island need moves; out of the tiny one they do not
                    rule_fn = lambda s, t=rule_fn: t(s) and self.logic.test(s, THI_PIPES, 12)
                e = self.region(src).connect(self.region(area), f"{name} Entrance", rule_fn)
            if "ALL" in rule:
                for r in ("Basement", "Second Floor"):
                    self.multiworld.register_indirect_condition(self.region(r), e)

        dropped = {star_location(29, n) for b, n, _ in STARS[29] if b in self.dropped_toads}
        for name, region, rule, c in self.checks():
            if name not in dropped:
                self.add(name, region, rule, c)
        self.multiworld.get_location(star_location(29, STARS[29][5][1]), p).progress_type = LocationProgressType.EXCLUDED
        if o.minigame_keys:
            for i, n in enumerate(MINIGAMES):
                self.add(f"Castle: {n} Rabbit", "Basement", LETTERS[i % 4], 29).progress_type = LocationProgressType.EXCLUDED
        self.event("Docks Sub Boarded", COURSES[8][1], STARS[8][0][2], 8)
        self.event("Fire Sea Beaten", COURSES[16][1], BOSS_KEYS[1][2], 16)
        self.event("Victory", COURSES[17][1], "M:PU,TJ,CL,LG | M:PU,HI,LJ,CL,LG", 17)
        self.multiworld.completion_condition[p] = lambda s: s.has("Victory", p)

    def region(self, name: str) -> Region:
        return self.multiworld.get_region(name, self.player)

    def add(self, name: str, region: str, rule: str, course: int) -> SM64DSLocation:
        r = self.region(region)
        loc = SM64DSLocation(self.player, name, self.location_name_to_id[name], r)
        loc.access_rule = self.logic.rule(rule, course)
        r.locations.append(loc)
        return loc

    def event(self, name: str, region: str, rule: str, course: int) -> None:
        r = self.region(region)
        loc = SM64DSLocation(self.player, name, None, r)
        loc.access_rule = self.logic.rule(rule, course)
        loc.place_locked_item(SM64DSItem(name, IC.progression, None, self.player))
        r.locations.append(loc)

    def fill_slot_data(self) -> dict[str, Any]:
        return {"version": 1, "gates": self.gates, "start": self.options.starting_character.value, "AreaRando": self.entrances,
                **self.options.as_dict("randomize_moves", "character_hats", "silver_star_sanity", "minigame_keys", "buddy_checks", "area_rando", "death_link")}

    def write_spoiler_header(self, spoiler_handle: TextIO) -> None:
        if self.options.area_rando:
            spoiler_handle.write("\nEntrances:\n" + "".join(f"    {entrance_name(e)} -> {entrance_name(d)}\n" for e, d in self.entrances.items()))

    def extend_hint_information(self, hint_data: dict[int, dict[int, str]]) -> None:
        if self.options.area_rando:
            ways: dict[int, str] = {}
            for e, d in self.entrances.items():
                ways[AREAS[d]] = f"{ways[AREAS[d]]} or {entrance_name(e)}" if AREAS[d] in ways else entrance_name(e)
            hint_data[self.player] = {l.address: w for c, w in ways.items() for l in self.region(COURSES[c][1]).locations if l.address}
