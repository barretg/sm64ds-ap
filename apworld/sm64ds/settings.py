from typing import Optional

import settings


class SM64DSSettings(settings.Group):
    class PortFolder(settings.OptionalUserFolderPath):
        """Folder of your SM64DS PC port install (the one containing walk_window.exe)."""
        description = "SM64DS PC port folder"

    port_folder: Optional[PortFolder] = None
