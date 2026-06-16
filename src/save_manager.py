from __future__ import annotations

import json
from pathlib import Path


class SaveManager:
    def __init__(self, save_dir="data"):
        self.save_dir = Path(save_dir)
        self.save_dir.mkdir(exist_ok=True)
        self.save_path = self.save_dir / "savegame.json"
        self.settings_path = self.save_dir / "settings.json"

    def save(self, world):
        with self.save_path.open("w", encoding="utf-8") as fh:
            json.dump(world.to_dict(), fh, ensure_ascii=False, indent=2)

    def load(self, world):
        if not self.save_path.exists():
            return False
        with self.save_path.open("r", encoding="utf-8") as fh:
            world.from_dict(json.load(fh))
        return True

    def save_settings(self, settings):
        with self.settings_path.open("w", encoding="utf-8") as fh:
            json.dump(settings, fh, ensure_ascii=False, indent=2)

    def load_settings(self):
        if not self.settings_path.exists():
            return {"volume": 0, "fullscreen": False}
        with self.settings_path.open("r", encoding="utf-8") as fh:
            return json.load(fh)
