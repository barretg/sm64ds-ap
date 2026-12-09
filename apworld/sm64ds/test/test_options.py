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


class TestCharacterRules(SM64DSTestBase):
    """Every rule must parse, and the stars that need one particular character must really need them."""
    options = {"character_hats": "global", "starting_character": "luigi"}

    def test_needs_character(self) -> None:
        for who, star in (("Mario", "BoB: Footrace with Koopa the Quick"), ("Wario", "SSL: Tox Box Switch Star"),
                          ("Wario", "CCM: Switch Star of Cool, Cool Mountain"), ("Yoshi", "CCM: Frosty Slide for 8 Red Coins")):
            with self.subTest(star):
                self.assertAccessDependency([star], [[who], [f"{who}'s Hat"]] if who != "Yoshi" else [[who]], only_check_listed=True)

    def test_yoshi_flutters_to_floating_island(self) -> None:
        state = self.multiworld.state.copy()
        for name in ("Yoshi", "Yoshi Flutter Jump", "Yoshi Climb"):
            state.collect(self.world.create_item(name), True)
        self.assertTrue(state.can_reach_location("BoB: Find the 8 Red Coins", self.player))


class TestNoMoves(SM64DSTestBase):
    options = {"starting_character": "wario", "starting_moves": 0, "one_up_mushrooms": False}

    def test_starts_with_nothing(self) -> None:
        self.assertEqual([i.name for i in self.multiworld.precollected_items[self.player]], ["Wario"])
        self.assertTrue(self.world.options.one_up_mushrooms)      # otherwise there would be nothing to find
        self.assertTrue(self.can_reach_location("BoB: 1-Up in the Field"))


class TestNoMovesShuffled(SM64DSTestBase):
    options = {"starting_character": "luigi", "starting_moves": 0, "area_rando": "Courses_and_Secrets", "character_hats": "per_level", "coin_stars": False}

    def test_first_course_is_usable(self) -> None:
        self.assertEqual(set(self.world.entrances), set(self.world.entrances.values()))
        self.assertTrue(self.world.all_connected())
        self.assertGreaterEqual(len(self.multiworld.get_reachable_locations(self.multiworld.state, self.player)), 2)


class TestDoubleJumpLocked(SM64DSTestBase):
    """Without the Triple Jump there is no double jump either."""
    options = {"starting_character": "wario", "starting_moves": 0, "buddy_checks": True}

    def test_wario_needs_a_move_in_fortress(self) -> None:
        self.collect_by_name("Power Star")
        self.assertFalse(self.can_reach_location("WF: Bob-omb Buddy"))
        self.collect(self.world.create_item("Wario Triple Jump"))
        self.assertTrue(self.can_reach_location("WF: Bob-omb Buddy"))
