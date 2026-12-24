import asyncio
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from NetUtils import NetworkItem

from .. import BASE
from ..client import SM64DSContext


class FakeWriter:
    def __init__(self) -> None:
        self.text = ""

    def write(self, data: bytes) -> None:
        self.text += data.decode()

    def is_closing(self) -> bool:
        return False


class TestClient(unittest.IsolatedAsyncioTestCase):
    def setUp(self) -> None:
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        patcher = patch("Utils.user_path", lambda *p: str(self.root.joinpath(*p)))
        patcher.start()
        self.addCleanup(patcher.stop)

    async def asyncSetUp(self) -> None:
        self.ctx = SM64DSContext(None, None)
        self.sent: list[dict] = []

        async def send(msgs: list[dict]) -> None:
            self.sent += msgs
        self.ctx.send_msgs = send
        self.ctx.on_package("RoomInfo", {"seed_name": "SEED"})
        self.ctx.team, self.ctx.slot = 0, 3
        self.ctx.server_locations = {BASE + 1, BASE + 2}
        self.ctx.slot_data = {"start": 3, "gates": [1, 2, 3, 4], "randomize_moves": 1, "character_hats": 1, "silver_star_sanity": 0,
                              "minigame_keys": 0, "buddy_checks": 0, "area_rando": 0, "AreaRando": {}}
        self.ctx.session = self.ctx.session_key
        self.ctx.writer = FakeWriter()

    async def asyncTearDown(self) -> None:
        await asyncio.sleep(0)
        self.ctx.keep_alive_task and self.ctx.keep_alive_task.cancel()

    async def test_save_folder_has_the_seed_and_takes_over_the_old_one(self) -> None:
        old = self.root / "sm64ds" / "None_0_3"
        old.mkdir(parents=True)
        (old / "sm64ds.sav").write_text("progress")
        self.assertEqual(self.ctx.data_dir.name, "SEED_0_3")
        self.assertEqual((self.ctx.data_dir / "sm64ds.sav").read_text(), "progress")
        self.ctx.on_package("RoomInfo", {"seed_name": "NEXT"})
        self.assertFalse((self.ctx.data_dir / "sm64ds.sav").exists())

    async def test_checks_made_offline_are_kept(self) -> None:
        await self.ctx.from_game("L 1")
        self.assertEqual(self.sent, [{"cmd": "LocationChecks", "locations": [BASE + 1]}])
        self.ctx.reset_server_state()
        await self.ctx.from_game("L 2")
        self.assertEqual(self.ctx.locations_checked, {BASE + 1, BASE + 2})      # CommonClient sends these on reconnect

    async def test_reconnect_never_takes_everything_away(self) -> None:
        self.ctx.push_state()
        self.assertEqual(self.ctx.writer.text, "")
        self.ctx.items_received = [NetworkItem(BASE + 13, -2, 3, 0)]
        self.ctx.push_state()
        self.assertIn("V chars 0 8\n", self.ctx.writer.text)

    async def test_other_slot_does_not_mix_with_the_running_game(self) -> None:
        self.ctx.slot = 4
        self.ctx.items_received = [NetworkItem(BASE + 13, -2, 4, 0)]
        self.ctx.push_state()
        await self.ctx.from_game("L 1")
        self.assertEqual((self.ctx.writer.text, self.sent), ("", []))

    async def test_messages_stay_on_one_line(self) -> None:
        self.ctx.tell("M died\nKILL")
        self.assertEqual(self.ctx.writer.text, "M died KILL\n")
