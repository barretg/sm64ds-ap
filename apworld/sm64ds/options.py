from dataclasses import dataclass

from Options import Choice, DeathLink, DefaultOnToggle, OptionGroup, PerGameCommonOptions, Range, Toggle


class StartingCharacter(Choice):
    """Who you start as. The other three are items (their Rec Room door keys).
    Only Mario can open the big star doors, so he is always required to finish."""
    display_name = "Starting Character"
    option_mario = 0
    option_luigi = 1
    option_wario = 2
    option_yoshi = 3
    default = 3


class MoveRandomizer(DefaultOnToggle):
    """Every character's moves are separate items: Mario Long Jump, Yoshi Long Jump, Yoshi Tongue...
    A locked flip or long jump becomes a normal jump; a locked attack does nothing.
    Triple Jump also unlocks the double jump."""
    display_name = "Randomize Moves"


class StartingMoves(Range):
    """How many moves your starting character begins with when moves are randomized.
    The first is always a high jump (triple jump, backflip or side flip), the second a way to grab or eat.
    0 means no moves at all: just walking, swimming and the basic jump. The double jump comes with the Triple Jump.
    If that leaves fewer than two checks in your first course, 1-Up Mushroom checks are switched on for you."""
    display_name = "Starting Moves"
    range_start = 0
    range_end = 8
    default = 3


class CharacterHats(Choice):
    """The hats that turn Yoshi into Mario, Luigi or Wario inside a course.

    Vanilla - hats are always there.
    Global - one item per hat; it then appears in every course that has it.
    Per Level - one item per hat per course (54 items)."""
    display_name = "Character Hats"
    option_vanilla = 0
    option_global = 1
    option_per_level = 2
    default = 1


class SilverStarSanity(Toggle):
    """Each of the 5 silver stars in a silver star mission is a check, and silver stars are items.
    The mission's Power Star appears once you have RECEIVED 5 silver stars for that course."""
    display_name = "Silver Star Sanity"


class MinigameKeys(Toggle):
    """The 28 Rec Room minigames are locked behind items, and the 28 rabbits that normally
    unlock them are checks. Keys are never progression and the rabbits never hold any."""
    display_name = "Minigame Keys"


class CoinStars(DefaultOnToggle):
    """Include the fifteen 100-coin stars."""
    display_name = "100 Coin Stars"


class BuddyChecks(Toggle):
    """Bob-omb Buddies are checks and cannon unlocks are items."""
    display_name = "Bob-omb Buddy Checks"


class OneUpBlocks(Toggle):
    """Blocks containing a 1-Up are checks (24)."""
    display_name = "Randomize 1-Up Blocks"


class OneUpMushrooms(DefaultOnToggle):
    """1-Up Mushrooms placed in the courses are checks, including hidden ones that appear when you walk through
    a certain spot or collect a ring of coins. The ones that race away from you down slides are not included."""
    display_name = "1-Up Mushroom Checks"


class AreaRandomizer(Choice):
    """Randomize Entrances. Same choices as Super Mario 64.

    Off - every entrance leads where it normally does.
    Courses Only - shuffle the main course entrances (Tiny-Huge Island's two paintings are separate entrances).
    Courses and Secrets Separate - also shuffle the secrets among themselves: the castle's secret areas, Bowser in the
    Dark World and the Fire Sea, and the Goomboss, Big Boo and Chief Chilly levels.
    Courses and Secrets - everything above in one pool.

    Bowser in the Sky never moves and your first entrance always leads to a main course. Doors keep their own requirements,
    and leaving a course returns you to the entrance you used. Away from its own entrance, Tick Tock Clock alternates
    between slow and stopped each visit."""
    display_name = "Entrance Randomizer"
    option_Off = 0
    option_Courses_Only = 1
    option_Courses_and_Secrets_Separate = 2
    option_Courses_and_Secrets = 3


class ProgressiveKeys(DefaultOnToggle):
    """Castle keys open the basement first, then the second floor."""
    display_name = "Progressive Keys"


class AmountOfStars(Range):
    """How many Power Stars to place. Reduced automatically if there is not enough room."""
    display_name = "Total Power Stars"
    range_start = 40
    range_end = 150
    default = 120


class FirstDoor(Range):
    """Percent of all Power Stars needed for Bowser in the Dark World's door."""
    display_name = "Dark World Door %"
    range_start = 0
    range_end = 40
    default = 8


class BasementDoor(Range):
    """Percent of all Power Stars needed for the basement star door (Dire, Dire Docks and Fire Sea)."""
    display_name = "Basement Star Door %"
    range_start = 0
    range_end = 50
    default = 20


class ThirdFloorDoor(Range):
    """Percent of all Power Stars needed for the third floor."""
    display_name = "Third Floor Star Door %"
    range_start = 0
    range_end = 70
    default = 33


class FinalDoor(Range):
    """Percent of all Power Stars needed to get past the endless stairs."""
    display_name = "Endless Stairs %"
    range_start = 0
    range_end = 80
    default = 53


@dataclass
class SM64DSOptions(PerGameCommonOptions):
    starting_character: StartingCharacter
    randomize_moves: MoveRandomizer
    starting_moves: StartingMoves
    character_hats: CharacterHats
    silver_star_sanity: SilverStarSanity
    minigame_keys: MinigameKeys
    coin_stars: CoinStars
    buddy_checks: BuddyChecks
    one_up_blocks: OneUpBlocks
    one_up_mushrooms: OneUpMushrooms
    area_rando: AreaRandomizer
    progressive_keys: ProgressiveKeys
    amount_of_stars: AmountOfStars
    first_door: FirstDoor
    basement_door: BasementDoor
    third_floor_door: ThirdFloorDoor
    final_door: FinalDoor
    death_link: DeathLink


option_groups = [
    OptionGroup("Characters", [StartingCharacter, MoveRandomizer, StartingMoves, CharacterHats]),
    OptionGroup("Checks", [SilverStarSanity, MinigameKeys, CoinStars, BuddyChecks, OneUpBlocks, OneUpMushrooms]),
    OptionGroup("Stars and Keys", [AreaRandomizer, ProgressiveKeys, AmountOfStars, FirstDoor, BasementDoor, ThirdFloorDoor, FinalDoor]),
]
