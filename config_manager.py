"""Load/save user settings to config.json sitting next to the app."""

import json
import sys
from pathlib import Path

# When frozen by PyInstaller, __file__ lives inside a temp extraction dir that
# is wiped on exit — settings would never persist. Anchor config to the .exe's
# directory instead so it survives across sessions.
if getattr(sys, "frozen", False):
    APP_DIR = Path(sys.executable).parent
else:
    APP_DIR = Path(__file__).parent

CONFIG_PATH = APP_DIR / "config.json"

DEFAULTS = {
    "interval_minutes": 5,
    "tabs": [],
    "browser": "Auto",
}


def load():
    if not CONFIG_PATH.exists():
        return DEFAULTS.copy()
    try:
        with CONFIG_PATH.open() as f:
            data = json.load(f)
        return {**DEFAULTS, **data}
    except (json.JSONDecodeError, OSError):
        return DEFAULTS.copy()


def save(data):
    with CONFIG_PATH.open("w") as f:
        json.dump(data, f, indent=2)
