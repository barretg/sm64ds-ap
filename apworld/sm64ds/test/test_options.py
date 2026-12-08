from . import SM64DSTestBase

EVERYTHING = {"silver_star_sanity": True, "minigame_keys": True, "buddy_checks": True, "one_up_blocks": True, "character_hats": "per_level"}


class TestDefault(SM64DSTestBase):
    def test_mario_needed_for_bowser(self) -> None:
        self.collect_all_but(["Mario", "Victory"])
        self.assertBeatable(False)
        self.collect_by_name("Mario")
        self.assertBeatable(True)


class TestEverything(SM64DSTestBase):
    options = EVERYTHING


class TestTight(SM64DSTestBase):
    options = {"character_hats": "per_level", "coin_stars": False, "starting_character": "luigi", "amount_of_stars": 150}


class TestWario(SM64DSTestBase):
    options = {**EVERYTHING, "starting_character": "wario", "starting_moves": 2}


class TestMarioNoMoves(SM64DSTestBase):
    options = {"starting_character": "mario", "randomize_moves": False, "character_hats": "vanilla", "progressive_keys": False, "amount_of_stars": 40}
