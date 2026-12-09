"""Rule strings used in data_tables.py.

    rule   := clause { " && " clause }       every clause is needed
    clause := option { " | " option }        any option is enough
    option := part { " ; " part }            every part is needed
    part   := WHO [":" moves]                one character from WHO ("MLWY" letters, "*" = anyone) playable
                                             in this course who can do ALL the comma-separated moves
            | "~" WHO [":" moves]            the same, but as a hat worn by Yoshi: for stars that need two
                                             characters in one visit
            | globals                        comma-separated: SW (? Switch), CN (this course's cannon),
                                             SILVER, FS (Fire Sea beaten), ALL, S<n> (n Power Stars)
"""
from .data_tables import CANNONS, CHARACTERS, COURSES, HATS, HAT_RULES, MOVES, MOVE_GROUPS

LETTERS = "MLWY"


class Logic:
    def __init__(self, world):
        self.w, self.p = world, world.player
        self.moves = bool(world.options.randomize_moves)
        self.hats = world.options.character_hats.value

    def plays(self, state, char: int, course: int, hat_only: bool = False) -> bool:
        """Can this character be used in this course, directly or through a hat worn by Yoshi?"""
        if not hat_only and state.has(CHARACTERS[char], self.p):
            return True
        if char == 3 or course not in HATS[char] or not state.has("Yoshi", self.p):
            return False
        if not self.test(state, HAT_RULES.get((char, course), ""), course):
            return False
        if self.hats == 0:
            return True
        name = f"{CHARACTERS[char]}'s Hat"
        return state.has(name if self.hats == 1 else f"{name} ({COURSES[course][0]})", self.p)

    def can(self, state, char: int, token: str) -> bool:
        if token in MOVE_GROUPS:
            return any(self.can(state, char, t) for t in MOVE_GROUPS[token])
        _, name, who = MOVES[token]
        return LETTERS[char] in who and (not self.moves or state.has(f"{CHARACTERS[char]} {name}", self.p))

    def glob(self, state, token: str, course: int) -> bool:
        s = state
        if token == "SW":
            return s.has("? Switch", self.p)
        if token == "CN":
            if self.w.options.buddy_checks:
                return s.has(f"Cannon Unlock ({COURSES[course][0]})", self.p)
            return self.test(s, CANNONS[course], course)
        if token == "SILVER":
            return not self.w.options.silver_star_sanity or s.has(f"Silver Star ({COURSES[course][0]})", self.p, 5)
        if token == "FS":
            return s.has("Fire Sea Beaten", self.p)
        if token == "ALL":
            return s.has_all((*CHARACTERS, "? Switch"), self.p) and s.can_reach_region("Basement", self.p) \
                and s.can_reach_region("Second Floor", self.p) and self.test(s, "*:HI,GP,AT", course)
        return s.has("Power Star", self.p, int(token[1:]))

    def test(self, state, rule: str, course: int) -> bool:
        return not rule or all(any(all(self.part(state, p, course) for p in o.split(" ; ")) for o in c.split(" | "))
                               for c in rule.split(" && "))

    def part(self, state, part: str, course: int) -> bool:
        hat_only = part[0] == "~"
        who, _, moves = part.lstrip("~").partition(":")
        if who != "*" and set(who) - set(LETTERS):
            return all(self.glob(state, t, course) for t in part.split(","))
        chars = range(4) if who == "*" else [LETTERS.index(c) for c in who]
        need = moves.split(",") if moves else []
        return any(self.plays(state, c, course, hat_only) and all(self.can(state, c, m) for m in need) for c in chars)

    def rule(self, rule: str, course: int):
        return lambda state: self.test(state, rule, course)
