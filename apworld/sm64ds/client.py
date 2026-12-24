"""Archipelago client and launcher for Super Mario 64 DS (PC port).

Installs the bundled game mod into the port folder, starts the game with a save file of its own for
this seed, and relays between the server and the mod over loopback TCP (protocol: mod/src/ap.cpp).
"""
import asyncio
import json
import os
import pkgutil
import re
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any

import Utils
from CommonClient import ClientCommandProcessor, CommonContext, get_base_parser, gui_enabled, handle_url_arg, logger, server_loop
from NetUtils import ClientStatus

from . import BASE, GAME, ITEMS, KEY, SWITCH, SM64DSWorld
from .data_tables import CHARACTERS

NAMES = {BASE + i: n for n, (i, _) in ITEMS.items()}
MOD_FILES = ("mod.json", "plugin/archipelago.dll")


class SM64DSCommands(ClientCommandProcessor):
    ctx: "SM64DSContext"

    def _cmd_play(self) -> None:
        """Start the game (connect to your slot first)."""
        self.ctx.play()

    def _cmd_port_folder(self, *path: str) -> None:
        """Set the SM64DS PC port folder (the one containing walk_window.exe)."""
        if path:
            self.ctx.set_folder(" ".join(path))
        else:
            logger.info(f"Port folder: {self.ctx.folder or 'not set'}")

    def _cmd_deathlink(self) -> None:
        """Toggle DeathLink for this session."""
        Utils.async_start(self.ctx.update_death_link("DeathLink" not in self.ctx.tags))


class SM64DSContext(CommonContext):
    game = GAME
    items_handling = 0b111
    command_processor = SM64DSCommands

    def __init__(self, address: str | None, password: str | None):
        super().__init__(address, password)
        self.slot_data: dict[str, Any] = {}
        self.writer: asyncio.StreamWriter | None = None
        self.port = 0
        self.process: subprocess.Popen | None = None
        self.seed = ""
        self.session = ""       # the session the running game belongs to

    # ---- launcher ----
    @property
    def folder(self) -> str:
        return str(SM64DSWorld.settings.port_folder or "")

    def set_folder(self, path: str) -> bool:
        path = os.path.expanduser(path.strip().strip('"'))
        if not (Path(path) / "walk_window.exe").is_file():
            logger.error(f"There is no walk_window.exe in {path!r}.")
            return False
        SM64DSWorld.settings.port_folder = SM64DSWorld.settings.PortFolder(path)
        from settings import get_settings
        get_settings().save()
        logger.info(f"Port folder set to {path}")
        return True

    @property
    def session_key(self) -> str:
        return re.sub(r"[^\w-]", "_", f"{self.seed}_{self.team}_{self.slot}")

    @property
    def data_dir(self) -> Path:
        """Per seed and slot: the game save, and how many one-time items were handed out."""
        d = Path(Utils.user_path("sm64ds", self.session_key))
        old = d.with_name(f"None_{self.team}_{self.slot}")      # up to 0.1.0 the seed was missing from the name
        if not d.exists() and old.is_dir():
            old.rename(d)
            logger.info(f"Moved this slot's save from {old.name} to {d.name}.")
        d.mkdir(parents=True, exist_ok=True)
        return d

    def install_mod(self, root: Path) -> None:
        target = root / "mods" / "archipelago"
        for name in MOD_FILES:
            data = pkgutil.get_data(__package__, f"data/{name}")
            if data is None:
                raise FileNotFoundError(f"{name} is missing from this apworld")
            dest = target / name
            if not dest.is_file() or dest.read_bytes() != data:
                dest.parent.mkdir(parents=True, exist_ok=True)
                dest.write_bytes(data)
        config = root / "settings.json"
        cfg = json.loads(config.read_text(encoding="utf-8-sig")) if config.is_file() else {}
        mods = cfg.get("EnabledMods") or []
        if "archipelago" not in mods:
            if config.is_file():
                shutil.copy2(config, root / "settings.json.before-archipelago")
            cfg["EnabledMods"] = [*mods, "archipelago"]
            config.write_text(json.dumps(cfg, indent=2), encoding="utf-8")

    def play(self) -> None:
        if not self.slot:
            return logger.error("Connect to your Archipelago slot first.")
        if not self.folder or not (Path(self.folder) / "walk_window.exe").is_file():
            return logger.error("Set your SM64DS PC port folder first: /port_folder <path>")
        if self.process and self.process.poll() is None:
            return logger.error("The game is already running.")
        root = Path(self.folder)
        try:
            self.install_mod(root)
        except (OSError, ValueError) as e:
            return logger.error(f"Could not install the Archipelago mod: {e}")
        save = str(self.data_dir / "sm64ds.sav")
        self.session = self.session_key
        env = {**os.environ, "SM64DS_AP_PORT": str(self.port), "SM64DS_SKIP_INTRO": "1"}
        for leak in ("PYTHONHOME", "PYTHONPATH", "LD_LIBRARY_PATH") if Utils.is_frozen() else ():
            env.pop(leak, None)
        if sys.platform == "win32":
            env.update(SM64DS_SAVE_PATH=save, SM64DS_ASSET_ROOT=str(root))
            cmd = [str(root / "walk_window.exe")]
        else:
            env["SM64DS_SAVE_PATH"] = "Z:" + save.replace("/", "\\")
            cmd = ["bash", str(root / "launch.sh"), "--game"]      # the port's own Proton/Wine script
        try:
            self.process = subprocess.Popen(cmd, cwd=root, env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        except OSError as e:
            return logger.error(f"Could not start the game: {e}")
        logger.info("Starting the game. This seed has its own save file; your normal save is not touched.")

    # ---- game side ----
    async def serve(self) -> None:
        server = await asyncio.start_server(self.on_game, "127.0.0.1", 0)
        self.port = server.sockets[0].getsockname()[1]

    async def on_game(self, reader: asyncio.StreamReader, writer: asyncio.StreamWriter) -> None:
        if self.writer:
            self.writer.close()
        self.writer = writer
        logger.info("Game connected.")
        self.push_state()
        try:
            while line := await reader.readline():
                await self.from_game(line.decode("ascii", "replace").strip())
        except (ConnectionError, ValueError):
            pass
        if self.writer is writer:
            self.writer = None
            logger.info("Game disconnected.")

    def tell(self, text: str) -> None:
        if self.writer and not self.writer.is_closing():
            self.writer.write((" ".join(text.splitlines()) + "\n").encode("ascii", "replace"))

    async def from_game(self, line: str) -> None:
        if self.slot and self.session_key != self.session:
            return              # connected to another slot while the game of the previous one is still running
        cmd, _, arg = line.partition(" ")
        if cmd == "L" and arg.isdigit():
            loc = BASE + int(arg)
            if not self.slot:                       # offline: CommonClient sends these when it reconnects
                self.locations_checked.add(loc)
            elif loc in self.server_locations and loc not in self.checked_locations:
                self.locations_checked.add(loc)
                await self.send_msgs([{"cmd": "LocationChecks", "locations": [loc]}])
        elif cmd == "GOAL":
            self.finished_game = True
            await self.send_msgs([{"cmd": "StatusUpdate", "status": ClientStatus.CLIENT_GOAL}])
        elif cmd == "DEATH" and self.slot and "DeathLink" in self.tags:
            await self.send_death(f"{self.player_names[self.slot]} lost a life in Peach's Castle.")

    def state(self) -> dict[str, dict[int, int]]:
        """Everything the mod needs, derived from scratch from received items and checked locations."""
        sd = self.slot_data
        got: dict[str, int] = {}
        for i in self.items_received:
            n = NAMES.get(i.item, "")
            got[n] = got.get(n, 0) + 1
        keys = got.get("Progressive Castle Key", 0)
        v: dict[str, dict[int, int]] = {k: {0: x} for k, x in {
            "stars": got.get("Power Star", 0), "sw": int("? Switch" in got), "start": sd["start"],
            "keys": int(keys >= 1 or "Basement Key" in got) | int(keys >= 2 or "Second Floor Key" in got) << 1,
            "chars": sum(1 << i for i, c in enumerate(CHARACTERS) if c in got),
            "moverando": sd["randomize_moves"], "capsanity": int(sd["character_hats"] > 0), "silversanity": sd["silver_star_sanity"],
            "cannonsanity": sd["buddy_checks"], "minigamekeys": sd["minigame_keys"], "switchrando": 1, "shuffle": int(sd.get("area_rando", 0) > 0)}.items()}
        v["entr"] = {int(e): d for e, d in sd.get("AreaRando", {}).items()}
        v["gate"] = dict(enumerate(sd["gates"]))
        v["moves"], v["caps"], v["silver"] = dict.fromkeys(range(4), 0), dict.fromkeys(range(3), 0), {}
        cannons = minigames = 0
        for n, count in got.items():
            i = ITEMS[n][0] if n else -1
            if 20 <= i < 23:
                v["caps"][i - 20] = (1 << 30) - 1
            elif 30 <= i < 120:
                v["caps"][(i - 30) // 30] |= 1 << (i - 30) % 30
            elif 130 <= i < 194:
                v["moves"][(i - 130) // 16] |= 1 << (i - 130) % 16
            elif 200 <= i < 230:
                cannons |= 1 << i - 200
            elif 240 <= i < 270:
                v["silver"][i - 240] = count
            elif 300 <= i < 328:
                minigames |= 1 << i - 300
        v["cannons"], v["minigames"] = {0: cannons}, {0: minigames}
        done = {l - BASE for l in self.checked_locations}
        v["checked"] = {c: sum(1 << b for b in range(8) if c * 8 + b in done) for c in range(30)}
        v["swdone"] = {0: int(SWITCH in done)}
        v["keydone"] = {0: sum(1 << k for k in range(5) if KEY + k in done)}
        return v

    def push_state(self) -> None:
        # A reconnect empties the item list first. Everyone owns their starting character, so empty means "not known yet".
        if not self.writer or not self.slot or not self.slot_data or not self.items_received or self.session_key != self.session:
            return
        for name, values in self.state().items():
            for i, x in values.items():
                self.tell(f"V {name} {i} {int(x)}")
        self.tell("GO")
        self.give_one_time_items()

    def give_one_time_items(self) -> None:
        """1-Ups are handed out exactly once, even across restarts."""
        f = self.data_dir / "received.txt"
        seen = int(f.read_text()) if f.is_file() else 0
        new = self.items_received[seen:]
        if not new:
            return
        lives = sum(NAMES.get(i.item) == "1-Up Mushroom" for i in new)
        if lives:
            self.tell(f"LIFE {lives}")
        for i in new[-4:]:
            who = "" if i.player == self.slot else f" from {self.player_names[i.player]}"
            self.tell(f"M Got {NAMES.get(i.item, 'item')}{who}")
        f.write_text(str(len(self.items_received)))

    # ---- server side ----
    async def server_auth(self, password_requested: bool = False) -> None:
        if password_requested and not self.password:
            await super().server_auth(password_requested)
        await self.get_username()
        await self.send_connect()

    def on_package(self, cmd: str, args: dict) -> None:
        if cmd == "RoomInfo":
            self.seed = args["seed_name"]
        elif cmd == "Connected":
            self.slot_data = args["slot_data"]
            Utils.async_start(self.update_death_link(bool(self.slot_data.get("death_link"))))
            logger.info("Connected. Press Play (or type /play) to start the game.")
            if self.writer and self.session_key != self.session:
                logger.warning("The running game belongs to another slot. Close it, then press Play again.")
        if cmd in ("ReceivedItems", "RoomUpdate", "Connected"):
            self.push_state()

    def on_print_json(self, args: dict) -> None:
        super().on_print_json(args)
        if args.get("type") == "ItemSend" and args["item"].player == self.slot and args["receiving"] != self.slot:
            item = self.item_names.lookup_in_slot(args["item"].item, args["receiving"])
            self.tell(f"M Sent {item} to {self.player_names[args['receiving']]}")

    def on_deathlink(self, data: dict) -> None:
        super().on_deathlink(data)
        self.tell("KILL")
        self.tell(f"M {data.get('cause') or data.get('source', 'Someone') + ' died'}")

    def make_gui(self):
        # kvui must come before any kivy import: it sets kivy's data path in frozen builds.
        from kvui import GameManager

        from kivy.metrics import dp
        from kivymd.uix.boxlayout import MDBoxLayout
        from kivymd.uix.button import MDButton, MDButtonText
        from kivymd.uix.label import MDLabel
        ctx = self

        class SM64DSManager(GameManager):
            base_title = "Archipelago Super Mario 64 DS Client"

            def build(self):
                root = super().build()
                box = MDBoxLayout(orientation="vertical", padding=dp(24), spacing=dp(16))
                self.info = MDLabel(text="", adaptive_height=True)
                box.add_widget(self.info)
                for text, action in (("Choose PC port folder", self.choose), ("Play", ctx.play)):
                    box.add_widget(MDButton(MDButtonText(text=text), on_release=lambda _, a=action: a()))
                box.add_widget(MDLabel(text=""))
                self.add_client_tab("Play", box)
                return root

            def choose(self) -> None:
                path = Utils.open_directory("Folder containing walk_window.exe", ctx.folder)
                if path:
                    ctx.set_folder(path)

            def update_texts(self, dt) -> None:
                super().update_texts(dt)
                if hasattr(self, "info"):
                    self.info.text = (f"Port folder: {ctx.folder or 'not set'}\nServer: {'connected' if ctx.slot else 'not connected'}"
                                      f"\nGame: {'connected' if ctx.writer else 'not running'}")
        return SM64DSManager


def launch(*launch_args: str) -> None:
    async def main(args) -> None:
        ctx = SM64DSContext(args.connect, args.password)
        ctx.auth = args.name
        await ctx.serve()
        ctx.server_task = asyncio.create_task(server_loop(ctx), name="server loop")
        if gui_enabled:
            ctx.run_gui()
        ctx.run_cli()
        await ctx.exit_event.wait()
        await ctx.shutdown()

    Utils.init_logging("SM64DSClient", exception_logger="Client")
    parser = get_base_parser(description="Super Mario 64 DS Archipelago client")
    parser.add_argument("--name", default=None, help="Slot name")
    parser.add_argument("url", nargs="?", help="Archipelago connection url")
    args = handle_url_arg(parser.parse_args(launch_args))
    import colorama
    colorama.just_fix_windows_console()
    asyncio.run(main(args))
    colorama.deinit()
